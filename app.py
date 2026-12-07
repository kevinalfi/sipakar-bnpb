import json
import pickle
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
import tensorflow as tf
from tensorflow.keras.preprocessing.sequence import pad_sequences

st.set_page_config(
    page_title="SIPAKAR-BNPB | LSTM & GRU Karhutla",
    layout="wide",
)

BASE_DIR = Path(__file__).parent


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


def clean_text(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"@\w+", " ", text)
    text = text.replace("#", " ")
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def predict_risk(kategori: str, teks: str, model, tokenizer, max_len: int, thresholds):
    teks_bersih = clean_text(teks)
    kat_bersih = clean_text(kategori)
    fitur_gabungan = f"{kat_bersih} {teks_bersih}".strip()

    seq = tokenizer.texts_to_sequences([fitur_gabungan])
    pad = pad_sequences(seq, maxlen=max_len, padding="post", truncating="post")
    probs = model.predict(pad, verbose=0)[0]

    th_rendah, th_sedang = thresholds
    if probs[0] >= th_rendah:
        label = "Rendah"
    elif probs[1] >= th_sedang:
        label = "Sedang"
    else:
        label = "Tinggi"

    return label, probs, fitur_gabungan


def read_first_existing(candidates):
    for name in candidates:
        p = BASE_DIR / name
        if p.exists():
            return p.read_text(encoding="utf-8")
    return ""


def build_dashboard_html() -> str:
    html = read_first_existing(["index.html"])
    css = read_first_existing(["style.css", "css/style.css"])
    js = read_first_existing(["app.js", "data.js", "js/app.js"])
    hotspots_json = read_first_existing(["hotspots.json", "app.json", "data/hotspots.json"])

    if css:
        html = html.replace('<link rel="stylesheet" href="css/style.css" />', f"<style>{css}</style>")
        html = html.replace('<link rel="stylesheet" href="style.css" />', f"<style>{css}</style>")

    if js and hotspots_json:
        js = js.replace(
            "const res = await fetch(SUMBER_DATA);\n    state.semuaData = await res.json();",
            f"state.semuaData = {hotspots_json};",
        )
    if js:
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


tab1, tab2 = st.tabs(["Klasifikasi Teks (LSTM & GRU)", "Dashboard SIPAKAR-BNPB"])

with tab1:
    st.title("Klasifikasi Risiko Karhutla Berbasis Teks (LSTM vs GRU)")
    st.caption("Menggunakan Feature Engineering Kategori, Padding 53 Token, dan Threshold Terkalibrasi.")

    model_lstm, model_gru, tokenizer, config = load_assets()

    col1, col2 = st.columns([1, 2])
    with col1:
        kategori = st.selectbox(
            "Kategori Laporan",
            ["Kejadian Karhutla", "Dampak Karhutla", "Penanganan Karhutla", "Kondisi Karhutla"],
        )
        pilihan_model = st.radio(
            "Pilih Model",
            ["Bandingkan LSTM & GRU", "LSTM", "GRU"],
            horizontal=False,
        )
    with col2:
        teks_input = st.text_area(
            "Teks Laporan Masyarakat (X / Threads)",
            placeholder="Contoh: URGENT!! Api merambat cepat di area gambut dekat permukiman warga...",
            height=150,
        )

    if st.button("Prediksi Tingkat Risiko", type="primary"):
        if not teks_input.strip():
            st.warning("Silakan masukkan teks laporan terlebih dahulu.")
        else:
            if pilihan_model == "Bandingkan LSTM & GRU":
                res_col1, res_col2 = st.columns(2)
                lbl_l, prb_l, fg = predict_risk(
                    kategori, teks_input, model_lstm, tokenizer, config["max_len"], config["th_lstm"]
                )
                lbl_g, prb_g, _ = predict_risk(
                    kategori, teks_input, model_gru, tokenizer, config["max_len"], config["th_gru"]
                )
                with res_col1:
                    render_prediction_card("LSTM", lbl_l, prb_l)
                with res_col2:
                    render_prediction_card("GRU", lbl_g, prb_g)
            elif pilihan_model == "LSTM":
                lbl_l, prb_l, fg = predict_risk(
                    kategori, teks_input, model_lstm, tokenizer, config["max_len"], config["th_lstm"]
                )
                render_prediction_card("LSTM", lbl_l, prb_l)
            else:
                lbl_g, prb_g, fg = predict_risk(
                    kategori, teks_input, model_gru, tokenizer, config["max_len"], config["th_gru"]
                )
                render_prediction_card("GRU", lbl_g, prb_g)

            with st.expander("Lihat teks hasil preprocessing (FITUR_GABUNGAN)"):
                st.code(fg, language="text")

with tab2:
    dashboard_html = build_dashboard_html()
    components.html(dashboard_html, height=980, scrolling=True)