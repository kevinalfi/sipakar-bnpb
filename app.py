from __future__ import annotations

import json
import pickle
import re
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
import tensorflow as tf
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from tensorflow.keras.preprocessing.sequence import pad_sequences

# ============================================================
# SIPAKAR-BNPB | Dashboard klasifikasi risiko karhutla
# Model: LSTM dan GRU
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
LABELS = ["Rendah", "Sedang", "Tinggi"]
CATEGORIES = [
    "Kejadian Karhutla",
    "Dampak Karhutla",
    "Penanganan Karhutla",
    "Kondisi Karhutla",
]
PROVINCES = [
    "Kalimantan Tengah", "Kalimantan Barat", "Kalimantan Selatan",
    "Kalimantan Timur", "Kalimantan Utara", "Riau", "Jambi",
    "Sumatera Selatan", "Sumatera Utara", "Jawa Timur",
    "Nusa Tenggara Timur", "Sulawesi Tengah", "Papua Selatan",
]

st.set_page_config(
    page_title="SIPAKAR-BNPB | Analisis Risiko Karhutla",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
  .stApp { background: #f5f7fb; }
  .block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1450px; }
  .hero { background: linear-gradient(115deg,#111827,#243449); padding: 1.5rem 1.7rem; border-radius: 16px; color: white; margin-bottom: 1.2rem; }
  .hero-kicker { color:#fdba74; font-size:.72rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
  .hero h1 { margin:.35rem 0 .25rem 0; font-size:1.8rem; font-weight:800; }
  .hero p { color:#cbd5e1; margin:0; font-size:.92rem; }
  .metric-card { background:white; border:1px solid #e5eaf1; border-radius:13px; padding:1rem 1.1rem; min-height:108px; }
  .metric-label { color:#64748b; font-size:.78rem; font-weight:600; }
  .metric-value { color:#111827; font-size:1.75rem; font-weight:800; margin-top:.3rem; }
  .metric-note { color:#94a3b8; font-size:.72rem; margin-top:.15rem; }
  .section-note { color:#64748b; font-size:.85rem; }
  .result-box { background:white; border:1px solid #e5eaf1; border-radius:13px; padding:1rem; }
  .risk-low { color:#15803d; font-weight:800; }
  .risk-mid { color:#b45309; font-weight:800; }
  .risk-high { color:#b91c1c; font-weight:800; }
  div[data-testid="stTabs"] button { font-weight:650; }
  footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)


# ------------------------- Asset loading -------------------------
def first_existing(names: list[str]) -> Path | None:
    for name in names:
        path = BASE_DIR / name
        if path.exists():
            return path
    return None


@st.cache_resource(show_spinner="Memuat model LSTM dan GRU...")
def load_assets():
    lstm_path = first_existing(["model_lstm.keras"])
    gru_path = first_existing(["model_gru.keras"])
    tokenizer_path = first_existing(["tokenizer.pkl", "tokenizer.pickle"])
    config_path = first_existing(["model_config.json"])

    missing = [
        label for label, path in [
            ("model_lstm.keras", lstm_path),
            ("model_gru.keras", gru_path),
            ("tokenizer.pkl atau tokenizer.pickle", tokenizer_path),
        ] if path is None
    ]
    if missing:
        raise FileNotFoundError("File model belum tersedia: " + ", ".join(missing))

    model_lstm = tf.keras.models.load_model(lstm_path)
    model_gru = tf.keras.models.load_model(gru_path)
    with open(tokenizer_path, "rb") as file:
        tokenizer = pickle.load(file)

    if config_path:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    else:
        config = {"max_len": 53, "th_lstm": [0.45, 0.65], "th_gru": [0.45, 0.65]}

    config.setdefault("max_len", 53)
    config.setdefault("th_lstm", [0.45, 0.65])
    config.setdefault("th_gru", [0.45, 0.65])
    return model_lstm, model_gru, tokenizer, config


@st.cache_data(show_spinner=False)
def load_dataset():
    path = first_existing([
        "Dataset_karhutla_kelompok_XdanThreads.xlsx",
        "dataset_karhutla.xlsx",
        "dataset.xlsx",
    ])
    if path is None:
        return None
    data = pd.read_excel(path)
    required = {"TEKS", "KATEGORI", "TINGKAT RISIKO"}
    if not required.issubset(data.columns):
        raise ValueError("Dataset harus memiliki kolom TEKS, KATEGORI, dan TINGKAT RISIKO.")
    data = data.dropna(subset=["TEKS", "TINGKAT RISIKO"]).drop_duplicates().reset_index(drop=True)
    return data


# ------------------------- Model inference -------------------------
def clean_text(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"@\w+", " ", text)
    text = text.replace("#", " ")
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def predict_batch(categories, texts, model, tokenizer, max_len: int, thresholds):
    combined = [f"{clean_text(cat)} {clean_text(txt)}".strip() for cat, txt in zip(categories, texts)]
    sequences = tokenizer.texts_to_sequences(combined)
    padded = pad_sequences(sequences, maxlen=max_len, padding="post", truncating="post")
    probabilities = model.predict(padded, verbose=0)

    threshold_low, threshold_medium = thresholds
    predictions = []
    for probability in probabilities:
        if probability[0] >= threshold_low:
            predictions.append("Rendah")
        elif probability[1] >= threshold_medium:
            predictions.append("Sedang")
        else:
            predictions.append("Tinggi")
    return predictions, probabilities


def predict_one(category, text, model, tokenizer, max_len, thresholds):
    predictions, probabilities = predict_batch(
        [category], [text], model, tokenizer, max_len, thresholds
    )
    return predictions[0], probabilities[0]


def normalize_label(value: Any) -> str | None:
    value = str(value).strip().lower()
    mapping = {
        "rendah": "Rendah", "low": "Rendah",
        "sedang": "Sedang", "medium": "Sedang",
        "tinggi": "Tinggi", "high": "Tinggi",
    }
    return mapping.get(value)


def metric_card(label: str, value: str, note: str = ""):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def risk_color(label: str) -> str:
    return {"Rendah": "risk-low", "Sedang": "risk-mid", "Tinggi": "risk-high"}.get(label, "")


# ------------------------- Load resources -------------------------
try:
    model_lstm, model_gru, tokenizer, config = load_assets()
except Exception as error:
    st.error(f"Model belum dapat dimuat: {error}")
    st.info(
        "Letakkan model_lstm.keras, model_gru.keras, tokenizer.pkl (atau tokenizer.pickle), "
        "dan model_config.json di folder yang sama dengan app.py."
    )
    st.stop()

try:
    df = load_dataset()
except Exception as error:
    st.error(f"Dataset gagal dibaca: {error}")
    st.stop()

max_len = int(config["max_len"])
threshold_lstm = config["th_lstm"]
threshold_gru = config["th_gru"]

# ------------------------- Sidebar -------------------------
with st.sidebar:
    st.markdown("## SIPAKAR-BNPB")
    st.caption("Dashboard klasifikasi tingkat risiko kebakaran hutan dan lahan")
    st.divider()
    st.markdown("**Informasi model**")
    st.write(f"Panjang input: `{max_len}` token")
    st.write(f"Threshold LSTM: `{threshold_lstm}`")
    st.write(f"Threshold GRU: `{threshold_gru}`")
    st.divider()
    st.caption("Hasil klasifikasi merupakan prediksi model dari teks laporan, bukan konfirmasi kondisi lapangan.")

# ------------------------- Header -------------------------
st.markdown("""
<div class="hero">
  <div class="hero-kicker">Sistem Informasi Pemantauan Karhutla</div>
  <h1>SIPAKAR-BNPB</h1>
  <p>Analisis tingkat risiko karhutla dan perbandingan performa model LSTM dengan GRU.</p>
</div>
""", unsafe_allow_html=True)

# Dataset overview metrics
if df is not None:
    total_rows = len(df)
    risk_counts = df["TINGKAT RISIKO"].astype(str).str.strip().str.title().value_counts()
    province_count = df["LOKASI"].nunique() if "LOKASI" in df.columns else 0
else:
    total_rows, risk_counts, province_count = 0, pd.Series(dtype=int), 0

reported_metrics = st.columns(4)
with reported_metrics[0]:
    metric_card("Jumlah data dataset", f"{total_rows:,}".replace(",", "."), "Baris setelah pembersihan")
with reported_metrics[1]:
    metric_card("Akurasi LSTM", "79,67%", "Hasil pengujian penelitian")
with reported_metrics[2]:
    metric_card("Akurasi GRU", "79,34%", "Hasil pengujian penelitian")
with reported_metrics[3]:
    metric_card("Jumlah label risiko", "3", "Rendah, Sedang, Tinggi")

st.caption("Angka akurasi pada kartu merupakan hasil pengujian penelitian yang telah dilaporkan, bukan dihitung ulang dari seluruh dataset yang dimuat.")

# ------------------------- Main tabs -------------------------
tab_overview, tab_predict, tab_compare, tab_dataset = st.tabs([
    "Ringkasan Dataset", "Prediksi Laporan", "Evaluasi LSTM vs GRU", "Data dan Sebaran Lokasi"
])

with tab_overview:
    st.subheader("Distribusi tingkat risiko dalam dataset")
    if df is None:
        st.warning("Dataset Excel belum ditemukan. Tambahkan file dataset ke folder aplikasi.")
    else:
        left, right = st.columns([1, 1.15])
        with left:
            counts = df["TINGKAT RISIKO"].astype(str).str.strip().str.title().value_counts()
            counts = counts.reindex(LABELS, fill_value=0)
            st.bar_chart(counts, horizontal=True)
        with right:
            st.dataframe(
                pd.DataFrame({"Tingkat Risiko": counts.index, "Jumlah Data": counts.values}),
                hide_index=True, use_container_width=True
            )
            st.markdown("**Komposisi kategori laporan**")
            if "KATEGORI" in df.columns:
                category_counts = df["KATEGORI"].fillna("Tidak diketahui").value_counts()
                st.dataframe(category_counts.rename_axis("Kategori").reset_index(name="Jumlah"),
                             hide_index=True, use_container_width=True)

with tab_predict:
    st.subheader("Klasifikasi laporan baru")
    st.markdown('<p class="section-note">Masukkan teks laporan. Kedua model akan memproses input yang sama agar hasilnya bisa dibandingkan langsung.</p>', unsafe_allow_html=True)
    c1, c2 = st.columns([1, 1])
    with c1:
        input_category = st.selectbox("Kategori laporan", CATEGORIES)
        input_location = st.selectbox("Provinsi yang tercantum pada laporan", PROVINCES)
    with c2:
        st.markdown("**Catatan lokasi**")
        st.info("Provinsi dipilih sebagai informasi laporan. Model LSTM dan GRU tidak menghasilkan koordinat geografis.")
    input_text = st.text_area(
        "Isi laporan", height=155,
        placeholder="Contoh: Terjadi kebakaran lahan di wilayah ... Asap mulai terlihat dan api mendekati ..."
    )
    run_prediction = st.button("Bandingkan Prediksi LSTM dan GRU", type="primary", use_container_width=True)
    if run_prediction:
        if not input_text.strip():
            st.warning("Isi teks laporan terlebih dahulu.")
        else:
            pred_lstm, prob_lstm = predict_one(
                input_category, input_text, model_lstm, tokenizer, max_len, threshold_lstm
            )
            pred_gru, prob_gru = predict_one(
                input_category, input_text, model_gru, tokenizer, max_len, threshold_gru
            )
            st.session_state["latest_prediction"] = {
                "category": input_category,
                "location": input_location,
                "text": input_text,
                "lstm": (pred_lstm, prob_lstm.tolist()),
                "gru": (pred_gru, prob_gru.tolist()),
            }

    latest = st.session_state.get("latest_prediction")
    if latest:
        st.divider()
        st.markdown(f"**Wilayah laporan:** {latest['location']}  ·  **Kategori:** {latest['category']}")
        col_l, col_g = st.columns(2)
        for col, model_name, key in [
            (col_l, "LSTM", "lstm"), (col_g, "GRU", "gru")
        ]:
            label, probabilities = latest[key]
            with col:
                st.markdown(f"<div class='result-box'><div class='metric-label'>HASIL MODEL {model_name}</div><div class='metric-value {risk_color(label)}'>{label}</div></div>", unsafe_allow_html=True)
                st.markdown("**Nilai probabilitas keluaran**")
                prob_df = pd.DataFrame({"Kelas": LABELS, "Probabilitas": probabilities})
                st.bar_chart(prob_df.set_index("Kelas"))
                st.dataframe(
                    pd.DataFrame({"Kelas": LABELS, "Probabilitas": [f"{p:.4f}" for p in probabilities]}),
                    hide_index=True, use_container_width=True
                )
        if latest["lstm"][0] == latest["gru"][0]:
            st.success(f"Kedua model menghasilkan klasifikasi yang sama: {latest['lstm'][0]}.")
        else:
            st.warning(f"Hasil berbeda: LSTM = {latest['lstm'][0]}, sedangkan GRU = {latest['gru'][0]}.")

with tab_compare:
    st.subheader("Perbandingan hasil pengujian penelitian")
    st.markdown('<p class="section-note">Gunakan metrik dari hasil eksperimen penelitian sebagai ringkasan. Nilai ini tidak dihitung dari sampel acak di bawah.</p>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1: metric_card("Akurasi LSTM", "79,67%", "Data uji penelitian")
    with m2: metric_card("Akurasi GRU", "79,34%", "Data uji penelitian")
    with m3: metric_card("Macro F1 LSTM", "0,77", "Data uji penelitian")
    with m4: metric_card("Macro F1 GRU", "0,75", "Data uji penelitian")

    compare_df = pd.DataFrame({
        "Model": ["LSTM", "GRU"],
        "Akurasi": [79.67, 79.34],
        "Macro F1": [0.77, 0.75],
        "Weighted F1": [0.78, 0.77],
    }).set_index("Model")
    st.markdown("**Perbandingan metrik**")
    st.dataframe(compare_df, use_container_width=True)
    st.markdown("**Perbandingan akurasi**")
    st.bar_chart(compare_df[["Akurasi"]])
    st.info("Berdasarkan angka pengujian yang dilaporkan, LSTM memiliki akurasi dan Macro F1 sedikit lebih tinggi daripada GRU. Selisih ini tidak dengan sendirinya membuktikan bahwa LSTM selalu lebih baik pada setiap laporan.")

    st.divider()
    st.subheader("Uji ulang pada sampel dataset")
    if df is None:
        st.warning("Dataset Excel belum tersedia.")
    else:
        max_sample = min(500, len(df))
        if max_sample < 1:
            st.warning("Dataset tidak memiliki baris yang bisa diuji.")
            sample_size = 0
        else:
            min_sample = 10 if max_sample >= 10 else 1
            step_sample = 10 if max_sample >= 10 else 1
            sample_size = st.slider(
                "Jumlah baris untuk diuji ulang",
                min_value=min_sample,
                max_value=max_sample,
                value=min(100, max_sample),
                step=step_sample,
            )
        if st.button("Jalankan evaluasi sampel", type="secondary"):
            sample = df.sample(n=min(sample_size, len(df)), random_state=42).copy()
            y_true = sample["TINGKAT RISIKO"].map(normalize_label)
            valid = y_true.notna()
            sample = sample.loc[valid].copy()
            y_true = y_true.loc[valid]
            if sample.empty:
                st.error("Label pada kolom TINGKAT RISIKO tidak cocok dengan Rendah, Sedang, atau Tinggi.")
            else:
                p_lstm, _ = predict_batch(sample["KATEGORI"].fillna("").tolist(), sample["TEKS"].astype(str).tolist(), model_lstm, tokenizer, max_len, threshold_lstm)
                p_gru, _ = predict_batch(sample["KATEGORI"].fillna("").tolist(), sample["TEKS"].astype(str).tolist(), model_gru, tokenizer, max_len, threshold_gru)
                result_rows = []
                for model_name, predictions in [("LSTM", p_lstm), ("GRU", p_gru)]:
                    result_rows.append({
                        "Model": model_name,
                        "Akurasi sampel": accuracy_score(y_true, predictions),
                        "Macro F1 sampel": f1_score(y_true, predictions, labels=LABELS, average="macro", zero_division=0),
                        "Weighted F1 sampel": f1_score(y_true, predictions, labels=LABELS, average="weighted", zero_division=0),
                    })
                st.session_state["sample_eval"] = (pd.DataFrame(result_rows), y_true.tolist(), p_lstm, p_gru)
        if "sample_eval" in st.session_state:
            metrics, y_true_list, p_lstm, p_gru = st.session_state["sample_eval"]
            st.dataframe(metrics.style.format({"Akurasi sampel": "{:.4f}", "Macro F1 sampel": "{:.4f}", "Weighted F1 sampel": "{:.4f}"}), use_container_width=True)
            chosen = st.radio("Tampilkan confusion matrix", ["LSTM", "GRU"], horizontal=True, key="cm_model")
            predictions = p_lstm if chosen == "LSTM" else p_gru
            cm = confusion_matrix(y_true_list, predictions, labels=LABELS)
            st.caption(f"Confusion matrix — {chosen}; urutan label: Rendah, Sedang, Tinggi.")
            st.dataframe(pd.DataFrame(cm, index=[f"Aktual {x}" for x in LABELS], columns=[f"Prediksi {x}" for x in LABELS]), use_container_width=True)
            st.caption("Hasil evaluasi sampel dapat berbeda dari hasil pengujian utama karena ukuran dan komposisi sampelnya berbeda.")

with tab_dataset:
    st.subheader("Sebaran laporan berdasarkan lokasi dalam dataset")
    if df is None:
        st.warning("Dataset Excel belum ditemukan.")
    elif "LOKASI" not in df.columns:
        st.warning("Kolom LOKASI tidak tersedia pada dataset.")
    else:
        locations = df["LOKASI"].fillna("Tidak diketahui").astype(str).str.strip()
        location_counts = locations.value_counts().head(20)
        st.markdown('<p class="section-note">Grafik berikut menghitung jumlah laporan berdasarkan isi kolom LOKASI. Ini bukan peta titik api atau koordinat hasil prediksi model.</p>', unsafe_allow_html=True)
        st.bar_chart(location_counts, horizontal=True)
        st.markdown("**Jumlah laporan per lokasi**")
        st.dataframe(location_counts.rename_axis("Lokasi pada dataset").reset_index(name="Jumlah laporan"), hide_index=True, use_container_width=True)

    if df is not None:
        st.divider()
        st.subheader("Pratinjau dataset")
        st.dataframe(df.head(100), use_container_width=True, hide_index=True)
        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Unduh data yang dimuat (CSV)", data=csv, file_name="dataset_karhutla.csv", mime="text/csv")

st.divider()
st.caption("SIPAKAR-BNPB · Dashboard penelitian klasifikasi tingkat risiko karhutla menggunakan LSTM dan GRU.")
