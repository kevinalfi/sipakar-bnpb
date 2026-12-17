import json
import pickle
import re
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import tensorflow as tf
from tensorflow.keras.preprocessing.sequence import pad_sequences

st.set_page_config(
    page_title="SIPAKAR-BNPB | Sistem Prioritas Penanganan Karhutla",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        /* Area aplikasi Streamlit */
        .block-container {
            max-width: 100% !important;
            padding: 0.65rem 1rem 1.5rem 1rem !important;
        }
        [data-testid="stSidebar"] { display: none !important; }
        [data-testid="stAppViewContainer"] { margin-left: 0 !important; }
        div[data-testid="stPopover"] > button { border-radius: 9px; font-weight: 600; }
        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1.1rem;
        }
        [data-testid="stSidebar"] .stTextArea textarea {
            min-height: 130px;
        }
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
            gap: 0.7rem;
        }
        /* Hilangkan ruang atas bawaan Streamlit yang membuat dashboard tampak turun/terpotong */
        [data-testid="stAppViewContainer"] .main {
            padding-top: 0 !important;
        }
        header[data-testid="stHeader"] {
            height: 2.5rem;
            background: transparent;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).parent

PROVINSI_KOORD = {
    "Kalimantan Tengah": {"kabupaten": "Pulang Pisau", "wilayah": "Kalimantan", "lat": -2.25, "lng": 113.92},
    "Kalimantan Barat": {"kabupaten": "Ketapang", "wilayah": "Kalimantan", "lat": -1.55, "lng": 110.25},
    "Kalimantan Selatan": {"kabupaten": "Banjarbaru", "wilayah": "Kalimantan", "lat": -3.44, "lng": 114.83},
    "Kalimantan Timur": {"kabupaten": "Kutai Kartanegara", "wilayah": "Kalimantan", "lat": -0.45, "lng": 116.95},
    "Kalimantan Utara": {"kabupaten": "Bulungan", "wilayah": "Kalimantan", "lat": 2.85, "lng": 117.35},
    "Riau": {"kabupaten": "Rokan Hilir", "wilayah": "Sumatera", "lat": 1.45, "lng": 101.20},
    "Jambi": {"kabupaten": "Muaro Jambi", "wilayah": "Sumatera", "lat": -1.61, "lng": 103.61},
    "Sumatera Selatan": {"kabupaten": "Ogan Komering Ilir", "wilayah": "Sumatera", "lat": -3.35, "lng": 104.85},
    "Sumatera Utara": {"kabupaten": "Labuhanbatu", "wilayah": "Sumatera", "lat": 2.10, "lng": 99.85},
    "Jawa Timur": {"kabupaten": "Situbondo", "wilayah": "Jawa-Nusra", "lat": -7.75, "lng": 114.02},
    "Nusa Tenggara Timur": {"kabupaten": "Sumba Timur", "wilayah": "Jawa-Nusra", "lat": -9.65, "lng": 120.26},
    "Sulawesi Tengah": {"kabupaten": "Parigi Moutong", "wilayah": "Sulawesi-Maluku", "lat": -0.92, "lng": 120.12},
    "Papua Selatan": {"kabupaten": "Merauke", "wilayah": "Papua", "lat": -8.10, "lng": 140.40},
}

CONTOH_CEPAT = {
    "Darurat Gambut Kalteng": (
        "Kejadian Karhutla",
        "Kalimantan Tengah",
        "Gambut",
        "URGENT!! Api merambat cepat di lahan gambut Kalimantan Tengah mendekati permukiman warga, asap sudah sangat pekat.",
    ),
    "Asap Tebal Riau": (
        "Dampak Karhutla",
        "Riau",
        "Gambut",
        "Kabut asap di Riau pagi ini makin tebal, jarak pandang terbatas dan warga mulai mengeluh sesak napas.",
    ),
    "Patroli Aman Kalbar": (
        "Kondisi Karhutla",
        "Kalimantan Barat",
        "Mineral",
        "Cuaca berawan dan mulai turun hujan ringan di wilayah Kalimantan Barat, kondisi pantauan aman terkendali.",
    ),
}


