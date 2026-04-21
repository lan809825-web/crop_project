"""
app.py
======
Giao diện web Streamlit chuyên nghiệp — Nhận Diện Cây Lương Thực.

Cách chạy:
    streamlit run app.py
"""

import io
import json
import sys
import numpy as np
from pathlib import Path
from datetime import datetime

import streamlit as st
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from config import (
    CLASSES, CLASS_INFO, BEST_MODEL_PATH,
    APP_TITLE, APP_ICON, NUM_CLASSES,
    MODEL_DIR, HISTORY_PATH, CROP_DETAILS,
)


# ── Cấu hình trang ────────────────────────────────────────
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ── CSS chuyên nghiệp ─────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Reset & Global ─── */
* { font-family: 'Inter', sans-serif !important; }
.stApp {
    background: linear-gradient(160deg, #0a0e1a 0%, #111827 40%, #0f172a 100%);
}

/* Hide default Streamlit elements */
#MainMenu, header, footer { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; max-width: 1200px; }

/* ── Hero Header ─── */
.hero-header {
    text-align: center;
    padding: 2rem 1rem 1.5rem;
    margin-bottom: 1.5rem;
}
.hero-header h1 {
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(135deg, #34d399, #3b82f6, #8b5cf6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    letter-spacing: -0.5px;
}
.hero-subtitle {
    color: #94a3b8;
    font-size: 1rem;
    font-weight: 400;
    margin-top: 0.4rem;
}

/* ── Glass Card ─── */
.glass-card {
    background: rgba(30, 41, 59, 0.6);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(148, 163, 184, 0.1);
    border-radius: 16px;
    padding: 1.8rem;
    margin-bottom: 1rem;
    transition: all 0.3s ease;
}
.glass-card:hover {
    border-color: rgba(99, 102, 241, 0.3);
    box-shadow: 0 8px 32px rgba(99, 102, 241, 0.08);
}

/* ── Upload Area ─── */
.upload-zone {
    border: 2px dashed rgba(99, 102, 241, 0.4);
    border-radius: 16px;
    padding: 3rem 2rem;
    text-align: center;
    background: rgba(99, 102, 241, 0.04);
    transition: all 0.3s ease;
    cursor: pointer;
}
.upload-zone:hover {
    border-color: rgba(99, 102, 241, 0.8);
    background: rgba(99, 102, 241, 0.08);
}
.upload-icon { font-size: 3rem; margin-bottom: 0.5rem; }
.upload-text { color: #94a3b8; font-size: 0.95rem; }
.upload-hint { color: #64748b; font-size: 0.8rem; margin-top: 0.3rem; }

/* ── Result Card ─── */
.result-card {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.12), rgba(59, 130, 246, 0.08));
    border: 1px solid rgba(16, 185, 129, 0.25);
    border-radius: 16px;
    padding: 1.8rem;
    text-align: center;
    animation: fadeInUp 0.6s ease;
}
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}
.result-emoji { font-size: 3.5rem; margin-bottom: 0.4rem; }
.result-name {
    font-size: 1.8rem;
    font-weight: 700;
    color: #f1f5f9;
    margin: 0.2rem 0;
}
.result-english {
    color: #64748b;
    font-size: 0.85rem;
    font-weight: 400;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.result-conf {
    margin-top: 0.8rem;
    font-size: 2.2rem;
    font-weight: 800;
}
.conf-label {
    font-size: 0.75rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 0.2rem;
}
.conf-high  { color: #34d399; }
.conf-med   { color: #fbbf24; }
.conf-low   { color: #f87171; }

/* ── Top-3 Bars ─── */
.top3-container { margin-top: 1.2rem; }
.top3-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 14px;
    margin: 6px 0;
    background: rgba(30, 41, 59, 0.5);
    border-radius: 10px;
    transition: all 0.2s ease;
}
.top3-item:hover { background: rgba(30, 41, 59, 0.8); }
.top3-emoji { font-size: 1.4rem; }
.top3-name  { flex: 1; color: #e2e8f0; font-weight: 500; font-size: 0.9rem; }
.top3-bar-bg {
    flex: 2;
    height: 8px;
    background: rgba(148, 163, 184, 0.15);
    border-radius: 4px;
    overflow: hidden;
}
.top3-bar-fill {
    height: 100%;
    border-radius: 4px;
    transition: width 0.8s ease;
}
.top3-pct { color: #94a3b8; font-size: 0.85rem; font-weight: 600; min-width: 55px; text-align: right; }

/* ── Crop Grid ─── */
.crop-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-top: 0.6rem;
}
.crop-chip {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(148, 163, 184, 0.1);
    border-radius: 10px;
    padding: 10px 8px;
    text-align: center;
    transition: all 0.3s ease;
}
.crop-chip:hover {
    border-color: rgba(99, 102, 241, 0.4);
    transform: translateY(-2px);
}
.crop-chip-emoji { font-size: 1.4rem; }
.crop-chip-name  { color: #e2e8f0; font-size: 0.8rem; font-weight: 500; margin-top: 2px; }

/* ── Stat Cards ─── */
.stat-row { display: flex; gap: 12px; margin-top: 1rem; }
.stat-card {
    flex: 1;
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(148, 163, 184, 0.1);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
}
.stat-value {
    font-size: 1.6rem;
    font-weight: 700;
    background: linear-gradient(135deg, #34d399, #3b82f6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.stat-label { color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; margin-top: 2px; }

/* ── Image preview ─── */
.image-preview {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(148, 163, 184, 0.15);
}

/* ── Footer ─── */
.app-footer {
    text-align: center;
    padding: 2rem 0 1rem;
    color: #475569;
    font-size: 0.78rem;
}
.app-footer a { color: #6366f1; text-decoration: none; }

/* Fix Streamlit widget colors for dark theme */
.stFileUploader > div { border: none !important; }
.stFileUploader label { color: #94a3b8 !important; }
div[data-testid="stFileUploadDropzone"] {
    background: rgba(99, 102, 241, 0.04) !important;
    border: 2px dashed rgba(99, 102, 241, 0.35) !important;
    border-radius: 14px !important;
}
div[data-testid="stFileUploadDropzone"]:hover {
    border-color: rgba(99, 102, 241, 0.7) !important;
    background: rgba(99, 102, 241, 0.08) !important;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    background: rgba(30, 41, 59, 0.4);
    border-radius: 12px;
    padding: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    color: #94a3b8 !important;
    font-weight: 500 !important;
    padding: 8px 20px !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(99, 102, 241, 0.2) !important;
    color: #e2e8f0 !important;
}
.stDownloadButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.5rem !important;
}
.stDownloadButton > button:hover {
    background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.3) !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Tải model (cache) ─────────────────────────────────────
@st.cache_resource(show_spinner="Đang tải mô hình AI...")
def load_model_cached():
    if not BEST_MODEL_PATH.exists():
        return None
    import tensorflow as tf
    m = tf.keras.models.load_model(str(BEST_MODEL_PATH))
    return m


@st.cache_data(show_spinner=False)
def load_history():
    if not HISTORY_PATH.exists():
        return None
    with open(HISTORY_PATH) as f:
        return json.load(f)


# ── Tiền xử lý ảnh ───────────────────────────────────────
def preprocess(img: Image.Image, model) -> np.ndarray:
    _, h, w, _ = model.input_shape
    img = img.convert("RGB").resize((w, h), Image.LANCZOS)
    arr = np.array(img, dtype=np.float32)

    bname = "mobilenetv2"
    if model.name.startswith("CropClassifier_"):
        bname = model.name.split("_", 1)[1]

    from utils.model import BACKBONES
    if bname in BACKBONES and BACKBONES[bname].get("prep"):
        arr = BACKBONES[bname]["prep"](arr)
    else:
        arr = arr / 255.0

    return np.expand_dims(arr, 0)


# ── Dự đoán ───────────────────────────────────────────────
def run_predict(img: Image.Image, model) -> dict:
    arr  = preprocess(img, model)
    prob = model.predict(arr, verbose=0)[0]
    top3 = np.argsort(prob)[::-1][:3]
    return {
        "class":      CLASSES[top3[0]],
        "confidence": float(prob[top3[0]]),
        "top3":       [{"class": CLASSES[i], "prob": float(prob[i])} for i in top3],
        "all":        {CLASSES[i]: float(prob[i]) for i in range(len(CLASSES))},
    }


# ── Biểu đồ xác suất (dark theme) ───────────────────────
def make_prob_chart(all_probs: dict) -> bytes:
    fig, ax = plt.subplots(figsize=(7, 3.2))
    fig.patch.set_facecolor('#111827')
    ax.set_facecolor('#111827')

    names  = [CLASS_INFO[c]["vi"] for c in CLASSES]
    values = [all_probs[c] * 100 for c in CLASSES]

    # Gradient colors
    colors = []
    for v in values:
        if v == max(values):
            colors.append('#34d399')
        elif v > 10:
            colors.append('#3b82f6')
        else:
            colors.append('#334155')

    bars = ax.barh(names, values, color=colors, height=0.6, edgecolor='none')
    for bar, v in zip(bars, values):
        if v > 0.5:
            ax.text(min(v + 1, 96), bar.get_y() + bar.get_height() / 2,
                    f"{v:.1f}%", va="center", fontsize=9, color='#94a3b8', fontweight='500')

    ax.set_xlim(0, 110)
    ax.set_xlabel("Xác suất (%)", fontsize=10, color='#64748b')
    ax.tick_params(colors='#94a3b8', labelsize=9)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)
    ax.xaxis.set_visible(False)
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor='#111827', edgecolor='none')
    plt.close()
    return buf.getvalue()


# ── History chart (dark theme) ────────────────────────────
def make_history_chart(hist: dict) -> bytes:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.5))
    fig.patch.set_facecolor('#111827')
    for ax in [ax1, ax2]:
        ax.set_facecolor('#111827')
        ax.tick_params(colors='#94a3b8')
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_edgecolor('#334155')

    ep = range(1, len(hist.get("accuracy", [])) + 1)

    ax1.plot(ep, hist.get("accuracy", []),     color="#34d399", label="Train", lw=2)
    ax1.plot(ep, hist.get("val_accuracy", []), color="#f472b6", label="Val",   lw=2, ls="--")
    ax1.set_title("Accuracy", color='#e2e8f0', fontsize=12, fontweight='600')
    ax1.set_ylim(0, 1.05)
    ax1.legend(facecolor='#1e293b', edgecolor='#334155', labelcolor='#94a3b8')
    ax1.grid(alpha=0.1, color='#94a3b8')

    ax2.plot(ep, hist.get("loss", []),     color="#34d399", label="Train", lw=2)
    ax2.plot(ep, hist.get("val_loss", []), color="#f472b6", label="Val",   lw=2, ls="--")
    ax2.set_title("Loss", color='#e2e8f0', fontsize=12, fontweight='600')
    ax2.legend(facecolor='#1e293b', edgecolor='#334155', labelcolor='#94a3b8')
    ax2.grid(alpha=0.1, color='#94a3b8')

    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor='#111827', edgecolor='none')
    plt.close()
    return buf.getvalue()


# ════════════════════════════════════════════════════════════
# HERO HEADER
# ════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-header">
    <h1>🌾 Nhận Diện Cây Lương Thực</h1>
    <div class="hero-subtitle">Hệ thống AI nhận diện 8 loại cây lương thực từ ảnh — Nhanh chóng & Chính xác</div>
</div>
""", unsafe_allow_html=True)

# Crop chips
chips_html = '<div class="crop-grid">'
for cls, info in CLASS_INFO.items():
    chips_html += f'''
    <div class="crop-chip">
        <div class="crop-chip-emoji">{info["emoji"]}</div>
        <div class="crop-chip-name">{info["vi"]}</div>
    </div>'''
chips_html += '</div>'
st.markdown(chips_html, unsafe_allow_html=True)

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# TABS
# ════════════════════════════════════════════════════════════
tab_predict, tab_batch, tab_analysis, tab_about = st.tabs([
    "🔍 Nhận diện", "📁 Hàng loạt", "📈 Phân tích", "ℹ️ Về dự án"
])


# ──────────────────────────────────────────────────────────
# Tab 1: Nhận diện đơn lẻ
# ──────────────────────────────────────────────────────────
with tab_predict:
    model = load_model_cached()
    if model is None:
        st.error("⚠️ Chưa có mô hình. Chạy `python train.py` để huấn luyện.", icon="⚠️")
        st.stop()

    col_upload, col_result = st.columns([1, 1], gap="large")

    with col_upload:
        uploaded = st.file_uploader(
            "Chọn ảnh cây lương thực",
            type=["jpg", "jpeg", "png", "webp"],
            help="Hỗ trợ JPG, PNG, WebP. Ảnh rõ nét cho kết quả tốt nhất.",
        )

        if uploaded:
            img = Image.open(uploaded).convert("RGB")
            st.image(img, use_container_width=True)
            st.caption(f"{uploaded.name} - {img.size[0]}x{img.size[1]} px")

    with col_result:
        if not uploaded:
            st.markdown("""
            <div class="glass-card" style="display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:300px;">
                <div style="font-size:3rem;opacity:0.3">🔍</div>
                <div style="color:#475569;font-size:0.95rem;margin-top:0.5rem">Tải ảnh lên để bắt đầu nhận diện</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            with st.spinner("🤖 AI đang phân tích..."):
                result = run_predict(img, model)

            cls  = result["class"]
            info = CLASS_INFO[cls]
            conf = result["confidence"] * 100
            conf_class = "conf-high" if conf >= 80 else "conf-med" if conf >= 60 else "conf-low"

            # Main result
            st.markdown(f"""
            <div class="result-card">
                <div class="result-emoji">{info['emoji']}</div>
                <div class="result-name">{info['vi']}</div>
                <div class="result-english">{info['en']}</div>
                <div class="conf-label">Độ tin cậy</div>
                <div class="result-conf {conf_class}">{conf:.1f}%</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

            # Top-3 predictions
            top3_html = '<div class="top3-container">'
            bar_colors = ['#34d399', '#3b82f6', '#8b5cf6']
            for idx, r in enumerate(result["top3"]):
                ci = CLASS_INFO[r["class"]]
                p  = r["prob"] * 100
                color = bar_colors[idx] if idx < 3 else '#64748b'
                top3_html += f'''
                <div class="top3-item">
                    <div class="top3-emoji">{ci["emoji"]}</div>
                    <div class="top3-name">{ci["vi"]}</div>
                    <div class="top3-bar-bg">
                        <div class="top3-bar-fill" style="width:{p}%;background:{color}"></div>
                    </div>
                    <div class="top3-pct">{p:.1f}%</div>
                </div>'''
            top3_html += '</div>'
            st.markdown(top3_html, unsafe_allow_html=True)

            st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

            # Distribution chart
            st.image(make_prob_chart(result["all"]), use_container_width=True)

            # Download
            st.download_button(
                "Tải kết quả JSON",
                data=json.dumps({
                    "file": uploaded.name,
                    "predicted": cls,
                    "name_vi": info["vi"],
                    "name_en": info["en"],
                    "confidence": round(conf, 2),
                    "top3": result["top3"],
                    "timestamp": datetime.now().isoformat(),
                }, indent=2, ensure_ascii=False),
                file_name=f"result_{uploaded.name}.json",
                mime="application/json",
                use_container_width=True,
            )

    # ── Crop Details Panel (full width, below columns) ────
    if uploaded and result:
        details = CROP_DETAILS.get(cls, {})
        if details:
            st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

            st.markdown(f"""
            <div class="glass-card">
                <h2 style="color:#e2e8f0;margin-top:0;font-size:1.4rem">
                    {info['emoji']} Thông tin về {info['vi']} ({info['en']})
                </h2>
                <p style="color:#94a3b8;line-height:1.8;margin-bottom:1.2rem">{details.get('mo_ta', '')}</p>
            </div>
            """, unsafe_allow_html=True)

            col_a, col_b, col_c = st.columns(3, gap="medium")

            with col_a:
                st.markdown(f"""
                <div class="glass-card">
                    <h3 style="color:#34d399;margin-top:0;font-size:1rem">Phân loại</h3>
                    <div style="color:#94a3b8;font-size:0.9rem;line-height:2">
                        <div><span style="color:#64748b">Tên khoa học:</span> <em style="color:#e2e8f0">{details.get('ten_khoa_hoc', 'N/A')}</em></div>
                        <div><span style="color:#64748b">Họ:</span> <span style="color:#e2e8f0">{details.get('ho', 'N/A')}</span></div>
                        <div><span style="color:#64748b">Thời gian sinh trưởng:</span> <span style="color:#e2e8f0">{details.get('thoi_gian_sinh_truong', 'N/A')}</span></div>
                        <div><span style="color:#64748b">Mùa vụ:</span> <span style="color:#e2e8f0">{details.get('mua_vu', 'N/A')}</span></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col_b:
                st.markdown(f"""
                <div class="glass-card">
                    <h3 style="color:#3b82f6;margin-top:0;font-size:1rem">Điều kiện trồng trọt</h3>
                    <div style="color:#94a3b8;font-size:0.9rem;line-height:2">
                        <div><span style="color:#64748b">Nhiệt độ:</span> <span style="color:#e2e8f0">{details.get('nhiet_do', 'N/A')}</span></div>
                        <div><span style="color:#64748b">Lượng mưa:</span> <span style="color:#e2e8f0">{details.get('luong_mua', 'N/A')}</span></div>
                        <div><span style="color:#64748b">Đất:</span> <span style="color:#e2e8f0">{details.get('dat', 'N/A')}</span></div>
                        <div><span style="color:#64748b">Vùng trồng:</span> <span style="color:#e2e8f0">{details.get('vung_trong', 'N/A')}</span></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col_c:
                st.markdown(f"""
                <div class="glass-card">
                    <h3 style="color:#8b5cf6;margin-top:0;font-size:1rem">Giá trị &amp; Sản phẩm</h3>
                    <div style="color:#94a3b8;font-size:0.9rem;line-height:2">
                        <div><span style="color:#64748b">Sản phẩm:</span> <span style="color:#e2e8f0">{details.get('san_pham', 'N/A')}</span></div>
                        <div><span style="color:#64748b">Dinh dưỡng:</span> <span style="color:#e2e8f0">{details.get('dinh_duong', 'N/A')}</span></div>
                        <div><span style="color:#64748b">Sản lượng VN:</span> <span style="color:#e2e8f0">{details.get('san_luong_vn', 'N/A')}</span></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────
# Tab 2: Dự đoán hàng loạt
# ──────────────────────────────────────────────────────────
with tab_batch:
    st.markdown("""
    <div class="glass-card">
        <h3 style="color:#e2e8f0;margin-top:0">📁 Nhận diện hàng loạt</h3>
        <p style="color:#94a3b8;font-size:0.9rem">Tải lên nhiều ảnh cùng lúc để nhận diện tất cả</p>
    </div>
    """, unsafe_allow_html=True)

    model_b = load_model_cached()
    if model_b is None:
        st.warning("Chưa có mô hình. Chạy `python train.py` trước.")
    else:
        multi = st.file_uploader(
            "Chọn nhiều ảnh",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
            label_visibility="collapsed",
        )

        if multi:
            st.info(f"📎 Đã chọn **{len(multi)} ảnh**. Nhấn nút bên dưới để bắt đầu.")
            if st.button("🚀 Nhận diện tất cả", type="primary", use_container_width=True):
                results = []
                prog = st.progress(0, text="Đang xử lý...")
                for i, f in enumerate(multi):
                    img  = Image.open(f).convert("RGB")
                    res  = run_predict(img, model_b)
                    ci   = CLASS_INFO[res["class"]]
                    results.append({
                        "File": f.name,
                        "Loại cây": f"{ci['emoji']} {ci['vi']}",
                        "Tiếng Anh": res["class"],
                        "Tin cậy": f"{res['confidence']*100:.1f}%",
                    })
                    prog.progress((i + 1) / len(multi), text=f"Xử lý {i+1}/{len(multi)}...")

                prog.empty()
                import pandas as pd
                df = pd.DataFrame(results)
                st.dataframe(df, use_container_width=True, hide_index=True)
                st.download_button(
                    "💾 Tải CSV",
                    data=df.to_csv(index=False, encoding="utf-8-sig"),
                    file_name="batch_results.csv",
                    mime="text/csv",
                    use_container_width=True,
                )


# ──────────────────────────────────────────────────────────
# Tab 3: Phân tích mô hình
# ──────────────────────────────────────────────────────────
with tab_analysis:
    st.markdown("""
    <div class="glass-card">
        <h3 style="color:#e2e8f0;margin-top:0">📈 Phân tích hiệu suất mô hình</h3>
    </div>
    """, unsafe_allow_html=True)

    # Model stats
    eval_path = MODEL_DIR / "eval_results.json"
    if eval_path.exists():
        with open(eval_path) as f:
            ev = json.load(f)
        acc = ev.get('accuracy', 0) * 100
        f1  = ev.get('f1', 0) * 100
        bb  = ev.get('backbone', 'N/A')

        st.markdown(f"""
        <div class="stat-row">
            <div class="stat-card">
                <div class="stat-value">{acc:.1f}%</div>
                <div class="stat-label">Accuracy</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{f1:.1f}%</div>
                <div class="stat-label">F1 Score</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{NUM_CLASSES}</div>
                <div class="stat-label">Classes</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="-webkit-text-fill-color:#e2e8f0;font-size:1rem">{bb}</div>
                <div class="stat-label">Backbone</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    hist = load_history()
    if hist:
        st.image(make_history_chart(hist), use_container_width=True)

        best_acc = max(hist.get("val_accuracy", [0])) * 100
        st.markdown(f"""
        <div style="text-align:center;color:#94a3b8;font-size:0.85rem;margin-top:-6px">
            Val Accuracy tốt nhất: <strong style="color:#34d399">{best_acc:.1f}%</strong>
            · Tổng epochs: <strong style="color:#3b82f6">{len(hist.get("accuracy", []))}</strong>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Chưa có dữ liệu huấn luyện.")

    # Confusion matrix
    cm_path = MODEL_DIR / "confusion_matrix.png"
    if cm_path.exists():
        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        with st.expander("🔲 Confusion Matrix", expanded=False):
            st.image(str(cm_path), use_container_width=True)
            st.caption("Đường chéo = dự đoán đúng · Ô ngoài = nhầm lẫn")


# ──────────────────────────────────────────────────────────
# Tab 4: Giới thiệu
# ──────────────────────────────────────────────────────────
with tab_about:
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("""
        <div class="glass-card">
            <h3 style="color:#e2e8f0;margin-top:0">🎯 Mục tiêu</h3>
            <p style="color:#94a3b8;line-height:1.7">
                Xây dựng hệ thống nhận diện <strong style="color:#e2e8f0">8 loại cây lương thực</strong>
                phổ biến tại Việt Nam và châu Á từ ảnh lá hoặc cây,
                sử dụng kỹ thuật <strong style="color:#e2e8f0">Deep Learning</strong>
                với Transfer Learning.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="glass-card">
            <h3 style="color:#e2e8f0;margin-top:0">⚙️ Công nghệ</h3>
            <div style="color:#94a3b8">
                <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #1e293b">
                    <span>🐍 Python 3.10</span><span style="color:#64748b">Ngôn ngữ</span>
                </div>
                <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #1e293b">
                    <span>🧠 TensorFlow 2.x</span><span style="color:#64748b">Deep Learning</span>
                </div>
                <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #1e293b">
                    <span>📱 MobileNetV2</span><span style="color:#64748b">Backbone</span>
                </div>
                <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #1e293b">
                    <span>🌐 Streamlit</span><span style="color:#64748b">Web UI</span>
                </div>
                <div style="display:flex;justify-content:space-between;padding:8px 0">
                    <span>📊 scikit-learn</span><span style="color:#64748b">Đánh giá</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="glass-card">
            <h3 style="color:#e2e8f0;margin-top:0">🏗️ Kiến trúc mô hình</h3>
            <div style="color:#94a3b8;font-family:'Courier New',monospace !important;font-size:0.85rem;line-height:2">
                <div style="text-align:center">
                    <div style="background:#1e293b;border-radius:8px;padding:8px;margin:4px 0">📷 Ảnh đầu vào (224×224×3)</div>
                    <div style="color:#34d399;font-size:1.2rem">↓</div>
                    <div style="background:linear-gradient(135deg,rgba(99,102,241,0.2),rgba(139,92,246,0.2));border:1px solid rgba(99,102,241,0.3);border-radius:8px;padding:8px;margin:4px 0">🧠 MobileNetV2 (ImageNet)</div>
                    <div style="color:#34d399;font-size:1.2rem">↓</div>
                    <div style="background:#1e293b;border-radius:8px;padding:8px;margin:4px 0">Global Average Pooling</div>
                    <div style="color:#34d399;font-size:1.2rem">↓</div>
                    <div style="background:#1e293b;border-radius:8px;padding:8px;margin:4px 0">Dense(512) → BN → ReLU → Dropout</div>
                    <div style="color:#34d399;font-size:1.2rem">↓</div>
                    <div style="background:#1e293b;border-radius:8px;padding:8px;margin:4px 0">Dense(256) → BN → ReLU → Dropout</div>
                    <div style="color:#34d399;font-size:1.2rem">↓</div>
                    <div style="background:linear-gradient(135deg,rgba(52,211,153,0.2),rgba(59,130,246,0.2));border:1px solid rgba(52,211,153,0.3);border-radius:8px;padding:8px;margin:4px 0">🎯 Dense(8) → Softmax</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="glass-card">
            <h3 style="color:#e2e8f0;margin-top:0">📦 Dataset</h3>
            <p style="color:#94a3b8;line-height:1.7">
                Ảnh lá và cây lương thực thu thập từ
                <strong style="color:#e2e8f0">Kaggle</strong> và các nguồn mở,
                chia theo tỷ lệ <strong style="color:#34d399">70/15/15</strong>
                (Train / Validation / Test).
            </p>
        </div>
        """, unsafe_allow_html=True)


# ── Footer ─────────────────────────────────────────────────
st.markdown("""
<div class="app-footer">
    🌾 Crop Recognition AI · Built with Python · TensorFlow · Streamlit
</div>
""", unsafe_allow_html=True)
