"""
Proje 12: Büyük Ölçekli İş İlanları ve Beceri Analizi — Projeksiyon Odaklı Sunum Arayüzü
Çalıştırma: streamlit run app.py
"""
from __future__ import annotations

import html
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from src.config import ROLE_CATEGORIES_TR
from src.dashboard_helpers import load_all_artifacts, predict_live_job

st.set_page_config(
    page_title="Proje 12 | Büyük Ölçekli İş İlanları ve Beceri Analizi",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Projeksiyon için yüksek kontrastlı, yüksek doygunluklu 12 renkli palet
PALETTE = [
    "#1D4ED8",  # Koyu Kraliyet Mavisi
    "#EA580C",  # Canlı Turuncu
    "#059669",  # Zümrüt Yeşili
    "#DC2626",  # Parlak Kırmızı
    "#7C3AED",  # Canlı Mor
    "#0891B2",  # Turkuaz
    "#D97706",  # Kehribar
    "#BE185D",  # Koyu Pembe
    "#4338CA",  # Çivit Mavisi
    "#15803D",  # Orman Yeşili
    "#B45309",  # Koyu Bakır
    "#0F766E",  # Koyu Petrol Yeşili
]

st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-size: 18px !important;
        color: #0F172A;
    }
    [data-testid="stMainBlockContainer"], .main .block-container {
        max-width: 96% !important;
        width: 96% !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        padding-top: 2.2rem !important;
    }
    h1 {
        font-size: 2.35rem !important;
        font-weight: 800 !important;
        color: #0F172A !important;
        margin-bottom: 0.25rem !important;
    }
    h2, h3 {
        font-size: 1.75rem !important;
        font-weight: 800 !important;
        color: #0F172A !important;
    }
    h4 {
        font-size: 1.35rem !important;
        font-weight: 700 !important;
        color: #1E293B !important;
    }
    div.stButton > button {
        font-size: 1.02rem !important;
        font-weight: 700 !important;
        padding: 0.65rem 0.9rem !important;
        border-radius: 10px !important;
        line-height: 1.35 !important;
    }
    section[data-testid="stSidebar"] div.stButton > button {
        text-align: left !important;
        justify-content: flex-start !important;
    }
    section[data-testid="stSidebar"] div.stButton > button p,
    section[data-testid="stSidebar"] div.stButton > button div[data-testid="stMarkdownContainer"] {
        text-align: left !important;
        width: 100% !important;
    }
    .kpi-card {
        background: #F8FAFC;
        border: 2px solid #CBD5E1;
        border-top: 6px solid #1D4ED8;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 10px;
        min-height: 138px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .kpi-title {
        font-size: 1.02rem;
        font-weight: 700;
        color: #475569;
        margin-bottom: 4px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .kpi-value {
        font-size: clamp(1.55rem, 2.0vw, 2.15rem);
        font-weight: 800;
        color: #1D4ED8;
        line-height: 1.1;
        white-space: nowrap;
    }
    .kpi-sub {
        font-size: 0.95rem;
        font-weight: 600;
        color: #334155;
        margin-top: 6px;
    }
    .stat-pill {
        background: #F1F5F9;
        border-left: 6px solid #1D4ED8;
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 12px;
    }
    .stat-pill-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #475569;
    }
    .stat-pill-val {
        font-size: 1.45rem;
        font-weight: 800;
        color: #0F172A;
        margin-top: 2px;
    }
    .flow-wrap {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        margin: 12px 0 18px 0;
    }
    .flow-step {
        flex: 1 1 170px;
        background: #F8FAFC;
        border: 2px solid #CBD5E1;
        border-top: 6px solid #0891B2;
        border-radius: 12px;
        padding: 14px;
        text-align: center;
    }
    .flow-num {
        font-size: 1.15rem;
        font-weight: 800;
        color: #1D4ED8;
    }
    .flow-label {
        font-size: 1.12rem;
        font-weight: 800;
        color: #0F172A;
        margin: 4px 0;
    }
    .flow-sub {
        font-size: 0.92rem;
        font-weight: 600;
        color: #475569;
    }
    .skill-badge {
        display: inline-block;
        background: #DBEAFE;
        color: #1E3A8A;
        border: 2px solid #93C5FD;
        border-radius: 999px;
        padding: 6px 16px;
        margin: 4px 6px 4px 0;
        font-size: 1.08rem;
        font-weight: 800;
    }
    .rq-banner {
        background: #EFF6FF;
        border: 2px solid #93C5FD;
        border-left: 8px solid #1D4ED8;
        border-radius: 10px;
        padding: 12px 18px;
        font-size: 1.15rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 14px;
    }
    .concept-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
        gap: 14px;
        margin: 10px 0 18px 0;
    }
    .concept-card {
        background: #F8FAFC;
        border: 2px solid #CBD5E1;
        border-left: 6px solid #0891B2;
        border-radius: 10px;
        padding: 14px 16px;
    }
    .concept-term {
        font-size: 1.08rem;
        font-weight: 800;
        color: #1D4ED8;
        margin-bottom: 4px;
    }
    .concept-desc {
        font-size: 1.02rem;
        font-weight: 600;
        color: #0F172A;
        line-height: 1.4;
    }
    .why-banner {
        background: #FFFBEB;
        border: 2px solid #FCD34D;
        border-left: 8px solid #D97706;
        border-radius: 10px;
        padding: 14px 18px;
        font-size: 1.06rem;
        font-weight: 600;
        color: #0F172A;
        margin: 6px 0 22px 0;
        line-height: 1.45;
    }
    .slide-footer {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-top: 3px solid #1D4ED8;
        border-radius: 8px;
        padding: 10px 16px;
        margin-top: 14px;
        font-size: 0.96rem;
        font-weight: 700;
        color: #0F172A;
    }
    .slide-footer-right {
        color: #334155;
        font-weight: 600;
    }
    iframe[height="0"] {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    .section-intro {
        background: #F1F5F9;
        border: 1.5px solid #CBD5E1;
        border-left: 6px solid #1D4ED8;
        border-radius: 10px;
        padding: 14px 20px;
        margin: 8px 0 24px 0;
        font-size: 1.05rem;
        font-weight: 600;
        color: #1E293B;
        line-height: 1.5;
    }
    .block-header {
        margin: 34px 0 14px 0;
        padding-top: 20px;
        border-top: 2px solid #E2E8F0;
    }
    .block-header.first-block {
        margin: 12px 0 14px 0;
        padding-top: 0;
        border-top: none;
    }
    .block-badge {
        display: inline-block;
        background: #1D4ED8;
        color: #FFFFFF;
        font-size: 0.88rem;
        font-weight: 800;
        padding: 3px 12px;
        border-radius: 999px;
        margin-right: 10px;
        vertical-align: middle;
    }
    .block-title {
        font-size: 1.30rem;
        font-weight: 800;
        color: #0F172A;
        vertical-align: middle;
    }
    .block-desc {
        font-size: 1.00rem;
        font-weight: 500;
        color: #475569;
        margin-top: 6px;
        line-height: 1.48;
    }
    .row-caption {
        font-size: 0.92rem;
        font-weight: 800;
        color: #475569;
        letter-spacing: 0.3px;
        margin: 16px 0 8px 0;
    }
    .insight-box {
        background: #FFFBEB;
        border: 2px solid #FCD34D;
        border-left: 7px solid #D97706;
        border-radius: 10px;
        padding: 13px 18px;
        margin: 8px 0 20px 0;
        font-size: 1.03rem;
        font-weight: 600;
        color: #0F172A;
        line-height: 1.5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SECTIONS = [
    {"id": 0, "short": "1️⃣ Veri & Mimari", "student": "233311006 · Mert Bönceoğlu"},
    {"id": 1, "short": "2️⃣ NLP & Beceriler", "student": "233311026 · Serdar Özen"},
    {"id": 2, "short": "3️⃣ Zaman & Sektör", "student": "233311032 · Taha Kazım Gölbaşı"},
    {"id": 3, "short": "4️⃣ MLlib & Demo", "student": "223311127 · Ele Hashash"},
    {"id": 4, "short": "5️⃣ Performans Deneyleri", "student": "233311103 · Mulham Zrık"},
]

SECTORS_TR = {
    "AI & Data Platforms": "Yapay Zeka & Veri Platformları",
    "Cloud & Enterprise SaaS": "Bulut & Kurumsal Yazılım (SaaS)",
    "Cybersecurity & Defense Tech": "Siber Güvenlik & Savunma",
    "E-Commerce & Consumer Tech": "E-Ticaret & Tüketici Teknolojisi",
    "FinTech & Banking": "FinTech & Bankacılık",
    "Hardware, Telecom & IoT": "Donanım, Telekom & IoT",
    "HealthTech & BioInformatics": "Sağlık Teknolojileri & Biyoenformatik",
    "IT Consulting & Digital Services": "BT Danışmanlığı & Dijital Hizmetler",
}

SKILL_CATEGORIES_TR = {
    "BI & Veri Görselleştirme": "İş Zekası (BI) & Veri Görselleştirme",
    "Web & Backend Framework": "Web & Backend Çatıları",
}

CLUSTER_SHORT_TR = {
    0: "K1: Web, Mobil & Full-Stack",
    1: "K2: Yapay Zeka, LLM & ML",
    2: "K3: Büyük Veri & Spark Platformları",
    3: "K4: Kurumsal Bulut & Backend",
    4: "K5: Konteyner, DevOps & Altyapı",
    5: "K6: İş Zekası (BI) & Veri Ambarı",
}

CLUSTER_FULL_TR = {
    0: "Küme 1: Web, Mobil & Full-Stack",
    1: "Küme 2: Yapay Zeka, LLM & Makine Öğrenmesi",
    2: "Küme 3: Büyük Veri & Spark Platformları",
    3: "Küme 4: Kurumsal Bulut & Backend Sistemleri",
    4: "Küme 5: Konteyner, DevOps & Bulut Altyapısı",
    5: "Küme 6: İş Zekası (BI) & Veri Ambarı",
}


def fmt_int(val: float | int) -> str:
    return f"{int(round(val)):,}".replace(",", ".")

FORMAT_LABELS_TR = {
    "CSV": "CSV",
    "Parquet (Snappy)": "Parquet (Snappy)",
    "Parquet (Year-Partitioned)": "Parquet (Yıl Bölümlü)",
}

JOIN_LABELS_TR = {
    "BroadcastHashJoin": "BroadcastHashJoin (Kopyalamalı)",
    "SortMergeJoin (Shuffle)": "SortMergeJoin (Karıştırmalı / Shuffle)",
}


@st.cache_data(show_spinner=False)
def get_data() -> dict:
    return load_all_artifacts()


def kpi_html(title: str, value: str, sub: str = "", border_color: str = "#1D4ED8") -> str:
    return (
        f'<div class="kpi-card" style="border-top-color:{border_color};">'
        f'<div class="kpi-title">{title}</div>'
        f'<div class="kpi-value" style="color:{border_color};">{value}</div>'
        f'<div class="kpi-sub">{sub}</div>'
        f"</div>"
    )


def stat_pill_html(title: str, value: str, border_color: str = "#1D4ED8") -> str:
    return (
        f'<div class="stat-pill" style="border-left-color:{border_color};">'
        f'<div class="stat-pill-title">{title}</div>'
        f'<div class="stat-pill-val">{value}</div>'
        f"</div>"
    )


def render_concepts(items: list[tuple[str, str, str]]) -> None:
    cards = "".join(
        f'<div class="concept-card" style="border-left-color:{col};">'
        f'<div class="concept-term" style="color:{col};">{term}</div>'
        f'<div class="concept-desc">{desc}</div>'
        f"</div>"
        for term, desc, col in items
    )
    st.markdown(f'<div class="concept-grid">{cards}</div>', unsafe_allow_html=True)


def render_why_banner(title: str, body: str) -> None:
    st.markdown(
        f'<div class="why-banner"><strong>💡 {title}:</strong> {body}</div>',
        unsafe_allow_html=True,
    )


def render_section_intro(text: str, accent: str = "#1D4ED8") -> None:
    st.markdown(
        f'<div class="section-intro" style="border-left-color:{accent};">{text}</div>',
        unsafe_allow_html=True,
    )


def render_block_header(
    badge: str,
    title: str,
    desc: str = "",
    accent: str = "#1D4ED8",
    first: bool = False,
) -> None:
    cls = "block-header first-block" if first else "block-header"
    desc_html = f'<div class="block-desc">{desc}</div>' if desc else ""
    st.markdown(
        f'<div class="{cls}">'
        f'<span class="block-badge" style="background:{accent};">{html.escape(badge)}</span>'
        f'<span class="block-title">{html.escape(title)}</span>'
        f'{desc_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_row_caption(text: str) -> None:
    st.markdown(f'<div class="row-caption">{html.escape(text)}</div>', unsafe_allow_html=True)


def render_insight_box(title: str, body: str) -> None:
    st.markdown(
        f'<div class="insight-box"><strong>💡 {html.escape(title)}:</strong> {body}</div>',
        unsafe_allow_html=True,
    )


def render_section_footer(sec_idx: int) -> None:
    sec = SECTIONS[sec_idx]
    st.markdown(
        f'<div class="slide-footer">'
        f'<span>👤 Sunumu Hazırlayan &amp; Anlatan: {html.escape(sec["student"])}</span>'
        f'<span class="slide-footer-right">Proje 12 · Büyük Ölçekli İş İlanları ve Beceri Analizi · {html.escape(sec["short"])}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


def style_fig(fig: go.Figure, height: int = 560, show_legend: bool = True, bottom_margin: int | None = None) -> go.Figure:
    has_x_title = bool(getattr(fig.layout.xaxis.title, "text", None))
    raw_title = getattr(fig.layout.title, "text", None)
    title_text = raw_title if (not raw_title or str(raw_title).startswith("<b>")) else f"<b>{raw_title}</b>"

    legend_y = -0.23 if has_x_title else -0.16
    b_margin = bottom_margin if bottom_margin is not None else (120 if (show_legend and has_x_title) else (105 if show_legend else 55))

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        height=height,
        showlegend=show_legend,
        title_text=title_text,
        title_font=dict(size=21, color="#0F172A", family="Segoe UI, Inter, Arial, sans-serif"),
        font=dict(size=16.5, color="#0F172A", family="Segoe UI, Inter, Arial, sans-serif"),
        xaxis=dict(
            title_font=dict(size=17.5, color="#0F172A"),
            title_standoff=10,
            tickfont=dict(size=15, color="#0F172A"),
            gridcolor="#CBD5E1",
            linecolor="#94A3B8",
            automargin=True,
        ),
        yaxis=dict(
            title_font=dict(size=17.5, color="#0F172A"),
            title_standoff=10,
            tickfont=dict(size=15.5, color="#0F172A"),
            gridcolor="#CBD5E1",
            linecolor="#94A3B8",
            automargin=True,
        ),
        legend=dict(
            font=dict(size=15.5, color="#0F172A"),
            orientation="h",
            yanchor="top",
            y=legend_y,
            xanchor="left",
            x=0,
        ),
        margin=dict(l=24, r=56, t=78, b=b_margin),
    )
    return fig


def set_section(sec_id: int | str) -> None:
    st.session_state["active_section"] = sec_id
    st.session_state["nav_seq"] = st.session_state.get("nav_seq", 0) + 1
    st.session_state["do_scroll_top"] = True


def scroll_page_to_top(seq: int) -> None:
    """Bölüm değiştiğinde tüm Streamlit kaydırma kapsayıcılarını sayfanın en başına alır."""
    components.html(
        f"""
        <!-- scroll_seq_{seq} -->
        <script>
        (function() {{
            function resetScroll() {{
                try {{
                    var doc = window.parent.document;
                    window.parent.scrollTo({{ top: 0, left: 0, behavior: "instant" }});
                    doc.documentElement.scrollTop = 0;
                    doc.body.scrollTop = 0;
                    var selectors = [
                        '[data-testid="stMain"]',
                        '[data-testid="stAppViewContainer"]',
                        '[data-testid="stVerticalBlockBorderWrapper"]',
                        'section.main',
                        '.main'
                    ];
                    selectors.forEach(function(sel) {{
                        doc.querySelectorAll(sel).forEach(function(el) {{
                            el.scrollTop = 0;
                        }});
                    }});
                }} catch (e) {{}}
            }}
            resetScroll();
            setTimeout(resetScroll, 40);
            setTimeout(resetScroll, 120);
        }})();
        </script>
        """,
        height=0,
    )


def render_section_1(data: dict) -> None:
    s1 = data["stage1"]
    st.subheader("1️⃣ Veri Mühendisliği, Taksonomi ve Ölçekleme — Mert Bönceoğlu (233311006)")
    render_section_intro(
        "Bu bölümde 2023–2026 dönemine ait 3 açık kaynak iş ilanı veri setinin nasıl temizlendiği, "
        "6 standart meslek alanına ayrıldığı ve PySpark ile 100K, 1M ve 5M ölçeklerine genişletildiği gösterilmektedir.",
        accent="#1D4ED8",
    )

    render_block_header(
        "1.1",
        "Sistem Mimarisi: 5 Aşamalı PySpark Boru Hattı",
        "Ekibimizin 5 modülü tek bir bütünleşik veri hattı üzerinde birbirini besler; Aşama 1 tüm sonraki analizlerin ham maddesini üretir.",
        accent="#1D4ED8",
        first=True,
    )
    st.markdown(
        """
        <div class="flow-wrap">
            <div class="flow-step" style="border-top-color:#1D4ED8;">
                <div class="flow-num">AŞAMA 1</div>
                <div class="flow-label">Veri &amp; Ölçekleme</div>
                <div class="flow-sub">100K · 1M · 5M CSV/Parquet</div>
            </div>
            <div class="flow-step" style="border-top-color:#059669;">
                <div class="flow-num">AŞAMA 2</div>
                <div class="flow-label">Dağıtık NLP</div>
                <div class="flow-sub">83 Teknik Beceri Çıkarımı</div>
            </div>
            <div class="flow-step" style="border-top-color:#EA580C;">
                <div class="flow-num">AŞAMA 3</div>
                <div class="flow-label">Spark SQL &amp; Window</div>
                <div class="flow-sub">Join · LAG · DENSE_RANK</div>
            </div>
            <div class="flow-step" style="border-top-color:#7C3AED;">
                <div class="flow-num">AŞAMA 4</div>
                <div class="flow-label">Spark MLlib</div>
                <div class="flow-sub">TF-IDF · LR · K-Means</div>
            </div>
            <div class="flow-step" style="border-top-color:#DC2626;">
                <div class="flow-num">AŞAMA 5</div>
                <div class="flow-label">Performans Deneyleri</div>
                <div class="flow-sub">Hız · Disk · Paralellik</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_block_header(
        "1.2",
        "Açık Kaynak Veri Havuzu, Ölçekleme ve Temel Kavramlar",
        "Toplam 169.429 ham ilan teknik olmayan kayıtlar elenerek 34.588 çekirdek teknik ilana indirildi ve 3 farklı büyük veri ölçeğinde CSV + Parquet olarak kaydedildi.",
        accent="#1D4ED8",
    )

    src_stats = s1.get("source_stats", {})
    l23 = src_stats.get("linkedin_2023", {})
    l24 = src_stats.get("linkedin_2024", {})
    na25 = src_stats.get("na_tech_2025_2026", {})

    render_row_caption("📂 Kaynak Veri Setleri (Ham İlan → Teknik Filtre Sonrası)")
    d1, d2, d3 = st.columns(3)
    with d1:
        st.markdown(stat_pill_html("LinkedIn (2023)", f"{fmt_int(l23.get('raw_rows', 0))} → {fmt_int(l23.get('tech_filtered_rows', 0))} Teknik İlan", "#1D4ED8"), unsafe_allow_html=True)
    with d2:
        st.markdown(stat_pill_html("LinkedIn (2024)", f"{fmt_int(l24.get('raw_rows', 0))} → {fmt_int(l24.get('tech_filtered_rows', 0))} Teknik İlan", "#059669"), unsafe_allow_html=True)
    with d3:
        st.markdown(stat_pill_html("NA Tech (2025–2026)", f"{fmt_int(na25.get('raw_rows', 0))} → {fmt_int(na25.get('tech_filtered_rows', 0))} Teknik İlan", "#EA580C"), unsafe_allow_html=True)

    sc = s1.get("scale_counts", {})
    render_row_caption("📏 PySpark ile Üretilen 3 Büyük Veri Deney Ölçeği")
    s_c1, s_c2, s_c3 = st.columns(3)
    with s_c1:
        st.markdown(stat_pill_html("Deney Ölçeği 1 (CSV & Parquet)", f"{fmt_int(sc.get('100k', 100000))} Kayıt", "#0891B2"), unsafe_allow_html=True)
    with s_c2:
        st.markdown(stat_pill_html("Deney Ölçeği 2 (CSV & Parquet)", f"{fmt_int(sc.get('1m', 1000000))} Kayıt", "#7C3AED"), unsafe_allow_html=True)
    with s_c3:
        st.markdown(stat_pill_html("Deney Ölçeği 3 (+ Yıl Bölümlü)", f"{fmt_int(sc.get('5m', 5000000))} Kayıt", "#DC2626"), unsafe_allow_html=True)

    render_row_caption("🔑 Aşama 1 Temel Kavramları")
    render_concepts([
        ("Taksonomi Sınıflandırması", "Ham ilanlar unvan ve içeriklerine göre 6 standart bilişim meslek grubuna ayrıldı.", "#1D4ED8"),
        ("Sentetik Ölçekleme (34.6K → 5M)", "Gerçek ilanların zaman ve beceri dengesi korunarak 100K, 1M ve 5M ölçekleri üretildi.", "#059669"),
        ("Parquet & Yıl Bölümleme", "Veri hem satır bazlı CSV hem sütun bazlı Parquet ile yıla göre klasörlenerek saklandı.", "#EA580C"),
    ])

    role_dist = pd.DataFrame(s1.get("role_distribution", []))
    if not role_dist.empty:
        render_block_header(
            "1.3",
            "5 Milyon İlanda Meslek Alanı Dağılımı ve Ortalama Maaş",
            "Her çubuk ilgili meslek alanındaki toplam ilan sayısını ve payını, sağındaki tutar ise ortalama yıllık maaşı (USD) gösterir.",
            accent="#1D4ED8",
        )
        total_r = max(float(role_dist["count"].sum()), 1.0)
        role_dist["Meslek Alanı"] = role_dist["role_category"].map(lambda x: ROLE_CATEGORIES_TR.get(x, x))
        role_dist["Etiket"] = role_dist.apply(
            lambda r: f"{r['count']/1e6:.2f}M İlan (%{r['count']/total_r*100:.1f})  |  Ort. ${fmt_int(r['avg_salary_usd'])}",
            axis=1,
        )
        fig_r = px.bar(
            role_dist,
            x="count",
            y="Meslek Alanı",
            orientation="h",
            color="Meslek Alanı",
            color_discrete_sequence=PALETTE,
            text="Etiket",
            title="5 Milyon İlanda Meslek Alanı Dağılımı ve Ortalama Maaş ($)",
            labels={"count": "İlan Sayısı", "Meslek Alanı": ""},
        )
        fig_r.update_traces(textposition="outside", textfont=dict(size=15.5, color="#0F172A"), cliponaxis=False)
        style_fig(fig_r, height=540, show_legend=False)
        fig_r.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_range=[0, role_dist["count"].max() * 2.32], margin=dict(r=64))
        st.plotly_chart(fig_r, width="stretch")
        render_insight_box(
            "Grafik Ne Anlatıyor?",
            "Backend &amp; Yazılım Mühendisliği %59.2 (2.96M) ile en yüksek ilan hacmine sahipken, en yüksek ortalama maaş <strong>Veri Bilimi, Yapay Zeka &amp; Analitik ($177.662)</strong> ve <strong>Bulut/DevOps ($161.482)</strong> alanlarında görülüyor.",
        )

    q_dist = pd.DataFrame(s1.get("quarter_distribution", []))
    if not q_dist.empty:
        render_block_header(
            "1.4",
            "14 Çeyrek (2023-Q1 – 2026-Q2) Zaman Sürekliliği Dağılımı",
            "Zaman içindeki beceri trendlerini kesintisiz ölçebilmek için 5 milyon ilan 2023-Q1'den 2026-Q2'ye kadar 14 çeyreğe dağıtıldı.",
            accent="#1D4ED8",
        )
        q_dist["Etiket"] = q_dist["count"].apply(lambda c: f"{c/1e3:.0f}K")
        fig_q = px.bar(
            q_dist,
            x="year_quarter",
            y="count",
            text="Etiket",
            title="14 Çeyrek (2023-Q1 – 2026-Q2) Zaman Sürekliliği Dağılımı",
            labels={"year_quarter": "Çeyrek Dönem", "count": "İlan Sayısı"},
            color_discrete_sequence=["#1D4ED8"],
        )
        fig_q.update_traces(textposition="outside", textfont=dict(size=15, color="#0F172A"), cliponaxis=False)
        style_fig(fig_q, height=510, show_legend=False)
        fig_q.update_xaxes(tickangle=-30)
        fig_q.update_layout(yaxis_range=[0, q_dist["count"].max() * 1.20])
        st.plotly_chart(fig_q, width="stretch")
        render_insight_box(
            "Grafik Ne Anlatıyor?",
            "2024 LinkedIn havuzu çekirdeğin en büyük parçasını oluşturduğu için 2024-Q3 (586K) zirve yapıyor; 2026-Q2 (513K) artışı ise güncel AI/Bulut ilanlarının son çeyrekte toplanmasından kaynaklanıyor. Bölüm 3'te bu hacim farkını dengelemek için ham adet yerine <strong>çeyrek içi yüzde pay (%)</strong> kullanıyoruz.",
        )

    sample_jobs = data.get("sample_jobs", pd.DataFrame())
    if not sample_jobs.empty:
        render_block_header(
            "1.5",
            "Standartlaştırılmış Veri Şeması ve Örnek Kayıtlar",
            "HTML ve yeni satır karakterlerinden arındırılmış, 14 standart sütunlu tek-satır 5M veri setinden ilk 10 örnek ilanı aşağıdan inceleyebilirsiniz.",
            accent="#1D4ED8",
        )
        with st.expander("📋 Standartlaştırılmış 5M Veri Şeması ve Örnek İlan Kayıtları (İlk 10 Satır)"):
            prev = sample_jobs.head(10).copy()
            prev["role_category"] = prev["role_category"].map(lambda x: ROLE_CATEGORIES_TR.get(x, x))
            prev["salary_usd"] = prev["salary_usd"].apply(lambda s: f"${fmt_int(s)}")
            prev = prev[[
                "job_id", "posted_date", "year_quarter", "title", "company_name",
                "city", "work_type", "experience_level", "role_category", "salary_usd",
            ]].rename(columns={
                "job_id": "İlan No",
                "posted_date": "Tarih",
                "year_quarter": "Çeyrek",
                "title": "İlan Başlığı",
                "company_name": "Şirket",
                "city": "Şehir",
                "work_type": "Çalışma Modeli",
                "experience_level": "Deneyim",
                "role_category": "Meslek Alanı",
                "salary_usd": "Maaş ($)",
            })
            st.dataframe(prev, width="stretch", hide_index=True)


def render_section_2(data: dict) -> None:
    st.subheader("2️⃣ Dağıtık NLP Metin Temizleme ve Beceri Çıkarımı — Serdar Özen (233311026)")
    render_section_intro(
        "Bu bölümde Bölüm 1'de hazırlanan 5 milyon iş ilanının başlık ve açıklamaları Python UDF kullanılmadan "
        "doğrudan Spark JVM içinde temizlendi ve 83 teknik beceri çıkarıldı.",
        accent="#059669",
    )

    render_block_header(
        "2.1",
        "Dağıtık NLP Motoru ve Temel İlkeler",
        "5 milyon ilanda metin temizleme, sembol koruması (C++, C#, .NET) ve bağlam kontrollü beceri eşleştirme (Go, R) adımlarının özeti.",
        accent="#059669",
        first=True,
    )

    h1, h2, h3 = st.columns(3)
    with h1:
        st.markdown(stat_pill_html("Dağıtık Motor", "Spark JVM (UDF Yok)", "#1D4ED8"), unsafe_allow_html=True)
    with h2:
        st.markdown(stat_pill_html("Beceri Sözlüğü", "83 Teknik Yetkinlik", "#059669"), unsafe_allow_html=True)
    with h3:
        st.markdown(stat_pill_html("Özel Kurallar", "C++ · C# · .NET · Go/R", "#EA580C"), unsafe_allow_html=True)

    render_row_caption("🔑 NLP Mühendisliği Yaklaşımı")
    render_concepts([
        ("Doğrudan Spark JVM (Python UDF Yok)", "Metinler JVM'den Python'a taşınmadan doğrudan Spark içinde işlenerek darboğaz önlendi.", "#1D4ED8"),
        ("Bağlam & Sembol Koruması", "C++/C#/.NET noktalama öncesi korundu; Go ve R yalnızca teknik bağlamda sayıldı.", "#059669"),
        ("Birlikte Görülme (Co-occurrence)", "Aynı iş ilanında sıkça birlikte talep edilen teknoloji ikilileri hesaplandı.", "#EA580C"),
    ])

    top_sk = data["top_skills"].copy()
    if not top_sk.empty:
        top_sk["skill_category"] = top_sk["skill_category"].map(lambda c: SKILL_CATEGORIES_TR.get(c, c))
        cats = ["Tümü"] + sorted(top_sk["skill_category"].unique().tolist())

        render_block_header(
            "2.2",
            "En Çok Talep Edilen İlk 15 Teknik Beceri",
            "5 milyon iş ilanının yüzde kaçında ilgili teknik becerinin geçtiğini gösterir. Aşağıdaki menüden belirli bir teknoloji kategorisine odaklanabilirsiniz.",
            accent="#059669",
        )
        sel_cat = st.selectbox("Kategori Filtresi:", cats, key="sec2_cat")
        filt_sk = top_sk if sel_cat == "Tümü" else top_sk[top_sk["skill_category"] == sel_cat]
        top15 = filt_sk.head(15).copy()
        top15["Etiket"] = top15.apply(lambda r: f"%{r['penetration_pct']:.1f}  ({fmt_int(r['postings_count'])})", axis=1)

        fig_top = px.bar(
            top15,
            x="penetration_pct",
            y="display_name",
            orientation="h",
            color="skill_category",
            color_discrete_sequence=PALETTE,
            text="Etiket",
            title="En Çok Talep Edilen İlk 15 Teknik Beceri (5 Milyon İlan)",
            labels={"penetration_pct": "İlanlarda Geçme Oranı (%)", "display_name": "", "skill_category": "Kategori"},
        )
        fig_top.update_traces(textposition="outside", textfont=dict(size=15.5, color="#0F172A"), cliponaxis=False)
        style_fig(fig_top, height=660, show_legend=True)
        fig_top.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_range=[0, top15["penetration_pct"].max() * 1.38])
        st.plotly_chart(fig_top, width="stretch")
        render_insight_box(
            "Grafik Ne Anlatıyor?",
            "5 milyon ilanın genelinde en çok aranan yetkinlikler <strong>Python (%13.2)</strong> ve <strong>SQL (%10.1)</strong>; onları üç büyük bulut platformu <strong>AWS (%8.5)</strong>, <strong>Microsoft Azure (%6.6)</strong> ve <strong>Google Cloud (%4.4)</strong> izliyor.",
        )

        render_block_header(
            "2.3",
            "Teknoloji Kategorileri ve Kategori İçi Beceri Payları",
            "Her büyük renkli blok bir teknoloji kategorisini, içindeki kutular ise o becerinin kendi kategorisi içindeki payını (%) gösterir. 'Tümü' görünümünde okunabilirlik için her kategorinin önde gelen 4 becerisi gösterilir; bir kutuya tıklayıp yakınlaştırabilirsiniz.",
            accent="#059669",
        )
        treemap_cat_short = {
            "İş Zekası (BI) & Veri Görselleştirme": "İş Zekası (BI)",
            "Siber Güvenlik & Pratikler": "Siber Güvenlik",
            "Web & Backend Çatıları": "Web & Backend",
            "Büyük Veri & Veri Mühendisliği": "Büyük Veri",
            "Veritabanları & Depolama": "Veritabanları",
            "Yapay Zeka, ML & LLM": "Yapay Zeka & LLM",
            "Programlama Dilleri": "Programlama",
        }
        tree_df = filt_sk.sort_values("postings_count", ascending=False).copy()
        if sel_cat == "Tümü":
            tree_df = tree_df.groupby("skill_category", as_index=False).head(4)
        tree_df["treemap_cat"] = tree_df["skill_category"].map(lambda c: treemap_cat_short.get(c, c))

        fig_tree = px.treemap(
            tree_df,
            path=["treemap_cat", "display_name"],
            values="postings_count",
            color="treemap_cat",
            color_discrete_sequence=PALETTE,
            title=f"Teknoloji Kategorileri ve Beceri Dağılımı ({sel_cat})",
        )
        fig_tree.update_traces(
            textfont=dict(size=14),
            textinfo="label+percent parent",
            tiling=dict(pad=5),
            hovertemplate="<b>%{label}</b><br>Kategori: %{parent}<br>İlan Sayısı: %{value:,}<br>Kategori İçi Pay: %{percentParent:.1%}<extra></extra>",
        )
        style_fig(fig_tree, height=660, show_legend=False)
        fig_tree.update_layout(margin=dict(l=10, r=10, t=64, b=16))
        st.plotly_chart(fig_tree, width="stretch")
        render_insight_box(
            "Grafik Ne Anlatıyor?",
            "Toplam beceri talebinin en büyük dilimini <strong>Programlama Dilleri (Python, SQL)</strong> ve <strong>Bulut &amp; DevOps (AWS, Azure, GCP)</strong> oluştururken, onları <strong>Yapay Zeka/LLM</strong> ve <strong>Büyük Veri (Apache Spark, Databricks)</strong> izliyor.",
        )

    coocc = data["cooccurrence"]
    if not coocc.empty:
        render_block_header(
            "2.4",
            "Birlikte En Sık Aranan İlk 15 Teknoloji Çifti",
            "Aynı iş ilanında yan yana en sık talep edilen teknoloji ikilileri, ağır self-join yerine Spark <code>LATERAL VIEW posexplode</code> ile hesaplandı.",
            accent="#059669",
        )
        coocc_top = coocc.head(15).copy()
        coocc_top["pair_label"] = coocc_top["display_a"] + "  +  " + coocc_top["display_b"]
        coocc_top["Etiket"] = coocc_top["pair_count"].apply(fmt_int)
        fig_co = px.bar(
            coocc_top,
            x="pair_count",
            y="pair_label",
            orientation="h",
            text="Etiket",
            color_discrete_sequence=["#059669"],
            title="Birlikte En Sık Aranan İlk 15 Teknoloji Çifti",
            labels={"pair_count": "Birlikte Geçme Sayısı", "pair_label": ""},
        )
        fig_co.update_traces(textposition="outside", textfont=dict(size=15.5, color="#0F172A"), cliponaxis=False)
        style_fig(fig_co, height=600, show_legend=False)
        fig_co.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_range=[0, coocc_top["pair_count"].max() * 1.26])
        st.plotly_chart(fig_co, width="stretch")
        render_insight_box(
            "Grafik Ne Anlatıyor?",
            "İşverenler tek bir araç yerine birlikte çalışan ekosistemler arıyor: en güçlü ikili <strong>Python + SQL (215.946 ilan)</strong>, ardından çoklu-bulut (multi-cloud) talebini gösteren <strong>AWS + Azure (197.468)</strong>, <strong>AWS + GCP (180.126)</strong> ve <strong>AWS + Python (161.770)</strong> geliyor.",
        )

    examples = data["cleaning_examples"] or []
    if examples:
        render_block_header(
            "2.5",
            "🔍 Gerçek İlan Üzerinde Metin Temizleme ve Beceri Çıkarımı",
            "Bir ham iş ilanının Spark JVM temizliğinden geçerek nasıl normalize metne ve mavi beceri rozetlerine dönüştüğünü canlı inceleyin.",
            accent="#059669",
        )
        ex_labels = [
            f"{i + 1}. {ex.get('focus_label', 'Örnek İlan')} — {ex['title']}"
            for i, ex in enumerate(examples)
        ]
        sel_ex = st.selectbox("İncelemek İstediğiniz Örnek İlanı Seçin:", ex_labels, key="sec2_ex_select")
        ex = examples[ex_labels.index(sel_ex)]
        role_tr = ex.get("role_category_tr") or ROLE_CATEGORIES_TR.get(ex.get("role_category", ""), ex.get("role_category", ""))
        st.markdown(f"**İlan Başlığı:** `{ex['title']}` &nbsp;|&nbsp; **Meslek Alanı:** `{role_tr}`")
        if ex.get("highlight_note"):
            st.info(f"🎯 **Örnek Odağı:** {ex['highlight_note']}")
        raw_safe = html.escape(ex["raw_description"])
        clean_safe = html.escape(ex.get("clean_text_preview", ""))
        st.markdown(
            f'<div style="background:#F8FAFC;border:2px solid #CBD5E1;border-radius:10px;padding:14px 18px;font-size:1.02rem;color:#0F172A;margin-bottom:10px;line-height:1.45;">'
            f'<strong>1. Ham İlan Metni:</strong><br>{raw_safe}</div>',
            unsafe_allow_html=True,
        )
        if clean_safe:
            st.markdown(
                f'<div style="background:#EFF6FF;border:2px solid #BFDBFE;border-radius:10px;padding:12px 18px;font-size:0.96rem;color:#1E3A8A;margin-bottom:12px;font-family:Consolas,monospace;line-height:1.45;">'
                f'<strong>2. Spark JVM Temizlenmiş &amp; Normalize Metin (clean_text):</strong><br>{clean_safe}</div>',
                unsafe_allow_html=True,
            )
        badges = "".join(f'<span class="skill-badge">{s}</span>' for s in ex["extracted_skills"])
        st.markdown(f"**3. Çıkarılan Beceriler ({ex['skill_count']} adet):**<br>{badges}", unsafe_allow_html=True)


def render_section_3(data: dict) -> None:
    st.subheader("3️⃣ Spark SQL, Broadcast Join & Window Trend Analitiği — Taha Kazım Gölbaşı (233311032)")
    render_section_intro(
        "Bu bölümde çıkarılan beceriler şirket-sektör tablosuyla (Broadcast Join) birleştirilip Spark Window fonksiyonlarıyla "
        "2023–2026 zaman trendleri, sektör yoğunluğu, şehir ve maaş kırılımları hesaplandı — araştırma sorumuzun yanıtı buradadır.",
        accent="#EA580C",
    )

    render_block_header(
        "3.1",
        "Kullanılan Spark SQL & Window Yöntemleri",
        "Çeyrek hacim farklarını dengelemek için dönem içi oran (%), zaman kıyasları için Window fonksiyonları ve sektör birleştirmesi için Broadcast Join kullanıldı.",
        accent="#EA580C",
        first=True,
    )
    render_concepts([
        ("Talep Payı Normalizasyonu", "Çeyrekler arası ilan hacmi değiştiği için mutlak sayı yerine dönem içi oran (%) kullanıldı.", "#1D4ED8"),
        ("Spark Window (LAG & DENSE_RANK)", "Satırları ezmeden önceki çeyrekle büyüme oranı ve yıllık sıralama değişimi hesaplandı.", "#059669"),
        ("Broadcast Join", "Küçük şirket-sektör tablosu tüm işçilere kopyalanarak 5M satırda Shuffle maliyetinden kaçınıldı.", "#EA580C"),
    ])
    trends = data["trends_quarterly"]
    growth = data["growth_ranking"]

    if not trends.empty:
        render_block_header(
            "3.2",
            "Çeyreklik Teknoloji Talep Trendi (2023-Q1 – 2026-Q2)",
            "Seçilen teknolojilerin her çeyrekteki ilan payının (%) zaman içindeki seyrini gösterir. Ani dalgalanmaları yumuşatmak için '3-Çeyrek Hareketli Ortalama' seçeneğini kullanabilirsiniz.",
            accent="#EA580C",
        )
        default_skills = [s for s in ["LLM", "Generative AI", "PyTorch", "Kubernetes", "Databricks", "Snowflake"] if s in trends["display_name"].unique()]
        all_disp = sorted(trends["display_name"].unique().tolist())
        selected_skills = st.multiselect("Trendini Göster:", all_disp, default=default_skills[:5], key="sec3_skills")
        metric_mode = st.radio("Metrik:", ["Çeyreklik Talep Payı (%)", "3-Çeyrek Hareketli Ortalama"], horizontal=True, key="sec3_metric")
        y_col = "demand_share_pct" if metric_mode.startswith("Çeyrek") else "moving_avg_3q"

        if selected_skills:
            sub_t = trends[trends["display_name"].isin(selected_skills)].sort_values(["year", "quarter"])
            fig_tr = px.line(
                sub_t,
                x="year_quarter",
                y=y_col,
                color="display_name",
                color_discrete_sequence=PALETTE,
                markers=True,
                title=f"2023-Q1 – 2026-Q2 Teknoloji Talep Trendi ({metric_mode})",
                labels={"year_quarter": "Çeyrek", y_col: "Talep Payı (%)", "display_name": "Teknoloji"},
            )
            fig_tr.update_traces(line=dict(width=4.0), marker=dict(size=10))
            style_fig(fig_tr, height=580, show_legend=True)
            fig_tr.update_xaxes(tickangle=-30)
            st.plotly_chart(fig_tr, width="stretch")
            render_insight_box(
                "Grafik Ne Anlatıyor?",
                "2024 sonundan 2026'ya doğru özellikle <strong>LLM, Databricks, Kubernetes ve PyTorch</strong> teknolojilerinin çeyreklik talep paylarında belirgin bir ivmelenme görülüyor.",
            )

    if not growth.empty:
        render_block_header(
            "3.3",
            "Araştırma Sorusu Yanıtı: Talebi En Hızlı Artan İlk 12 Teknoloji",
            "2023 yılı ortalaması ile 2025-Q3 – 2026-Q2 dönemi kıyaslandığında çeyreklik talep payını oransal olarak en fazla artıran 12 beceri (sağda eski pay → yeni pay gösterilir).",
            accent="#EA580C",
        )
        top_rising = growth.head(12).copy()
        top_rising["skill_category"] = top_rising["skill_category"].map(lambda c: SKILL_CATEGORIES_TR.get(c, c))
        top_rising["Etiket"] = top_rising.apply(
            lambda r: f"+{fmt_int(r['overall_growth_pct'])}%   (%{r['early_2023_share_pct']:.2f} → %{r['recent_share_pct']:.2f})",
            axis=1,
        )
        fig_gr = px.bar(
            top_rising,
            x="overall_growth_pct",
            y="display_name",
            orientation="h",
            color="skill_category",
            color_discrete_sequence=PALETTE,
            text="Etiket",
            title="Araştırma Sorusu Yanıtı: Talebi En Hızlı Artan İlk 12 Teknoloji",
            labels={"overall_growth_pct": "Oransal Talep Artışı (%)", "display_name": "", "skill_category": "Kategori"},
        )
        fig_gr.update_traces(textposition="outside", textfont=dict(size=15, color="#0F172A"), cliponaxis=False)
        style_fig(fig_gr, height=620, show_legend=True)
        fig_gr.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_range=[0, top_rising["overall_growth_pct"].max() * 1.48])
        st.plotly_chart(fig_gr, width="stretch")
        render_insight_box(
            "Araştırma Sorumuzun Net Cevabı",
            "2023'ten 2025–2026'ya talep payını oransal olarak en hızlı artıran teknolojiler <strong>LLM (+%11.347)</strong>, <strong>Computer Vision (+%4.973)</strong>, <strong>Databricks (+%3.952)</strong>, <strong>Terraform (+%2.912)</strong> ve <strong>Kubernetes (+%2.772)</strong> oldu. Buna karşılık <strong>Oracle DB (-%91.2)</strong>, <strong>Excel (-%94.4)</strong> ve <strong>Angular (-%97.9)</strong> pay kaybetti.",
        )

    ranks = data["yearly_ranks"]
    if not ranks.empty:
        render_block_header(
            "3.4",
            "Yıllık Popülerlik Sıralaması Yükselişi (DENSE_RANK)",
            "Y ekseninde yukarı çıkıldıkça sıralama iyileşir (#1 = en çok aranan beceri). 2026'nın ilk 10 teknolojisinin 2023'ten bu yana kaç sıra tırmandığını gösterir.",
            accent="#EA580C",
        )
        top10_names = ranks[ranks["year"] == 2026].sort_values("yearly_rank").head(10)["display_name"].tolist()
        sub_r = ranks[ranks["display_name"].isin(top10_names)].sort_values(["display_name", "year"])
        fig_rk = px.line(
            sub_r,
            x="year",
            y="yearly_rank",
            color="display_name",
            color_discrete_sequence=PALETTE,
            markers=True,
            custom_data=["demand_share_pct"],
            title="2026 İlk 10 Teknolojisinin Yıllık Sıralama Yükselişi (2023 – 2026)",
            labels={"year": "Yıl", "yearly_rank": "Yıllık Sıra (1 = Zirve)", "display_name": "Teknoloji"},
        )
        fig_rk.update_traces(
            line=dict(width=4.0),
            marker=dict(size=11),
            hovertemplate="<b>%{fullData.name}</b><br>Yıl: %{x}<br>Sıra: #%{y}<br>Talep Payı: %%{customdata[0]:.2f}<extra></extra>",
        )
        style_fig(fig_rk, height=620, show_legend=True, bottom_margin=135)
        fig_rk.update_yaxes(
            autorange="reversed",
            tickmode="array",
            tickvals=[1, 5, 10, 15, 20, 30, 40, 50, 60],
        )
        fig_rk.update_xaxes(dtick=1)
        st.plotly_chart(fig_rk, width="stretch")
        render_insight_box(
            "Grafik Ne Anlatıyor?",
            "Spark Window <code>DENSE_RANK</code> analizi yapısal kaymayı netleştiriyor: 2023 → 2026 arasında <strong>LLM 59. sıradan 9.'luğa</strong>, <strong>Databricks 50'den 5.'liğe</strong>, <strong>Kubernetes 42'den 7.'liğe</strong> ve <strong>Apache Spark 25'ten 3.'lüğe</strong> yükseldi.",
        )

    sec_mat = data["sector_matrix"]
    if not sec_mat.empty:
        render_block_header(
            "3.5",
            "Sektör × İlk 10 Teknoloji Talep Yoğunluğu Isı Haritası",
            "Broadcast Join ile 8 sektöre ayrılan 5M ilanda her teknolojinin o sektör içindeki geçme yüzdesini (%) gösterir; koyu kırmızı hücreler daha yoğun talebi ifade eder.",
            accent="#EA580C",
        )
        sec_mat_tr = sec_mat.copy()
        sec_mat_tr["sector_tr"] = sec_mat_tr["sector"].map(lambda s: SECTORS_TR.get(s, s))
        top10_sk = sec_mat_tr.groupby("display_name")["postings_count"].sum().nlargest(10).index.tolist()
        piv = sec_mat_tr[sec_mat_tr["display_name"].isin(top10_sk)].pivot_table(
            index="sector_tr", columns="display_name", values="sector_share_pct", fill_value=0.0
        )
        piv = piv.rename(columns={"Microsoft Azure": "Azure", "Google Cloud (GCP)": "Google Cloud"})
        fig_hm = px.imshow(
            piv,
            text_auto=".1f",
            aspect="auto",
            color_continuous_scale="YlOrRd",
            title="Sektör × İlk 10 Teknoloji Talep Yoğunluğu (% Sektör İlan Payı)",
            labels={"x": "Teknoloji", "y": "Sektör", "color": "Pay (%)"},
        )
        fig_hm.update_traces(textfont=dict(size=14), xgap=2, ygap=2)
        style_fig(fig_hm, height=600, show_legend=False, bottom_margin=110)
        fig_hm.update_xaxes(tickangle=-38, automargin=True)
        fig_hm.update_yaxes(automargin=True)
        st.plotly_chart(fig_hm, width="stretch")
        render_insight_box(
            "Grafik Ne Anlatıyor?",
            "Python ve SQL tüm sektörlerde ortak temel oluştururken, <strong>Yapay Zeka &amp; Veri Platformları</strong>'nda LLM/Spark/Computer Vision, <strong>Bulut &amp; SaaS</strong> ve <strong>Siber Güvenlik</strong>'te AWS, Azure ve Kubernetes yoğunlaşıyor.",
        )

    cities = data["city_summary"]
    if not cities.empty:
        render_block_header(
            "3.6",
            "En Çok İlan Yayınlanan İlk 10 Şehir ve Ortalama Maaş",
            "Çubuk uzunluğu şehirdeki toplam ilan sayısını, çubuk rengi ve sağdaki tutar ise ortalama yıllık USD maaşı gösterir.",
            accent="#EA580C",
        )
        cities_clean = cities[
            ~cities["city"].isin(["United States", "Canada", "United Kingdom", "USA", "Anywhere", "Remote", "North America"])
        ].head(10).copy()
        cities_clean["Etiket"] = cities_clean.apply(
            lambda r: f"{fmt_int(r['total_jobs'])} İlan  |  Ort. ${fmt_int(r['avg_salary_usd'])}",
            axis=1,
        )
        fig_ct = px.bar(
            cities_clean,
            x="total_jobs",
            y="city",
            orientation="h",
            color="avg_salary_usd",
            color_continuous_scale="Turbo",
            text="Etiket",
            custom_data=["avg_salary_usd", "remote_pct", "top_3_skills"],
            title="En Çok İlan Yayınlanan İlk 10 Şehir ve Ortalama Maaş ($)",
            labels={"total_jobs": "İlan Sayısı", "city": "", "avg_salary_usd": "Ort. Maaş ($)"},
        )
        fig_ct.update_traces(
            textposition="outside",
            textfont=dict(size=15.5, color="#0F172A"),
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>İlan Sayısı: %{x:,}<br>Ort. Maaş: $%{customdata[0]:,.0f}<br>Uzaktan Oranı: %%{customdata[1]:.1f}<br>İlk 3 Beceri: %{customdata[2]}<extra></extra>",
        )
        style_fig(fig_ct, height=560, show_legend=False)
        fig_ct.update_layout(
            yaxis={"categoryorder": "total ascending"},
            xaxis_range=[0, cities_clean["total_jobs"].max() * 1.72],
            coloraxis_colorbar=dict(title="Maaş ($)", x=1.04, thickness=18),
        )
        st.plotly_chart(fig_ct, width="stretch")
        render_insight_box(
            "Grafik Ne Anlatıyor?",
            "İlan hacminde <strong>New York (178.354 ilan)</strong> ve <strong>San Francisco (175.935 ilan)</strong> başı çekerken, ortalama maaşta <strong>San Francisco ($199.696)</strong> açık ara lider; onu <strong>Costa Mesa ($181.964)</strong> ve <strong>New York ($160.944)</strong> izliyor.",
        )

    work_exp = data.get("work_exp", pd.DataFrame())
    if not work_exp.empty:
        render_block_header(
            "3.7",
            "Deneyim Seviyesi ve Çalışma Modeline Göre Ortalama Maaş",
            "Giriş (Entry) kademesinden Lider/Yönetici kademesine çıktıkça Ofiste, Uzaktan ve Hibrit çalışma modellerindeki maaş dağılımını karşılaştırır.",
            accent="#EA580C",
        )
        we = work_exp.copy()
        we["sal_sum"] = we["avg_salary_usd"] * we["job_count"]
        we_agg = (
            we.groupby(["experience_level", "work_type"], as_index=False)[["job_count", "sal_sum"]]
            .sum()
        )
        we_agg["avg_salary_usd"] = (we_agg["sal_sum"] / we_agg["job_count"]).round(0)
        exp_order = ["Entry", "Mid", "Senior", "Lead/Executive"]
        exp_tr = {
            "Entry": "Giriş (Entry)",
            "Mid": "Orta (Mid)",
            "Senior": "Kıdemli (Senior)",
            "Lead/Executive": "Lider / Yönetici",
        }
        wt_tr = {"On-site": "Ofiste (On-site)", "Remote": "Uzaktan (Remote)", "Hybrid": "Hibrit (Hybrid)"}
        we_agg["exp_tr"] = pd.Categorical(
            we_agg["experience_level"].map(lambda e: exp_tr.get(e, e)),
            categories=[exp_tr[k] for k in exp_order],
            ordered=True,
        )
        we_agg["wt_tr"] = we_agg["work_type"].map(lambda w: wt_tr.get(w, w))
        we_agg = we_agg.sort_values(["exp_tr", "wt_tr"])
        we_agg["Etiket"] = we_agg["avg_salary_usd"].apply(lambda s: f"${s/1000:.0f}K")
        fig_we = px.bar(
            we_agg,
            x="exp_tr",
            y="avg_salary_usd",
            color="wt_tr",
            barmode="group",
            color_discrete_sequence=["#1D4ED8", "#059669", "#EA580C"],
            text="Etiket",
            custom_data=["job_count", "avg_salary_usd"],
            title="Deneyim Seviyesi ve Çalışma Modeline Göre Ortalama Maaş ($)",
            labels={"exp_tr": "Deneyim Seviyesi", "avg_salary_usd": "Ortalama Maaş ($)", "wt_tr": "Çalışma Modeli"},
        )
        fig_we.update_traces(
            textposition="outside",
            textfont=dict(size=14.5, color="#0F172A"),
            cliponaxis=False,
            hovertemplate="<b>%{x} · %{fullData.name}</b><br>Ort. Maaş: $%{customdata[1]:,.0f}<br>İlan Sayısı: %{customdata[0]:,}<extra></extra>",
        )
        style_fig(fig_we, height=540, show_legend=True)
        fig_we.update_layout(
            bargap=0.24,
            bargroupgap=0.08,
            yaxis_range=[0, we_agg["avg_salary_usd"].max() * 1.24],
        )
        st.plotly_chart(fig_we, width="stretch")
        render_insight_box(
            "Grafik Ne Anlatıyor?",
            "Kıdem arttıkça ortalama maaşlar tüm çalışma modellerinde düzenli yükseliyor (Giriş'ten Lider/Yönetici kademesine ~%80+ artış); Uzaktan ve Hibrit teknoloji pozisyonları her seviyede rekabetçi maaş bandını koruyor.",
        )


def render_section_4(data: dict) -> None:
    ml = data["ml_metrics"]
    if not ml:
        st.warning("MLlib sonuçları henüz bulunamadı.")
        return

    models = ml.get("models_comparison", [])
    lr = models[0] if len(models) > 0 else {}
    nb = models[1] if len(models) > 1 else {}
    lr_macro_f1 = (
        f'<div>Macro F1: {lr["macro_f1"]:.4f}</div>'
        if lr.get("macro_f1") is not None
        else ""
    )
    nb_macro_f1 = (
        f'<div>Macro F1: {nb["macro_f1"]:.4f}</div>'
        if nb.get("macro_f1") is not None
        else ""
    )

    overview_html = (
        '<style>'
        '.stage4-overview {margin: 0 0 18px 0;}'
        '.stage4-overview-title {font-size: 1.08rem;font-weight: 800;color: #0F172A;'
        'margin: 2px 0 16px 0;padding-bottom: 10px;border-bottom: 2px solid #E2E8F0;}'
        '.stage4-overview-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));'
        'gap:14px;margin:0 0 14px 0;}'
        '.stage4-overview-card {background:#F8FAFC;border:2px solid #CBD5E1;border-radius:10px;'
        'padding:14px 16px;min-height:108px;}'
        '.stage4-overview-card.result {border-left:6px solid var(--stage4-color);}'
        '.stage4-overview-card.concept {border-left:6px solid var(--stage4-color);}'
        '.stage4-overview-card-title {font-size:0.98rem;font-weight:800;color:#475569;margin-bottom:5px;}'
        '.stage4-overview-card-value {font-size:1.18rem;font-weight:800;color:#0F172A;line-height:1.35;}'
        '.stage4-overview-card-term {font-size:1.08rem;font-weight:800;color:var(--stage4-color);margin-bottom:4px;}'
        '.stage4-overview-card-desc {font-size:1.02rem;font-weight:600;color:#0F172A;line-height:1.4;}'
        '@media (max-width: 900px) {.stage4-overview-grid{grid-template-columns:1fr;}}'
        '</style>'
        '<div class="stage4-overview">'
        '<div class="stage4-overview-title">4️⃣ Spark MLlib Sınıflandırma, K-Means Kümeleme &amp; Canlı Demo — Ele Hashash (223311127)</div>'
        '<div class="stage4-overview-grid">'
        f'<div class="stage4-overview-card result" style="--stage4-color:#1D4ED8;"><div class="stage4-overview-card-title">🏆 Logistic Regression (200K Test)</div><div class="stage4-overview-card-value">Accuracy: {(Decimal(str(lr.get("accuracy", 0))) * 100).normalize()}%<div>Weighted F1: {lr.get("f1", 0)}</div>{lr_macro_f1}</div></div>'
        f'<div class="stage4-overview-card result" style="--stage4-color:#EA580C;"><div class="stage4-overview-card-title">📊 Naive Bayes (200K Test)</div><div class="stage4-overview-card-value">Accuracy: {(Decimal(str(nb.get("accuracy", 0))) * 100).normalize()}%<div>Weighted F1: {nb.get("f1", 0)}</div>{nb_macro_f1}</div></div>'
        f'<div class="stage4-overview-card result" style="--stage4-color:#059669;"><div class="stage4-overview-card-title">⚡ 5M Dağıtık Çıkarım</div><div class="stage4-overview-card-value">{ml.get("batch_inference_5m_throughput", 0):,.0f} ilan/sn<div>{ml.get("batch_inference_5m_sec")} sn</div></div></div>'
        '</div>'
        '<div class="stage4-overview-grid">'
        '<div class="stage4-overview-card concept" style="--stage4-color:#1D4ED8;"><div class="stage4-overview-card-term">TF-IDF + L2 Normalizasyonu</div><div class="stage4-overview-card-desc">Ayırt edici teknik kelimelere yüksek ağırlık verir ve uzun/kısa ilanları aynı ölçeğe getirir.</div></div>'
        '<div class="stage4-overview-card concept" style="--stage4-color:#EA580C;"><div class="stage4-overview-card-term">Logistic Regression vs Naive Bayes</div><div class="stage4-overview-card-desc">Test kümesinde Logistic Regression, Naive Bayes\'e göre daha yüksek sınıflandırma performansı gösterdi. Bu fark Accuracy ve Weighted F1 sonuçlarında açıkça görülmektedir.</div></div>'
        '<div class="stage4-overview-card concept" style="--stage4-color:#7C3AED;"><div class="stage4-overview-card-term">K-Means Kümeleme &amp; PCA</div><div class="stage4-overview-card-desc">K-Means beceri vektörlerini etiketsiz kümeler; PCA izdüşümü keşif amaçlıdır, sınıflandırma başarısı değildir.</div></div>'
        '</div></div>'
    )
    st.markdown(overview_html, unsafe_allow_html=True)

    cm = np.array(ml.get("confusion_matrix", []))
    lbls_tr = ml.get("labels_tr", [])
    if cm.size > 0:
        fig_cm = px.imshow(
            cm,
            x=lbls_tr,
            y=lbls_tr,
            text_auto=",.0f",
            color_continuous_scale="Blues",
            zmin=int(cm.min()),
            zmax=int(cm.max()),
            title="Logistic Regression Hata Matrisi (200.000 Test İlanı)",
            labels={"x": "Tahmin Edilen Meslek", "y": "Gerçek Meslek", "color": "Adet"},
        )
        fig_cm.update_traces(textfont=dict(size=15), xgap=2, ygap=2)
        style_fig(fig_cm, height=760, show_legend=False)
        fig_cm.update_layout(
            width=1500,
            title=dict(x=0.5, xanchor="center"),
            margin=dict(l=270, r=90, t=115, b=205),
            coloraxis_colorbar=dict(title="Adet", tickformat=",d", len=0.85),
        )
        fig_cm.update_xaxes(tickangle=-35, automargin=True, tickfont=dict(size=14), title_standoff=20)
        fig_cm.update_yaxes(automargin=True, tickfont=dict(size=14), title_standoff=20)
        st.plotly_chart(fig_cm, width="stretch")

    per_cls = pd.DataFrame(ml.get("per_class_metrics", []))
    k_cmp = pd.DataFrame(ml.get("clustering_k_comparison", []))
    if not per_cls.empty or not k_cmp.empty:
        with st.expander("📐 Sınıf Bazlı F1 Metrikleri ve Küme Sayısı (k = 5, 6, 8 & Bisecting K-Means) Karşılaştırması"):
            if not per_cls.empty:
                st.markdown("**Sınıf Bazlı Sınıflandırma Performansı (Logistic Regression)**")
                pc_view = per_cls[["role_category_tr", "support", "precision", "recall", "f1"]].copy()
                pc_view["support"] = pc_view["support"].apply(fmt_int)
                pc_view.columns = ["Meslek Alanı", "Test Adedi", "Precision", "Recall", "F1 Skoru"]
                st.dataframe(pc_view, width="stretch", hide_index=True)
            if not k_cmp.empty:
                st.markdown("**Kümeleme Algoritması & k Seçimi (Cosine Silhouette)**")
                kc_view = k_cmp.copy()
                kc_view.columns = ["Algoritma", "Küme Sayısı (k)", "Silhouette Skoru"]
                st.dataframe(kc_view, width="stretch", hide_index=True)

    cp_df = pd.DataFrame(ml.get("cluster_profiles", []))
    if not cp_df.empty:
        cp_df["cluster_label"] = cp_df["cluster_id"].map(lambda i: CLUSTER_SHORT_TR.get(int(i), f"Küme {int(i)+1}"))
        cp_df["Etiket"] = cp_df.apply(
            lambda r: f"${r['avg_salary_usd']:,.0f}  |  {', '.join(r['top_skills'][:4])}",
            axis=1,
        )
        fig_cl = px.bar(
            cp_df,
            x="avg_salary_usd",
            y="cluster_label",
            orientation="h",
            color="cluster_label",
            color_discrete_sequence=PALETTE,
            text="Etiket",
            title="K-Means (k=6) Beceri Kümeleri ve Ortalama Maaş ($)",
            labels={"avg_salary_usd": "Ortalama Maaş ($)", "cluster_label": ""},
        )
        fig_cl.update_traces(textposition="outside", textfont=dict(size=15, color="#0F172A"), cliponaxis=False)
        style_fig(fig_cl, height=520, show_legend=False)
        fig_cl.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_range=[0, cp_df["avg_salary_usd"].max() * 2.5])
        st.plotly_chart(fig_cl, width="stretch")
        st.markdown('<div style="height: 24px;"></div>', unsafe_allow_html=True)

    pca_df = data["pca_sample"]
    if not pca_df.empty:
        pca_tr = pca_df.copy()
        pca_tr["cluster_label"] = pca_tr["cluster"].map(lambda c: CLUSTER_FULL_TR.get(int(c), f"Küme {int(c)+1}"))
        pca_y_min = float(pca_tr["pca_y"].min())
        pca_y_max = float(pca_tr["pca_y"].max())
        pca_y_span = pca_y_max - pca_y_min
        pca_y_padding = pca_y_span * 0.06 if pca_y_span > 0 else 0.1
        pca_cluster_order = [CLUSTER_FULL_TR[cid] for cid in range(6)]
        fig_pca = px.scatter(
            pca_tr,
            x="pca_x",
            y="pca_y",
            color="cluster_label",
            color_discrete_map={CLUSTER_FULL_TR[cid]: PALETTE[cid] for cid in range(6)},
            category_orders={"cluster_label": pca_cluster_order},
            hover_data=["title", "skills_preview", "salary_usd"],
            title="Beceri Vektörlerinin PCA 2B Küme Projeksiyonu<br>(K-Means k=6)",
            labels={"cluster_label": "Beceri Kümesi", "pca_x": "1. Temel Bileşen (PCA-1)", "pca_y": "2. Temel Bileşen (PCA-2)"},
            opacity=0.75,
        )
        fig_pca.update_traces(marker=dict(size=7, line=dict(color="#FFFFFF", width=0.6)))
        style_fig(fig_pca, height=800, show_legend=True)
        fig_pca.update_layout(
            width=1500,
            height=720,
            title=dict(x=0.5, xanchor="center", y=0.97, yanchor="top"),
            legend=dict(
                orientation="v",
                x=1.02,
                y=0.98,
                xanchor="left",
                yanchor="top",
                traceorder="normal",
                font=dict(size=14, color="#0F172A"),
            ),
            margin=dict(l=80, r=330, t=115, b=145),
        )
        fig_pca.update_xaxes(showticklabels=True, ticks="outside", automargin=True, title_standoff=26)
        fig_pca.update_yaxes(
            range=[pca_y_min - pca_y_padding, pca_y_max + pca_y_padding],
            automargin=True,
            title_standoff=20,
        )
        st.plotly_chart(fig_pca, width="stretch")

    st.divider()
    st.markdown("### 🎯 Canlı İş İlanı Sınıflandırıcı & Beceri Çıkarıcı Demo")
    presets = {
        "🤖 AI / ML Engineer": ("AI Engineer", "We need an AI Engineer to build machine learning models. Python, PyTorch, TensorFlow, Deep Learning, and NLP are required."),
        "☁️ Cloud / DevOps Engineer": ("Cloud DevOps Engineer", "We need a Cloud Engineer to manage cloud systems. Linux, Docker, Kubernetes, AWS, Terraform, and CI/CD are required."),
        "🧩 Backend + Cloud": ("Backend Software Engineer", "We are looking for a Backend Software Engineer to build REST APIs and microservices. Experience with Java, Spring Boot, Python, SQL, Docker, Kubernetes, AWS, and CI/CD is required."),
        "Backend Title / Cloud Duties": ("Backend Software Engineer", "We need a Backend Software Engineer to manage cloud infrastructure and deployments. Experience with AWS, Linux, Docker, Kubernetes, Terraform, Jenkins, and CI/CD is required."),
    }
    btn_cols = st.columns(4)
    if "demo_title" not in st.session_state:
        st.session_state["demo_title"] = presets["🤖 AI / ML Engineer"][0]
        st.session_state["demo_desc"] = presets["🤖 AI / ML Engineer"][1]
    for idx_b, (b_label, (b_t, b_d)) in enumerate(presets.items()):
        if btn_cols[idx_b].button(b_label, width="stretch", key=f"sec4_preset_{idx_b}"):
            st.session_state["demo_title"] = b_t
            st.session_state["demo_desc"] = b_d

    in_title = st.text_input("İlan Başlığı:", key="demo_title")
    in_desc = st.text_area("İlan Açıklaması:", height=100, key="demo_desc")
    predictor = data["live_predictor"]
    if predictor and (in_title or in_desc):
        res = predict_live_job(in_title, in_desc, predictor)
        cluster_disp = res["cluster_name"]
        for cid, cname in CLUSTER_FULL_TR.items():
            if cluster_disp.startswith(f"Küme {cid + 1}:"):
                cluster_disp = cname
                break
        r_a, r_b = st.columns(2)
        with r_a:
            st.markdown(stat_pill_html("Tahmin Edilen Meslek Alanı", f"{res['predicted_role_tr']} (Model olasılığı: %{res['probability_pct']})", "#059669"), unsafe_allow_html=True)
        with r_b:
            st.markdown(stat_pill_html("Atanan K-Means Beceri Kümesi", cluster_disp, "#7C3AED"), unsafe_allow_html=True)
        st.caption("Model olasılığı, Logistic Regression Softmax çıktısıdır; kalibre edilmemiştir ve model doğruluğunu göstermez.")

        badges = "".join(f'<span class="skill-badge">{s}</span>' for s in res["extracted_skills"])
        st.markdown(f"**Çıkarılan Beceriler:**<br>{badges if badges else 'Bulunamadı'}", unsafe_allow_html=True)

        prob_df = pd.DataFrame(res["probabilities"])
        prob_df["Etiket"] = prob_df["probability"].apply(lambda p: f"%{p:.1f}")
        fig_pr = px.bar(
            prob_df,
            x="probability",
            y="role_category_tr",
            orientation="h",
            text="Etiket",
            title="Canlı Model Olasılıkları (kalibre edilmemiş, %)",
            labels={"probability": "Model olasılığı (%)", "role_category_tr": ""},
            color_discrete_sequence=["#1D4ED8"],
        )
        fig_pr.update_traces(textposition="outside", textfont=dict(size=16, color="#0F172A"), cliponaxis=False)
        style_fig(fig_pr, height=380, show_legend=False)
        fig_pr.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_range=[0, 118])
        st.plotly_chart(fig_pr, width="stretch")


def render_section_5(data: dict) -> None:
    bm = data["benchmarks"]
    st.subheader("5️⃣ Büyük Veri Performans Deneyleri — Mulham Zrık (233311103)")
    if not bm:
        st.warning("Benchmark sonuçları henüz bulunamadı.")
        return

    scale_df = pd.DataFrame(bm.get("scale_benchmarks", []))
    fmt_df = pd.DataFrame(bm.get("format_benchmarks", []))
    thr_df = pd.DataFrame(bm.get("thread_scaling_benchmarks", []))
    eng_df = pd.DataFrame(bm.get("engine_comparison_benchmarks", []))
    join_df = pd.DataFrame(bm.get("join_strategy_benchmarks", []))

    # --- DENEY 1: ÖLÇEK ---
    st.markdown("#### Deney 1: Veri Ölçeği Etkisi (100 Bin · 1 Milyon · 5 Milyon)")
    if not scale_df.empty:
        sc_cols = st.columns(3)
        colors_sc = ["#0891B2", "#1D4ED8", "#7C3AED"]
        for i, row in scale_df.iterrows():
            sc_cols[i].markdown(
                stat_pill_html(
                    f"{row['scale_label']} Kayıt (PySpark)",
                    f"{row['total_sec']:.1f} sn  |  {fmt_int(row['throughput_rows_per_sec'])} satır/sn",
                    colors_sc[i % 3],
                ),
                unsafe_allow_html=True,
            )

        melted_s = scale_df.melt(
            id_vars=["scale_label"],
            value_vars=["read_sec", "nlp_sec", "join_agg_window_sec"],
            var_name="Aşama",
            value_name="Süre (sn)",
        )
        melted_s["Aşama"] = melted_s["Aşama"].map({
            "read_sec": "1. Parquet Okuma",
            "nlp_sec": "2. NLP Beceri Çıkarımı",
            "join_agg_window_sec": "3. Join + Agg + Window",
        })
        melted_s["SegLabel"] = melted_s["Süre (sn)"].apply(lambda v: f"{v:.1f}s" if v >= 35.0 else "")
        fig_sc = px.bar(
            melted_s,
            x="scale_label",
            y="Süre (sn)",
            color="Aşama",
            color_discrete_sequence=["#0891B2", "#1D4ED8", "#EA580C"],
            text="SegLabel",
            title="Ölçek Büyüdükçe Adım Bazlı İşlem Süresi (sn)",
            labels={"scale_label": "Veri Ölçeği"},
        )
        fig_sc.update_traces(textposition="inside", insidetextanchor="middle", textfont=dict(size=15.5, color="#FFFFFF"))
        style_fig(fig_sc, height=520, show_legend=True)
        total_annotations = [
            dict(
                x=r["scale_label"],
                y=float(r["total_sec"]),
                text=f"<b>Toplam: {r['total_sec']:.1f} sn</b>",
                showarrow=False,
                yshift=16,
                font=dict(size=15.5, color="#0F172A"),
            )
            for _, r in scale_df.iterrows()
        ]
        fig_sc.update_layout(
            yaxis_range=[0, float(scale_df["total_sec"].max()) * 1.18],
            annotations=total_annotations,
        )
        st.plotly_chart(fig_sc, width="stretch")

        scale_df["TpLabel"] = scale_df["throughput_rows_per_sec"].apply(lambda x: f"{fmt_int(x)} satır/sn")
        fig_tp = px.bar(
            scale_df,
            x="scale_label",
            y="throughput_rows_per_sec",
            text="TpLabel",
            color="scale_label",
            color_discrete_sequence=["#0891B2", "#1D4ED8", "#7C3AED"],
            title="Sabit JVM Maliyetinin Amortize Edilmesi: Verimlilik (Satır/sn)",
            labels={"scale_label": "Veri Ölçeği", "throughput_rows_per_sec": "Satır / Saniye"},
        )
        fig_tp.update_traces(textposition="outside", textfont=dict(size=16, color="#0F172A"), cliponaxis=False)
        style_fig(fig_tp, height=480, show_legend=False)
        fig_tp.update_layout(yaxis_range=[0, scale_df["throughput_rows_per_sec"].max() * 1.25])
        st.plotly_chart(fig_tp, width="stretch")
        render_why_banner(
            "İşlem Verimliliği (Throughput) & Başlangıç Maliyeti",
            "1M ve 5M kayıtta sabit Spark başlangıç maliyeti milyonlarca satıra bölündüğü için saniyede işlenen kayıt sayısı (Throughput) 100K'nın yaklaşık 2 katına çıkar."
        )

    # --- DENEY 2: FORMAT ---
    st.markdown("#### Deney 2: Depolama Formatı (CSV, Parquet ve Yıl Bölümlü Parquet)")
    f_cols = st.columns(3)
    f_cols[0].markdown(stat_pill_html("5M Disk Tasarrufu", "4.599 MB → 2.246 MB (%51.2 ↓)", "#059669"), unsafe_allow_html=True)
    f_cols[1].markdown(stat_pill_html("5M Seçici Sorgu (Sütun Budama)", "4.19 sn → 0.28 sn (15.1x Hızlı)", "#1D4ED8"), unsafe_allow_html=True)
    f_cols[2].markdown(stat_pill_html("5M Tam Tarama", "4.45 sn → 0.26 sn (17.2x Hızlı)", "#EA580C"), unsafe_allow_html=True)

    if not fmt_df.empty:
        fmt_df["format_tr"] = fmt_df["format"].map(lambda f: FORMAT_LABELS_TR.get(f, f))
        fmt_df["DiskLabel"] = fmt_df["disk_mb"].apply(lambda x: f"{fmt_int(x)} MB")
        fig_disk = px.bar(
            fmt_df,
            x="scale_label",
            y="disk_mb",
            color="format_tr",
            barmode="group",
            color_discrete_sequence=["#DC2626", "#1D4ED8", "#059669"],
            text="DiskLabel",
            title="Depolama Formatına Göre Disk Boyutu (MB — Küçük Olan Daha İyi)",
            labels={"scale_label": "Veri Ölçeği", "disk_mb": "Disk Alanı (MB)", "format_tr": "Format"},
        )
        fig_disk.update_traces(textposition="outside", textfont=dict(size=15, color="#0F172A"), cliponaxis=False)
        style_fig(fig_disk, height=540, show_legend=True)
        fig_disk.update_layout(bargap=0.26, bargroupgap=0.10, yaxis_range=[0, fmt_df["disk_mb"].max() * 1.24])
        st.plotly_chart(fig_disk, width="stretch")

        fmt_df["QueryLabel"] = fmt_df["selective_query_sec"].apply(lambda x: f"{x:.2f}s")
        fig_qsel = px.bar(
            fmt_df,
            x="scale_label",
            y="selective_query_sec",
            color="format_tr",
            barmode="group",
            color_discrete_sequence=["#DC2626", "#1D4ED8", "#059669"],
            text="QueryLabel",
            title="Seçici Sütun + Filtreli Sorgu Süresi (sn — Düşük Daha İyi)",
            labels={"scale_label": "Veri Ölçeği", "selective_query_sec": "Sorgu Süresi (sn)", "format_tr": "Format"},
        )
        fig_qsel.update_traces(textposition="outside", textfont=dict(size=15, color="#0F172A"), cliponaxis=False)
        style_fig(fig_qsel, height=540, show_legend=True)
        fig_qsel.update_layout(bargap=0.26, bargroupgap=0.10, yaxis_range=[0, fmt_df["selective_query_sec"].max() * 1.24])
        st.plotly_chart(fig_qsel, width="stretch")
        render_why_banner(
            "Sütun Budama (Column Pruning) & Blok Atlama",
            "Parquet sütun bazlı olduğu için sorguda seçilmeyen 850 karakterlik metin sütununu diskten hiç okumaz; Snappy sıkıştırma ile %51.2 alan ve 15.1x hız kazandırır."
        )

    # --- DENEY 3: PANDAS VS PYSPARK ---
    st.markdown("#### Deney 3: Tek İşlem Pandas vs Dağıtık PySpark (16 İzlek)")
    e_cols = st.columns(3)
    e_cols[0].markdown(stat_pill_html("100 Bin Kayıt", "PySpark 0.96s vs Pandas 2.28s (2.38x)", "#0891B2"), unsafe_allow_html=True)
    e_cols[1].markdown(stat_pill_html("1 Milyon Kayıt", "PySpark 4.68s vs Pandas 21.84s (4.66x)", "#1D4ED8"), unsafe_allow_html=True)
    e_cols[2].markdown(stat_pill_html("5 Milyon Kayıt", "PySpark 19.90s vs Pandas 112.37s (5.65x)", "#059669"), unsafe_allow_html=True)

    if not eng_df.empty:
        eng_df["EngLabel"] = eng_df["elapsed_sec"].apply(lambda x: f"{x:.1f} sn")
        fig_en = px.bar(
            eng_df,
            x="scale_label",
            y="elapsed_sec",
            color="engine",
            barmode="group",
            color_discrete_sequence=["#1D4ED8", "#DC2626"],
            text="EngLabel",
            title="Pandas (Tek İşlem) vs PySpark (local[*]) İşlem Süresi (sn)",
            labels={"scale_label": "Veri Ölçeği", "elapsed_sec": "Süre (sn)", "engine": "Motor"},
        )
        fig_en.update_traces(textposition="outside", textfont=dict(size=16, color="#0F172A"), cliponaxis=False)
        style_fig(fig_en, height=520, show_legend=True)
        fig_en.update_layout(bargap=0.28, bargroupgap=0.10, yaxis_range=[0, eng_df["elapsed_sec"].max() * 1.24])
        st.plotly_chart(fig_en, width="stretch")
        render_why_banner(
            "Tek Çekirdek vs Dağıtık Paralellik",
            "Pandas tek iş parçacığında metin taramasını sıralı yapıp 5M satırda 8.5 GB RAM tüketirken, PySpark işi 16 CPU izleğine bölerek 5.65 kat hızlı tamamlar."
        )

    # --- DENEY 4: PARALELLİK & JOIN ---
    st.markdown("#### Deney 4: Paralellik (Amdahl Yasası) ve 5M Birleştirme (Join) Stratejisi")
    if not thr_df.empty:
        thr_labels = [f"{r['speedup']:.2f}x ({r['elapsed_sec']:.2f}s)" for _, r in thr_df.iterrows()]
        thr_pos = ["bottom right" if int(r["threads"]) == 1 else "top center" for _, r in thr_df.iterrows()]
        fig_th = go.Figure()
        fig_th.add_trace(go.Scatter(
            x=thr_df["threads"],
            y=thr_df["speedup"],
            mode="lines+markers+text",
            name="Gerçek Ölçülen Hızlanma",
            line=dict(width=4.5, color="#1D4ED8"),
            marker=dict(size=13, color="#1D4ED8"),
            text=thr_labels,
            textposition=thr_pos,
            textfont=dict(size=15.5, color="#0F172A"),
            customdata=thr_df["elapsed_sec"],
            hovertemplate="<b>local[%{x}]</b><br>Hızlanma: %{y:.2f}x<br>Süre: %{customdata:.2f} sn<extra></extra>",
        ))
        fig_th.add_trace(go.Scatter(
            x=thr_df["threads"],
            y=thr_df["ideal_linear_speedup"],
            mode="lines",
            name="Teorik Doğrusal İdeal (1x → 16x)",
            line=dict(dash="dash", width=3, color="#64748B"),
            hovertemplate="<b>İdeal Doğrusal</b><br>%{x} İzlek → %{y}x<extra></extra>",
        ))
        style_fig(fig_th, height=520, show_legend=True, bottom_margin=135)
        fig_th.update_layout(
            title_text="<b>5M Veride İş Parçacığı Ölçeklenebilirliği (Disk G/Ç Doygunluğu)</b>",
            xaxis_title="İş Parçacığı Sayısı",
            yaxis_title="Hızlanma (x)",
            xaxis_range=[0.2, 17.8],
            yaxis_range=[0, 4.6],
            legend=dict(y=-0.26),
            annotations=[
                dict(
                    x=3.8,
                    y=3.8,
                    text="Teorik Doğrusal İdeal (4 İzlekte 4x → 16 İzlekte 16x)",
                    showarrow=True,
                    arrowhead=2,
                    ax=165,
                    ay=12,
                    font=dict(size=14, color="#475569"),
                )
            ],
        )
        fig_th.update_xaxes(
            tickmode="array",
            tickvals=[1, 4, 8, 16],
            ticktext=["1 İzlek (local[1])", "4 İzlek (local[4])", "8 İzlek (local[8])", "16 İzlek (local[16])"],
        )
        st.plotly_chart(fig_th, width="stretch")

    if not join_df.empty:
        join_df["strategy_tr"] = join_df["strategy"].map(lambda s: JOIN_LABELS_TR.get(s, s))
        join_df["JnLabel"] = join_df.apply(lambda r: f"{r['elapsed_sec']:.2f} sn  ({r['speedup']:.2f}x)", axis=1)
        fig_jn = px.bar(
            join_df,
            x="elapsed_sec",
            y="strategy_tr",
            orientation="h",
            color="strategy_tr",
            color_discrete_sequence=["#059669", "#DC2626"],
            text="JnLabel",
            title="5 Milyon Satır × Şirket Tablosu Birleştirme (Join) Stratejisi",
            labels={"strategy_tr": "", "elapsed_sec": "Süre (sn)"},
        )
        fig_jn.update_traces(textposition="outside", textfont=dict(size=16, color="#0F172A"), cliponaxis=False)
        style_fig(fig_jn, height=420, show_legend=False)
        fig_jn.update_layout(xaxis_range=[0, join_df["elapsed_sec"].max() * 1.46])
        st.plotly_chart(fig_jn, width="stretch")
        render_why_banner(
            "Amdahl Yasası & Veri Karıştırma (Shuffle) Maliyeti",
            "4 izlekten sonra disk G/Ç paylaşımı hızlanmayı ~2.18x'te doyurur; BroadcastHashJoin ise 5M satırın Shuffle edilmesini önleyerek SortMergeJoin'den 2.76x hızlı çalışır."
        )

    st.markdown("#### ⚖️ Avantajlar, Dezavantajlar ve Sistem Kısıtları (Tartışma)")
    render_concepts([
        ("Parquet & Broadcast Join Kısıtı", "Yüksek hız sağlar; ancak aşırı küçük dosya/partisyon metadata yükü oluşturur, Broadcast tablosu büyürse OOM riski doğar (SortMergeJoin gerekir).", "#1D4ED8"),
        ("850 Karakter & Sentetik Ölçekleme", "Tek-satır CSV paralelliği için 850 karakter sınırı %47.69 kapsama üretir; sentetik ölçekleme dağılımı korur ama yeni benzersiz metin çeşitliliği eklemez.", "#EA580C"),
        ("Model & Donanım Denge Noktası", "Logistic Regression %92.0 doğruluğa karşılık Naive Bayes'ten ~7x uzun eğitilir; tek makinede 4 izlek sonrası disk G/Ç darboğazı Amdahl doygunluğu yaratır.", "#7C3AED"),
    ])

    with st.expander("📚 Akademik Kaynakça (APA 7) ve Teknik Dokümantasyonlar"):
        st.markdown(
            """
- Amdahl, G. M. (1967). Validity of the single processor approach to achieving large scale computing capabilities. *Proceedings of the April 18–20, 1967, Spring Joint Computer Conference (AFIPS '67)*, 483–485. https://doi.org/10.1145/1465482.1465560
- Armbrust, M., Xin, R. S., Lian, C., Huai, Y., Liu, D., Bradley, J. K., Meng, X., Kaftan, T., Franklin, M. J., Ghodsi, A., & Zaharia, M. (2015). Spark SQL: Relational data processing in Spark. *Proceedings of the 2015 ACM SIGMOD International Conference on Management of Data*, 1383–1394. https://doi.org/10.1145/2723372.2742797
- Meng, X., Bradley, J., Yavuz, B., Sparks, E., Venkataraman, S., Liu, D., Freeman, J., Tsai, D. B., Amde, M., Owen, S., Xin, D., Xin, R., Franklin, M. J., Zadeh, R., Zaharia, M., & Talwalkar, A. (2016). MLlib: Machine learning in Apache Spark. *Journal of Machine Learning Research*, 17(34), 1–7. https://jmlr.org/papers/v17/15-237.html
- Zaharia, M., Xin, R. S., Wendell, P., Das, T., Armbrust, M., Dave, A., Meng, X., Rosen, J., Venkataraman, S., Franklin, M. J., Ghodsi, A., Gonzalez, J., Shenker, S., & Stoica, I. (2016). Apache Spark: A unified engine for big data processing. *Communications of the ACM*, 59(11), 56–65. https://doi.org/10.1145/2934664
- Apache Software Foundation. (2025). *Apache Spark SQL, DataFrames and Datasets Guide & MLlib Documentation*. https://spark.apache.org/docs/latest/
- Apache Software Foundation. (2025). *Apache Parquet Documentation: Columnar Storage Format*. https://parquet.apache.org/docs/
- **Açık Veri Setleri (HuggingFace):** `xanderios/linkedin-job-postings` (2023), `datastax/linkedin_job_listings` (2024), `arjun10g/na-tech-jobs` (2025–2026).
            """
        )


SECTION_RENDERERS = [
    render_section_1,
    render_section_2,
    render_section_3,
    render_section_4,
    render_section_5,
]


def main() -> None:
    if "active_section" not in st.session_state:
        st.session_state["active_section"] = 0
    if "nav_seq" not in st.session_state:
        st.session_state["nav_seq"] = 0

    if st.session_state.get("do_scroll_top", False):
        st.session_state["do_scroll_top"] = False
        scroll_page_to_top(st.session_state["nav_seq"])

    data = get_data()
    s1 = data["stage1"]
    s2 = data["stage2"]
    ml = data["ml_metrics"]
    active = st.session_state["active_section"]

    # ==================== SIDEBAR (TIKLANABİLİR MENÜ - PARANTEZSİZ) ====================
    with st.sidebar:
        st.title("📊 Proje 12")
        st.markdown("**Büyük Ölçekli İş İlanları ve Beceri Analizi**")
        st.markdown("### 🧭 Sunum Bölümleri")
        for sec in SECTIONS:
            btn_type = "primary" if active == sec["id"] else "secondary"
            st.button(
                f"**{sec['short']}**  \n{sec['student']}",
                key=f"sb_nav_{sec['id']}",
                type=btn_type,
                width="stretch",
                on_click=set_section,
                args=(sec["id"],),
            )

        st.button(
            "📜 Tüm Bölümleri Alt Alta Göster",
            key="sb_nav_all",
            type="primary" if active == "all" else "secondary",
            width="stretch",
            on_click=set_section,
            args=("all",),
        )
        st.divider()
        st.caption("PySpark 4.3 · Spark SQL · MLlib · Parquet · Plotly")

    # ==================== HEADER & KPI (YALNIZCA İLK BAŞTA) ====================
    if active in (0, "all"):
        st.title("🚀 Proje 12: Büyük Ölçekli İş İlanları ve Beceri Analizi")
        st.markdown(
            '<div class="rq-banner">🎯 Araştırma Sorusu: &ldquo;Hangi teknik yetkinliklerin talebi zaman içinde artıyor?&rdquo;</div>',
            unsafe_allow_html=True,
        )

        c1, c2, c3, c4 = st.columns(4)
        total_5m = s1.get("scale_counts", {}).get("5m", 5_000_000)
        seed_cnt = s1.get("seed_corpus_rows", 0)
        top_lr = ml.get("models_comparison", [{}])[0] if ml else {}
        with c1:
            st.markdown(kpi_html("İşlenen Maks. Veri", f"{total_5m:,}".replace(",", "."), "100K · 1M · 5M Ölçekleri", "#1D4ED8"), unsafe_allow_html=True)
        with c2:
            st.markdown(kpi_html("Gerçek Çekirdek Havuz", f"{seed_cnt:,}".replace(",", "."), "2023–2026 Açık Veri", "#059669"), unsafe_allow_html=True)
        with c3:
            st.markdown(kpi_html("Beceri Taksonomisi", f"{s2.get('taxonomy_skill_count', 83)} Beceri", f"Kapsama: %{s2.get('skill_coverage_pct', 0)}", "#EA580C"), unsafe_allow_html=True)
        with c4:
            st.markdown(kpi_html("MLlib Doğruluk", f"%{top_lr.get('accuracy', 0)*100:.1f}" if top_lr else "-", f"F1: {top_lr.get('f1', 0):.3f} (200K Test)", "#7C3AED"), unsafe_allow_html=True)

        st.divider()

    # ==================== İÇERİK ALANI ====================
    if active == "all":
        for idx, renderer in enumerate(SECTION_RENDERERS):
            renderer(data)
            render_section_footer(idx)
            if idx < len(SECTION_RENDERERS) - 1:
                st.divider()
    else:
        idx = int(active)
        SECTION_RENDERERS[idx](data)
        st.divider()
        b_prev, _, b_next = st.columns([1.2, 2.0, 1.4])
        if idx > 0:
            b_prev.button(
                f"⬅️ Önceki: {SECTIONS[idx - 1]['short']}",
                key=f"bottom_prev_{idx}",
                width="stretch",
                on_click=set_section,
                args=(idx - 1,),
            )
        if idx < len(SECTIONS) - 1:
            b_next.button(
                f"Sonraki: {SECTIONS[idx + 1]['short']} ➡️",
                key=f"bottom_next_{idx}",
                type="primary",
                width="stretch",
                on_click=set_section,
                args=(idx + 1,),
            )
        render_section_footer(idx)


if __name__ == "__main__":
    main()