@st.cache_resource
def load_assets():
    model_lstm = tf.keras.models.load_model(BASE_DIR / "model_lstm.keras")
    model_gru = tf.keras.models.load_model(BASE_DIR / "model_gru.keras")

    tok_path = BASE_DIR / "tokenizer.pkl"
    if not tok_path.exists():
        tok_path = BASE_DIR / "tokenizer.pickle"
    with open(tok_path, "rb") as f:
        tokenizer = pickle.load(f)

    cfg_path = BASE_DIR / "model_config.json"
    if cfg_path.exists():
        config = json.loads(cfg_path.read_text(encoding="utf-8"))
    else:
        config = {"max_len": 53, "th_lstm": [0.45, 0.65], "th_gru": [0.45, 0.65]}

    return model_lstm, model_gru, tokenizer, config


@st.cache_data
def load_dataset():
    xlsx_path = BASE_DIR / "Dataset_karhutla_kelompok_XdanThreads.xlsx"
    if not xlsx_path.exists():
        return None
    df = pd.read_excel(xlsx_path)
    df = df.dropna(subset=["TEKS", "TINGKAT RISIKO"]).drop_duplicates().reset_index(drop=True)
    return df


def clean_text(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"@\w+", " ", text)
    text = text.replace("#", " ")
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def predict_batch(kategoris, tekss, model, tokenizer, max_len: int, thresholds):
    fitur_list = [f"{clean_text(k)} {clean_text(t)}".strip() for k, t in zip(kategoris, tekss)]
    seqs = tokenizer.texts_to_sequences(fitur_list)
    pads = pad_sequences(seqs, maxlen=max_len, padding="post", truncating="post")
    probs_all = model.predict(pads, verbose=0)

    th_rendah, th_sedang = thresholds
    labels = []
    for p in probs_all:
        if p[0] >= th_rendah:
            labels.append("Rendah")
        elif p[1] >= th_sedang:
            labels.append("Sedang")
        else:
            labels.append("Tinggi")
    return labels, probs_all, fitur_list


def predict_risk(kategori: str, teks: str, model, tokenizer, max_len: int, thresholds):
    labels, probs_all, fitur_list = predict_batch([kategori], [teks], model, tokenizer, max_len, thresholds)
    return labels[0], probs_all[0], fitur_list[0]


def petakan_provinsi(lokasi_str: str, teks: str = "", default_prov: str = "Kalimantan Tengah") -> str:
    gabung = f"{lokasi_str} {teks}".lower()
    for prov in PROVINSI_KOORD:
        if prov.lower() in gabung:
            return prov
    if "tegah" in gabung or "kalteng" in gabung or "palangka" in gabung or "pangkalan bun" in gabung:
        return "Kalimantan Tengah"
    if "kalbar" in gabung or "pontianak" in gabung:
        return "Kalimantan Barat"
    if "kalsel" in gabung or "banjarmasin" in gabung or "banjarbaru" in gabung:
        return "Kalimantan Selatan"
    if "kaltim" in gabung or "berau" in gabung or "samarinda" in gabung:
        return "Kalimantan Timur"
    if "kaltara" in gabung:
        return "Kalimantan Utara"
    if "sumsel" in gabung or "palembang" in gabung:
        return "Sumatera Selatan"
    if "sumut" in gabung or "medan" in gabung:
        return "Sumatera Utara"
    if "pekanbaru" in gabung:
        return "Riau"
    if "kalimantan" in gabung or "borneo" in gabung:
        return "Kalimantan Tengah"
    if "sumatera" in gabung or "sumatra" in gabung:
        return "Riau"
    return default_prov


