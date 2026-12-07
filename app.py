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
    page_title="SIPAKAR-BNPB | LSTM & GRU Karhutla",
    layout="wide",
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
    # Geser koordinat sedikit agar beberapa titik di provinsi sama tidak bertumpuk persis
    jitter_lat = ((idx % 5) - 2) * 0.14
    jitter_lng = ((idx % 4) - 1.5) * 0.16

    if label == "Tinggi":
        conf, frp, kedalaman, jarak, angin, luas = 97, 94.0, 3.6 if jenis_lahan == "Gambut" else 0, 1.3, 27, 155.0
    elif label == "Sedang":
        conf, frp, kedalaman, jarak, angin, luas = 84, 62.0, 2.0 if jenis_lahan == "Gambut" else 0, 3.2, 18, 65.0
    else:
        conf, frp, kedalaman, jarak, angin, luas = 72, 32.0, 0.8 if jenis_lahan == "Gambut" else 0, 5.5, 11, 22.0

    prob_max = round(float(max(probs)) * 100)
    cuplikan = teks.strip().replace("\n", " ")[:48] + ("..." if len(teks.strip()) > 48 else "")
    return {
        "id": f"NLP-{idx:02d}",
        "kecamatan": f"[{nama_model}: {label}] {cuplikan}",
        "kabupaten": info_loc["kabupaten"],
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
        "status": f"Prediksi {nama_model}: {label} ({prob_max}%)",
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


def render_prediction_card(nama_model: str, label: str, probs):
    st.subheader(f"Hasil Model {nama_model}")
    if label == "Tinggi":
        st.error(f"Tingkat Risiko: **{label}**")
    elif label == "Sedang":
        st.warning(f"Tingkat Risiko: **{label}**")
    else:
        st.success(f"Tingkat Risiko: **{label}**")

    c1, c2, c3 = st.columns(3)
    c1.metric("Rendah", f"{probs[0]*100:.1f}%")
    c2.metric("Sedang", f"{probs[1]*100:.1f}%")
    c3.metric("Tinggi", f"{probs[2]*100:.1f}%")


if "laporan_baru" not in st.session_state:
    st.session_state["laporan_baru"] = []

df_dataset = load_dataset()
model_lstm, model_gru, tokenizer, config = load_assets()

tab1, tab2 = st.tabs(["Klasifikasi Teks (LSTM & GRU)", "Dashboard SIPAKAR-BNPB"])

with tab1:
    st.title("Klasifikasi Risiko Karhutla Berbasis Teks (LSTM vs GRU)")
    st.caption("Input manual atau ambil langsung dari Dataset_karhutla_kelompok_XdanThreads.xlsx, lalu kirim ke Dashboard.")

    sumber_mode = st.radio(
        "Sumber Teks Laporan",
        ["Input Manual", "Ambil dari Dataset Excel (.xlsx)"] if df_dataset is not None else ["Input Manual"],
        horizontal=True,
    )

    default_kat = "Kejadian Karhutla"
    default_teks = ""
    default_prov = "Kalimantan Tengah"

    if sumber_mode == "Ambil dari Dataset Excel (.xlsx)" and df_dataset is not None:
        f_col1, f_col2 = st.columns([1, 2])
        with f_col1:
            filter_risiko = st.selectbox("Filter Label Asli Dataset", ["Semua", "Tinggi", "Sedang", "Rendah"])
            df_tampil = df_dataset if filter_risiko == "Semua" else df_dataset[df_dataset["TINGKAT RISIKO"] == filter_risiko]
            baris_idx = st.number_input("Pilih Nomor Baris", min_value=0, max_value=max(0, len(df_tampil) - 1), value=0, step=1)
        row_pilih = df_tampil.iloc[int(baris_idx)]
        default_kat = str(row_pilih["KATEGORI"]) if str(row_pilih["KATEGORI"]) in ["Kejadian Karhutla", "Dampak Karhutla", "Penanganan Karhutla", "Kondisi Karhutla"] else "Kejadian Karhutla"
        default_teks = str(row_pilih["TEKS"])
        default_prov = petakan_provinsi(str(row_pilih["LOKASI"]), default_teks)
        with f_col2:
            st.info(f"**Data Asli Excel** — Lokasi: `{row_pilih['LOKASI']}` | Kategori: `{row_pilih['KATEGORI']}` | Label Asli: **`{row_pilih['TINGKAT RISIKO']}`**")

    col1, col2 = st.columns([1, 2])
    with col1:
        kategori = st.selectbox(
            "Kategori Laporan",
            ["Kejadian Karhutla", "Dampak Karhutla", "Penanganan Karhutla", "Kondisi Karhutla"],
            index=["Kejadian Karhutla", "Dampak Karhutla", "Penanganan Karhutla", "Kondisi Karhutla"].index(default_kat),
        )
        provinsi_pilih = st.selectbox(
            "Lokasi Provinsi",
            list(PROVINSI_KOORD.keys()),
            index=list(PROVINSI_KOORD.keys()).index(default_prov),
        )
        jenis_lahan = st.radio("Jenis Lahan", ["Gambut", "Mineral"], horizontal=True)
        pilihan_model = st.radio("Model Klasifikasi", ["Bandingkan LSTM & GRU", "LSTM", "GRU"], horizontal=False)
    with col2:
        teks_input = st.text_area(
            "Teks Laporan Masyarakat (X / Threads)",
            value=default_teks,
            placeholder="Contoh: URGENT!! Api merambat cepat di area gambut Kalimantan Tengah dekat permukiman warga...",
            height=190,
        )
        kirim_ke_dash = st.checkbox("Otomatis kirim hasil prediksi ke Dashboard SIPAKAR-BNPB", value=True)

    if st.button("Prediksi Tingkat Risiko", type="primary"):
        if not teks_input.strip():
            st.warning("Silakan masukkan teks laporan terlebih dahulu.")
        else:
            prov_final = petakan_provinsi(provinsi_pilih, teks_input, provinsi_pilih)

            if pilihan_model == "Bandingkan LSTM & GRU":
                res_col1, res_col2 = st.columns(2)
                lbl_l, prb_l, fg = predict_risk(kategori, teks_input, model_lstm, tokenizer, config["max_len"], config["th_lstm"])
                lbl_g, prb_g, _ = predict_risk(kategori, teks_input, model_gru, tokenizer, config["max_len"], config["th_gru"])
                with res_col1:
                    render_prediction_card("LSTM", lbl_l, prb_l)
                with res_col2:
                    render_prediction_card("GRU", lbl_g, prb_g)
                label_utama, probs_utama, model_utama = lbl_l, prb_l, "LSTM"
            elif pilihan_model == "LSTM":
                lbl_l, prb_l, fg = predict_risk(kategori, teks_input, model_lstm, tokenizer, config["max_len"], config["th_lstm"])
                render_prediction_card("LSTM", lbl_l, prb_l)
                label_utama, probs_utama, model_utama = lbl_l, prb_l, "LSTM"
            else:
                lbl_g, prb_g, fg = predict_risk(kategori, teks_input, model_gru, tokenizer, config["max_len"], config["th_gru"])
                render_prediction_card("GRU", lbl_g, prb_g)
                label_utama, probs_utama, model_utama = lbl_g, prb_g, "GRU"

            if kirim_ke_dash:
                entri = buat_entri_dashboard(
                    len(st.session_state["laporan_baru"]) + 1,
                    teks_input,
                    prov_final,
                    jenis_lahan,
                    label_utama,
                    probs_utama,
                    model_utama,
                )
                st.session_state["laporan_baru"].insert(0, entri)
                st.info(f"Laporan masuk ke Dashboard SIPAKAR-BNPB ({prov_final}, {label_utama})! Buka tab **Dashboard SIPAKAR-BNPB**.")

            with st.expander("Lihat teks hasil preprocessing (FITUR_GABUNGAN)"):
                st.code(fg, language="text")

with tab2:
    if df_dataset is not None:
        with st.expander("Muat Laporan Langsung dari Dataset Excel ke Dashboard (Prediksi Batch LSTM/GRU)", expanded=False):
            bc1, bc2, bc3, bc4 = st.columns([1, 1, 1, 1])
            with bc1:
                jml_batch = st.slider("Jumlah sampel acak", min_value=5, max_value=30, value=12, step=1)
            with bc2:
                model_batch = st.selectbox("Model Batch", ["LSTM", "GRU"])
            with bc3:
                sertakan_awal = st.checkbox("Gabung data hotspots.json", value=True)
            with bc4:
                if st.button("Proses & Tampilkan ke Dashboard", type="primary"):
                    sampel = df_dataset.sample(n=jml_batch, random_state=None).reset_index(drop=True)
                    mdl = model_lstm if model_batch == "LSTM" else model_gru
                    th = config["th_lstm"] if model_batch == "LSTM" else config["th_gru"]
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
                            buat_entri_dashboard(
                                i + 1,
                                str(row["TEKS"]),
                                prov,
                                lahan,
                                lbls[i],
                                prbs[i],
                                model_batch,
                            )
                        )
                    st.session_state["laporan_baru"] = batch_entries
                    st.rerun()
    else:
        sertakan_awal = True
        st.caption("Tip: Upload `Dataset_karhutla_kelompok_XdanThreads.xlsx` ke repo untuk mengaktifkan prediksi langsung dari dataset.")

    top_bar1, top_bar2 = st.columns([4, 1])
    with top_bar1:
        jml_baru = len(st.session_state["laporan_baru"])
        if jml_baru > 0:
            st.success(f"Terkoneksi dengan model: **{jml_baru} laporan hasil prediksi LSTM/GRU** aktif di Dashboard.")
        else:
            st.info("Menampilkan data awal. Prediksi teks di Tab 1 atau gunakan **Muat Laporan dari Dataset Excel** di atas.")
    with top_bar2:
        if st.button("Reset Dashboard") and st.session_state["laporan_baru"]:
            st.session_state["laporan_baru"] = []
            st.rerun()

    dashboard_html = build_dashboard_html(
        st.session_state["laporan_baru"],
        sertakan_dummy=sertakan_awal if df_dataset is not None else True,
    )
    components.html(dashboard_html, height=980, scrolling=True)