def buat_entri_dashboard(idx: int, teks: str, provinsi: str, jenis_lahan: str, label: str, probs, nama_model: str):
    info_loc = PROVINSI_KOORD[provinsi]
    jitter_lat = ((idx % 5) - 2) * 0.14
    jitter_lng = ((idx % 4) - 1.5) * 0.16

    if label == "Tinggi":
        conf, frp, kedalaman, jarak, angin, luas = 97, 94.0, 3.6 if jenis_lahan == "Gambut" else 0, 1.3, 27, 155.0
    elif label == "Sedang":
        conf, frp, kedalaman, jarak, angin, luas = 84, 62.0, 2.0 if jenis_lahan == "Gambut" else 0, 3.2, 18, 65.0
    else:
        conf, frp, kedalaman, jarak, angin, luas = 72, 32.0, 0.8 if jenis_lahan == "Gambut" else 0, 5.5, 11, 22.0

    prob_max = round(float(max(probs)) * 100)
    cuplikan = teks.strip().replace("\n", " ")[:46] + ("..." if len(teks.strip()) > 46 else "")
    return {
        "id": f"LAP-{idx:02d}",
        "kecamatan": f"Laporan Masuk — {provinsi}",
        "kabupaten": cuplikan,
        "provinsi": provinsi,
        "wilayah": info_loc["wilayah"],
        "lat": info_loc["lat"] + jitter_lat,
        "lng": info_loc["lng"] + jitter_lng,
        "confidence": conf,
        "frp": frp,
        "jenisLahan": jenis_lahan,
        "kedalamanGambut": kedalaman,
        "jarakPermukiman": jarak,
        "kecepatanAngin": angin,
        "luasEstimasi": luas,
        "akurasiPenanganan": prob_max,
        "status": f"Risiko {label} ({prob_max}%)",
    }


def read_first_existing(candidates):
    for name in candidates:
        p = BASE_DIR / name
        if p.exists():
            return p.read_text(encoding="utf-8")
    return ""


def build_dashboard_html(extra_items: list, sertakan_dummy: bool = True) -> str:
    html = read_first_existing(["index.html"])
    css = read_first_existing(["style.css", "css/style.css"])
    js = read_first_existing(["app.js", "data.js", "js/app.js"])
    hotspots_raw = read_first_existing(["hotspots.json", "app.json", "data/hotspots.json"])

    base_data = json.loads(hotspots_raw) if (hotspots_raw and sertakan_dummy) else []
    combined_data = extra_items + base_data
    combined_json = json.dumps(combined_data, ensure_ascii=False)

    if css:
        html = html.replace('<link rel="stylesheet" href="css/style.css" />', f"<style>{css}</style>")
        html = html.replace('<link rel="stylesheet" href="style.css" />', f"<style>{css}</style>")

    # Penyesuaian khusus saat dashboard ditampilkan di dalam iframe Streamlit.
    # Header dibuat normal (bukan sticky) agar tidak tertutup/bertabrakan dengan area atas.
    override_css = """
    <style>
      html, body { width: 100%; min-width: 0; margin: 0; padding: 0; overflow-x: hidden; }
      body { min-height: 100vh; }
      header { position: relative !important; top: auto !important; }
      header > div, header .max-w-\[1440px\], main .max-w-\[1440px\] {
        max-width: 100% !important;
        width: 100% !important;
      }
      header > div { padding-left: 18px !important; padding-right: 18px !important; }
      main { padding: 14px 18px 22px !important; }
      main > section:last-child { align-items: stretch !important; }
      #daftar-antrean { max-height: 690px !important; }
      #panel-detail { min-width: 0; }
      .panel-card { min-width: 0; }
      @media (max-width: 1100px) {
        main section.grid.grid-cols-1.lg\:grid-cols-12 { grid-template-columns: 1fr !important; }
        main section.grid.grid-cols-1.lg\:grid-cols-12 > div { grid-column: span 1 / span 1 !important; }
        #daftar-antrean { max-height: 360px !important; }
      }
    </style>
    """
    if "</head>" in html:
        html = html.replace("</head>", override_css + "</head>", 1)

    if js:
        js = js.replace(
            "const res = await fetch(SUMBER_DATA);\n    state.semuaData = await res.json();",
            f"state.semuaData = {combined_json};",
        )
        js = js.replace(
            "const res = await fetch(SUMBER_DATA);",
            f"state.semuaData = {combined_json}; if (false)",
        )
        html = html.replace('<script src="js/app.js"></script>', f"<script>{js}</script>")
        html = html.replace('<script src="app.js"></script>', f"<script>{js}</script>")
        html = html.replace('<script src="data.js"></script>', f"<script>{js}</script>")
    return html


if "laporan_baru" not in st.session_state:
    st.session_state["laporan_baru"] = []
if "hasil_terakhir" not in st.session_state:
    st.session_state["hasil_terakhir"] = None
if "draft_teks" not in st.session_state:
    st.session_state["draft_teks"] = ""
if "draft_kat" not in st.session_state:
    st.session_state["draft_kat"] = "Kejadian Karhutla"
if "draft_prov" not in st.session_state:
    st.session_state["draft_prov"] = "Kalimantan Tengah"
if "draft_lahan" not in st.session_state:
    st.session_state["draft_lahan"] = "Gambut"

df_dataset = load_dataset()
model_lstm, model_gru, tokenizer, config = load_assets()

# ==================== NAVBAR OPERASIONAL SIPAKAR-BNPB ====================
# Input laporan dan pengujian dipindahkan ke popover di area utama,
# sehingga tidak lagi memakan ruang dashboard sebagai sidebar.
sertakan_awal = True

nav_left, nav_input, nav_test = st.columns([7, 1.5, 1.8], vertical_alignment="center")
with nav_left:
    st.markdown("**SIPAKAR-BNPB**  ·  Sistem Prioritas Penanganan Karhutla")

with nav_input:
    with st.popover("＋ Input Laporan", use_container_width=True):
        st.markdown("#### Input Laporan Masuk")
        st.caption("Masukkan laporan untuk dianalisis oleh model LSTM dan GRU.")
        with st.form("form_input_laporan"):
            pilih_contoh = st.selectbox(
                "Contoh Cepat (Opsional)",
                ["— Tulis Manual —"] + list(CONTOH_CEPAT.keys()),
            )
            teks_input = st.text_area(
                "Isi Laporan Kejadian",
                value=st.session_state["draft_teks"],
                placeholder="Tempel laporan dari media sosial atau posko daerah...",
                height=130,
            )
            kategori = st.selectbox(
                "Jenis Laporan",
                ["Kejadian Karhutla", "Dampak Karhutla", "Penanganan Karhutla", "Kondisi Karhutla"],
                index=["Kejadian Karhutla", "Dampak Karhutla", "Penanganan Karhutla", "Kondisi Karhutla"].index(st.session_state["draft_kat"]),
            )
            provinsi_pilih = st.selectbox(
                "Wilayah",
                list(PROVINSI_KOORD.keys()),
                index=list(PROVINSI_KOORD.keys()).index(st.session_state["draft_prov"]),
            )
            jenis_lahan = st.selectbox(
                "Jenis Lahan",
                ["Gambut", "Mineral"],
                index=0 if st.session_state["draft_lahan"] == "Gambut" else 1,
            )
            proses_laporan = st.form_submit_button("Analisis & Masukkan ke Antrean", type="primary", use_container_width=True)

        if pilih_contoh != "— Tulis Manual —":
            ck, cp, cl, ct = CONTOH_CEPAT[pilih_contoh]
            st.session_state["draft_kat"] = ck
            st.session_state["draft_prov"] = cp
            st.session_state["draft_lahan"] = cl
            st.session_state["draft_teks"] = ct
            st.info("Contoh dipilih. Buka kembali Input Laporan untuk melihat isinya, lalu proses laporan.")

        if proses_laporan:
            if pilih_contoh != "— Tulis Manual —":
                kategori, provinsi_pilih, jenis_lahan, teks_input = CONTOH_CEPAT[pilih_contoh]
            if not teks_input.strip():
                st.warning("Silakan isi teks laporan terlebih dahulu.")
            else:
                prov_final = petakan_provinsi(provinsi_pilih, teks_input, provinsi_pilih)
                lbl_l, prb_l, _ = predict_risk(kategori, teks_input, model_lstm, tokenizer, config["max_len"], config["th_lstm"])
                lbl_g, prb_g, _ = predict_risk(kategori, teks_input, model_gru, tokenizer, config["max_len"], config["th_gru"])
                st.session_state["hasil_terakhir"] = {"lstm": (lbl_l, prb_l), "gru": (lbl_g, prb_g)}
                entri = buat_entri_dashboard(
                    len(st.session_state["laporan_baru"]) + 1,
                    teks_input,
                    prov_final,
                    jenis_lahan,
                    lbl_l,
                    prb_l,
                    "LSTM",
                )
                st.session_state["laporan_baru"].insert(0, entri)
                st.session_state["draft_teks"] = teks_input
                st.session_state["draft_kat"] = kategori
                st.session_state["draft_prov"] = provinsi_pilih
                st.session_state["draft_lahan"] = jenis_lahan
                st.rerun()

with nav_test:
    with st.popover("Pengujian Dataset", use_container_width=True):
        st.markdown("#### Mode Pengujian Dataset")
        if df_dataset is not None:
            model_uji = st.radio("Pilih Model", ["LSTM", "GRU"], horizontal=True)
            jml_batch = st.slider("Jumlah sampel Excel", 5, 25, 10)
            sertakan_awal = st.checkbox("Tampilkan data acuan awal", value=True)
            if st.button("Muat Sampel Dataset ke Peta", use_container_width=True):
                sampel = df_dataset.sample(n=jml_batch, random_state=None).reset_index(drop=True)
                mdl = model_lstm if model_uji == "LSTM" else model_gru
                th = config["th_lstm"] if model_uji == "LSTM" else config["th_gru"]
                lbls, prbs, _ = predict_batch(
                    sampel["KATEGORI"].fillna("").tolist(),
                    sampel["TEKS"].tolist(),
                    mdl,
                    tokenizer,
                    config["max_len"],
                    th,
                )
                batch_entries = []
                for i, row in sampel.iterrows():
                    prov = petakan_provinsi(str(row["LOKASI"]), str(row["TEKS"]))
                    lahan = "Gambut" if "Kalimantan" in prov or prov in ["Riau", "Jambi", "Sumatera Selatan", "Papua Selatan"] else "Mineral"
                    batch_entries.append(
                        buat_entri_dashboard(i + 1, str(row["TEKS"]), prov, lahan, lbls[i], prbs[i], model_uji)
                    )
                st.session_state["laporan_baru"] = batch_entries
                st.rerun()
        else:
            st.caption("File Excel dataset belum ditemukan di folder repo.")

if st.session_state["hasil_terakhir"]:
    l_lbl, l_prb = st.session_state["hasil_terakhir"]["lstm"]
    g_lbl, g_prb = st.session_state["hasil_terakhir"]["gru"]
    st.caption(f"Hasil analisis terakhir — LSTM: Risiko {l_lbl} ({max(l_prb)*100:.1f}%) · GRU: Risiko {g_lbl} ({max(g_prb)*100:.1f}%)")

if st.session_state["laporan_baru"]:
    if st.button("Bersihkan Laporan Baru"):
        st.session_state["laporan_baru"] = []
        st.session_state["hasil_terakhir"] = None
        st.rerun()

# ==================== AREA UTAMA: DASHBOARD SIPAKAR-BNPB ====================
dashboard_html = build_dashboard_html(st.session_state["laporan_baru"], sertakan_dummy=sertakan_awal)
components.html(dashboard_html, height=1450, scrolling=False)
