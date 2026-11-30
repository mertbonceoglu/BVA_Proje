"""
Proje 12: Büyük Ölçekli İş İlanları ve Beceri Analizi — İnteraktif Web Dashboard
Çalıştırma: streamlit run app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.config import ROLE_CATEGORIES_TR
from src.dashboard_helpers import EXAM_QUESTIONS, load_all_artifacts, predict_live_job

st.set_page_config(
    page_title="Proje 12 | Büyük Ölçekli İş İlanları ve Beceri Analizi",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .kpi-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 14px 18px;
        color: #f8fafc;
        margin-bottom: 8px;
    }
    .kpi-title { font-size: 0.82rem; color: #94a3b8; margin-bottom: 4px; }
    .kpi-value { font-size: 1.55rem; font-weight: 700; color: #38bdf8; }
    .kpi-sub { font-size: 0.78rem; color: #cbd5e1; margin-top: 2px; }
    .why-box {
        background-color: #0f172a;
        border-left: 4px solid #38bdf8;
        padding: 12px 16px;
        border-radius: 6px;
        color: #e2e8f0;
        margin: 8px 0 16px 0;
        font-size: 0.93rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SECTIONS = [
    {"id": 0, "short": "1️⃣ Mimari & Veri", "student": "233311006 · Mert Bönceoğlu", "sidebar": "1️⃣ Mimari & Veri (Mert)"},
    {"id": 1, "short": "2️⃣ NLP & Beceriler", "student": "233311026 · Serdar Özen", "sidebar": "2️⃣ NLP & Beceriler (Serdar)"},
    {"id": 2, "short": "3️⃣ Zaman & Sektör", "student": "233311032 · Taha Kazım Gölbaşı", "sidebar": "3️⃣ Zaman & Sektör (Taha)"},
    {"id": 3, "short": "4️⃣ MLlib & Demo", "student": "233311103 · Ele Hashash", "sidebar": "4️⃣ MLlib & Demo (Ele)"},
    {"id": 4, "short": "5️⃣ Benchmark", "student": "233311127 · Mulham Zrık", "sidebar": "5️⃣ Benchmark (Mulham)"},
    {"id": 5, "short": "6️⃣ Sınav & Sunum", "student": "Ortak · 10 Soru & Sunum Akışı", "sidebar": "6️⃣ 10 Sınav Sorusu & Sunum"},
]


@st.cache_data(show_spinner=False)
def get_data() -> dict:
    return load_all_artifacts()


def kpi_html(title: str, value: str, sub: str = "") -> str:
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-title">{title}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div>'
        f"</div>"
    )


def render_why_box(title: str, body: str) -> None:
    st.markdown(f'<div class="why-box"><strong>💡 {title}</strong><br>{body}</div>', unsafe_allow_html=True)


def set_section(sec_id: int | str) -> None:
    st.session_state["active_section"] = sec_id


def render_section_1(data: dict) -> None:
    s1 = data["stage1"]
    st.subheader("1. Sistem Mimarisi, Açık Kaynak Veri Havuzu ve Ölçekleme (233311006 - Mert Bönceoğlu)")
    col_a, col_b = st.columns([1.2, 1.0])
    with col_a:
        st.markdown(
            """
            #### Uçtan Uca Büyük Veri İşleme Boru Hattı
            1. **Veri Kaynağı & Ölçekleme (`stage1_data_engineering.py`):** 2023–2026 dönemini kapsayan 3 gerçek açık kaynak iş ilanı veri seti tek şemada birleştirildi, tek satır CSV güvenliği uygulandı ve **100.000, 1.000.000, 5.000.000** satır olarak **CSV + Parquet + Year-Partitioned Parquet** formatlarında üretildi.
            2. **Dağıtık NLP (`stage2_nlp_skill_extraction.py`):** Python UDF darboğazı olmadan `%100 Native JVM` `split + array_intersect` ile metinler temizlendi ve **83 teknik beceri** çıkarıldı.
            3. **Spark SQL & Window (`stage3_spark_analytics.py`):** Broadcast Join + `LAG`, `DENSE_RANK` ve `3 Çeyrek Hareketli Ortalama` ile zaman/şehir/sektör trendleri hesaplandı.
            4. **Spark MLlib (`stage4_mllib_models.py`):** TF-IDF + Multinomial Logistic Regression / Naive Bayes ve K-Means / PCA uygulandı.
            5. **Performans Deneyleri (`stage5_benchmarks.py`):** Ölçek, format, paralellik, Pandas vs PySpark ve Join stratejileri ölçüldü.
            """
        )
    with col_b:
        src_stats = s1.get("source_stats", {})
        src_rows = [
            {"Veri Seti": "LinkedIn Job Postings (2023)", "Ham Satır": src_stats.get("linkedin_2023", {}).get("raw_rows", 0), "Teknik Filtreli": src_stats.get("linkedin_2023", {}).get("tech_filtered_rows", 0)},
            {"Veri Seti": "LinkedIn Job Listings (2024)", "Ham Satır": src_stats.get("linkedin_2024", {}).get("raw_rows", 0), "Teknik Filtreli": src_stats.get("linkedin_2024", {}).get("tech_filtered_rows", 0)},
            {"Veri Seti": "NA Tech Jobs Enriched (2025-2026)", "Ham Satır": src_stats.get("na_tech_2025_2026", {}).get("raw_rows", 0), "Teknik Filtreli": src_stats.get("na_tech_2025_2026", {}).get("tech_filtered_rows", 0)},
        ]
        st.markdown("#### Açık Kaynak Veri Setleri")
        st.dataframe(pd.DataFrame(src_rows), width="stretch", hide_index=True)

        sc = s1.get("scale_counts", {})
        scale_tbl = pd.DataFrame([
            {"Ölçek": "100K", "Satır Sayısı": f"{sc.get('100k', 0):,}", "Formatlar": "CSV + Parquet"},
            {"Ölçek": "1M", "Satır Sayısı": f"{sc.get('1m', 0):,}", "Formatlar": "CSV + Parquet"},
            {"Ölçek": "5M", "Satır Sayısı": f"{sc.get('5m', 0):,}", "Formatlar": "CSV + Parquet + Partitioned Parquet"},
        ])
        st.markdown("#### Üretilen Deney Ölçekleri")
        st.dataframe(scale_tbl, width="stretch", hide_index=True)

    role_dist = pd.DataFrame(s1.get("role_distribution", []))
    q_dist = pd.DataFrame(s1.get("quarter_distribution", []))
    g1, g2 = st.columns(2)
    with g1:
        if not role_dist.empty:
            role_dist["Meslek Alanı"] = role_dist["role_category"].map(lambda x: ROLE_CATEGORIES_TR.get(x, x))
            fig_r = px.bar(
                role_dist, x="count", y="Meslek Alanı", orientation="h",
                color="avg_salary_usd", color_continuous_scale="Tealgrn",
                title="5M Veri Setinde Meslek Alanı Dağılımı ve Ort. Maaş ($)",
                labels={"count": "İlan Sayısı", "avg_salary_usd": "Ort. Maaş ($)"},
            )
            fig_r.update_layout(yaxis={"categoryorder": "total ascending"}, height=380)
            st.plotly_chart(fig_r, width="stretch")
    with g2:
        if not q_dist.empty:
            fig_q = px.bar(
                q_dist, x="year_quarter", y="count",
                title="14 Çeyrek (2023-Q1 – 2026-Q2) Zaman Sürekliliği Dağılımı",
                labels={"year_quarter": "Çeyrek", "count": "İlan Sayısı"},
                color_discrete_sequence=["#38bdf8"],
            )
            fig_q.update_layout(height=380)
            st.plotly_chart(fig_q, width="stretch")

    st.markdown("#### Örnek Standartlaştırılmış İş İlanı Kayıtları (5M Havuzdan Örnek)")
    if not data["sample_jobs"].empty:
        st.dataframe(
            data["sample_jobs"][["job_id", "posted_date", "title", "company_name", "city", "work_type", "experience_level", "role_category", "salary_usd"]].head(12),
            width="stretch", hide_index=True,
        )


def render_section_2(data: dict) -> None:
    st.subheader("2. Dağıtık NLP Metin Temizleme ve Beceri Çıkarımı (233311026 - Serdar Özen)")
    render_why_box(
        "Mühendislik Kararı: Neden Python UDF Yerine Native JVM `split + array_intersect`?",
        "5 milyon satırda Python UDF kullanmak veriyi JVM'den Python alt süreçlerine satır satır serileştireceği için ciddi darboğaz yaratır. "
        "Bunun yerine C++/C#/.NET/CI-CD gibi özel noktalama içeren terimleri önce güvenli tokenlara (`cpp_lang`, `csharp_lang`, `dotnet_fw`, `cicd`) dönüştürdük, "
        "`Go` ve `R` dilleri için bağlamsal kelime kontrolü uyguladık ve tek-kelimeli becerileri O(N) `F.split + F.array_intersect`, çok-kelimeli becerileri ise `F.regexp_extract_all` ile Spark JVM içinde paralel çıkardık."
    )

    top_sk = data["top_skills"]
    if not top_sk.empty:
        cats = ["Tümü"] + sorted(top_sk["skill_category"].unique().tolist())
        sel_cat = st.selectbox("Kategoriye Göre Filtrele:", cats, key="sec2_cat")
        filt_sk = top_sk if sel_cat == "Tümü" else top_sk[top_sk["skill_category"] == sel_cat]

        c_left, c_right = st.columns([1.15, 1.0])
        with c_left:
            fig_top = px.bar(
                filt_sk.head(20), x="penetration_pct", y="display_name", orientation="h",
                color="skill_category", text="penetration_pct",
                title="En Çok Talep Edilen Teknik Beceriler (% İlan Oranı - 5M Kayıt)",
                labels={"penetration_pct": "İlanlarda Geçme Oranı (%)", "display_name": "Teknoloji", "skill_category": "Kategori"},
            )
            fig_top.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            fig_top.update_layout(yaxis={"categoryorder": "total ascending"}, height=520)
            st.plotly_chart(fig_top, width="stretch")

        with c_right:
            fig_tree = px.treemap(
                top_sk, path=["skill_category", "display_name"], values="postings_count",
                color="penetration_pct", color_continuous_scale="Blues",
                title="Teknoloji Kategorileri ve Beceri Hiyerarşisi (Treemap)",
            )
            fig_tree.update_layout(height=520)
            st.plotly_chart(fig_tree, width="stretch")

    coocc = data["cooccurrence"]
    if not coocc.empty:
        st.markdown("#### Birlikte En Sık Aranan Teknoloji Çiftleri (Skill Co-Occurrence)")
        coocc_top = coocc.head(20).copy()
        coocc_top["pair_label"] = coocc_top["display_a"] + " + " + coocc_top["display_b"]
        fig_co = px.bar(
            coocc_top, x="pair_count", y="pair_label", orientation="h",
            color="pair_count", color_continuous_scale="Viridis",
            title="5M İlanda En Sık Birlikte Geçen İlk 20 Teknoloji Çifti",
            labels={"pair_count": "Birlikte Geçme Sayısı", "pair_label": "Teknoloji Çifti"},
        )
        fig_co.update_layout(yaxis={"categoryorder": "total ascending"}, height=460)
        st.plotly_chart(fig_co, width="stretch")

    st.markdown("#### Ham İlan -> Temiz Metin -> Çıkarılan Beceriler (Canlı Dönüşüm Örnekleri)")
    examples = data["cleaning_examples"] or []
    if examples:
        idx_ex = st.slider("Örnek İlan Seçin:", 1, len(examples), 1, key="sec2_ex_slider") - 1
        ex = examples[idx_ex]
        e1, e2, e3 = st.columns(3)
        with e1:
            st.markdown(f"**Ham İlan ({ex['title']})**")
            st.text_area("Ham Metin", ex["raw_description"], height=160, disabled=True, key=f"sec2_raw_{idx_ex}")
        with e2:
            st.markdown("**NLP Normalize Metin**")
            st.text_area("Temizlenmiş Tokenlar", ex["clean_text_preview"], height=160, disabled=True, key=f"sec2_cln_{idx_ex}")
        with e3:
            st.markdown(f"**Çıkarılan Beceriler ({ex['skill_count']} adet)**")
            st.success(" • ".join(ex["extracted_skills"]))


def render_section_3(data: dict) -> None:
    st.subheader("3. Spark SQL, Broadcast Join & Window Trend Analitiği (233311032 - Taha Kazım Gölbaşı)")
    trends = data["trends_quarterly"]
    growth = data["growth_ranking"]

    if not trends.empty:
        default_skills = [s for s in ["LLM", "Generative AI", "PyTorch", "Kubernetes", "Apache Spark", "Databricks", "Snowflake", "Python"] if s in trends["display_name"].unique()]
        all_disp = sorted(trends["display_name"].unique().tolist())
        selected_skills = st.multiselect("Zaman Trendini İncelemek İstediğiniz Teknolojiler:", all_disp, default=default_skills[:6], key="sec3_skills")
        metric_mode = st.radio("Gösterim Metriği:", ["Çeyreklik Talep Payı (%)", "3-Çeyrek Hareketli Ortalama (Window AVG)"], horizontal=True, key="sec3_metric")
        y_col = "demand_share_pct" if metric_mode.startswith("Çeyrek") else "moving_avg_3q"

        if selected_skills:
            sub_t = trends[trends["display_name"].isin(selected_skills)].sort_values(["year", "quarter"])
            fig_tr = px.line(
                sub_t, x="year_quarter", y=y_col, color="display_name", markers=True,
                title=f"2023-Q1 – 2026-Q2 Teknoloji Talep Trendi ({metric_mode})",
                labels={"year_quarter": "Çeyrek", y_col: "Talep Payı (%)", "display_name": "Teknoloji"},
            )
            fig_tr.update_layout(height=420)
            st.plotly_chart(fig_tr, width="stretch")

    g_col1, g_col2 = st.columns(2)
    with g_col1:
        if not growth.empty:
            top_rising = growth.head(15)
            fig_gr = px.bar(
                top_rising, x="overall_growth_pct", y="display_name", orientation="h",
                color="skill_category", text="overall_growth_pct",
                title="Araştırma Sorusu Yanıtı: Talebi En Hızlı Artan İlk 15 Teknoloji (2023 vs 2025/2026 %)",
                labels={"overall_growth_pct": "Talep Payı Artış Oranı (%)", "display_name": "Teknoloji"},
            )
            fig_gr.update_traces(texttemplate="%{text:+.1f}%", textposition="outside")
            fig_gr.update_layout(yaxis={"categoryorder": "total ascending"}, height=470)
            st.plotly_chart(fig_gr, width="stretch")

    with g_col2:
        ranks = data["yearly_ranks"]
        if not ranks.empty:
            top12_names = ranks[ranks["year"] == 2026].head(12)["display_name"].tolist()
            sub_r = ranks[ranks["display_name"].isin(top12_names)]
            fig_rk = px.line(
                sub_r, x="year", y="yearly_rank", color="display_name", markers=True,
                title="Yıllık Sıralama Değişimi (Window DENSE_RANK: 2023 – 2026)",
                labels={"year": "Yıl", "yearly_rank": "Sıralama (1 = En Yüksek)", "display_name": "Teknoloji"},
            )
            fig_rk.update_yaxes(autorange="reversed", dtick=1)
            fig_rk.update_xaxes(dtick=1)
            fig_rk.update_layout(height=470)
            st.plotly_chart(fig_rk, width="stretch")

    sec_mat = data["sector_matrix"]
    if not sec_mat.empty:
        top15_sk = sec_mat.groupby("display_name")["postings_count"].sum().nlargest(15).index.tolist()
        piv = sec_mat[sec_mat["display_name"].isin(top15_sk)].pivot_table(
            index="sector", columns="display_name", values="sector_share_pct", fill_value=0.0
        )
        fig_hm = px.imshow(
            piv, text_auto=".1f", aspect="auto", color_continuous_scale="YlGnBu",
            title="Sektör x Teknoloji Talep Yoğunluğu Isı Haritası (% Sektör İlan Payı - Broadcast Join Çıktısı)",
            labels={"x": "Teknoloji", "y": "Sektör", "color": "Pay (%)"},
        )
        fig_hm.update_layout(height=420)
        st.plotly_chart(fig_hm, width="stretch")

    c_city, c_work = st.columns(2)
    with c_city:
        cities = data["city_summary"]
        if not cities.empty:
            cities_clean = cities[
                ~cities["city"].isin(["United States", "Canada", "United Kingdom", "USA", "Anywhere", "Remote", "North America"])
            ]
            fig_ct = px.bar(
                cities_clean.head(12), x="total_jobs", y="city", orientation="h",
                color="avg_salary_usd", color_continuous_scale="Plasma",
                hover_data=["country", "remote_pct", "top_3_skills"],
                title="En Fazla Teknik İlan Yayınlanan İlk 12 Şehir ve Ort. Maaş ($)",
                labels={"total_jobs": "İlan Sayısı", "city": "Şehir", "avg_salary_usd": "Ort. Maaş ($)"},
            )
            fig_ct.update_layout(yaxis={"categoryorder": "total ascending"}, height=420)
            st.plotly_chart(fig_ct, width="stretch")
    with c_work:
        work_exp = data["work_exp"]
        if not work_exp.empty:
            agg_we = work_exp.groupby(["experience_level", "work_type"], as_index=False).agg(
                job_count=("job_count", "sum"), avg_salary_usd=("avg_salary_usd", "mean")
            )
            fig_we = px.bar(
                agg_we, x="experience_level", y="avg_salary_usd", color="work_type", barmode="group",
                title="Deneyim Seviyesi ve Çalışma Modeline Göre Ortalama Maaş ($)",
                labels={"experience_level": "Deneyim Seviyesi", "avg_salary_usd": "Ort. Maaş ($)", "work_type": "Çalışma Tipi"},
            )
            fig_we.update_layout(height=420)
            st.plotly_chart(fig_we, width="stretch")


def render_section_4(data: dict) -> None:
    ml = data["ml_metrics"]
    st.subheader("4. Spark MLlib Sınıflandırma, K-Means Kümeleme ve Canlı Demo (233311103 - Ele Hashash)")
    if not ml:
        st.warning("MLlib sonuçları henüz bulunamadı.")
        return

    mc_df = pd.DataFrame(ml.get("models_comparison", []))
    m1, m2 = st.columns([1.0, 1.1])
    with m1:
        st.markdown("#### Denetimli Sınıflandırma Performansı (800K Eğitim / 200K Test)")
        st.dataframe(mc_df, width="stretch", hide_index=True)
        st.info(
            f"**5 Milyon İlanda Dağıtık Batch Çıkarım:** `{ml.get('batch_inference_5m_sec')} sn` "
            f"(`{ml.get('batch_inference_5m_throughput', 0):,.0f}` ilan/sn)"
        )
        pcm = pd.DataFrame(ml.get("per_class_metrics", []))
        if not pcm.empty:
            st.dataframe(pcm[["role_category_tr", "support", "precision", "recall", "f1"]], width="stretch", hide_index=True)
    with m2:
        cm = np.array(ml.get("confusion_matrix", []))
        lbls_tr = ml.get("labels_tr", [])
        if cm.size > 0:
            fig_cm = px.imshow(
                cm, x=lbls_tr, y=lbls_tr, text_auto=True, color_continuous_scale="Blues",
                title="Logistic Regression Confusion Matrix (200K Test İlanı)",
                labels={"x": "Tahmin Edilen Alan", "y": "Gerçek Alan", "color": "Adet"},
            )
            fig_cm.update_layout(height=450)
            st.plotly_chart(fig_cm, width="stretch")

    st.divider()
    k1, k2 = st.columns([1.0, 1.2])
    with k1:
        st.markdown("#### Denetimsiz Kümeleme: K-Means & Bisecting K-Means Karşılaştırması")
        k_df = pd.DataFrame(ml.get("clustering_k_comparison", []))
        if not k_df.empty:
            st.dataframe(k_df, width="stretch", hide_index=True)
        cp_df = pd.DataFrame(ml.get("cluster_profiles", []))
        if not cp_df.empty:
            cp_df["Başlıca Beceriler"] = cp_df["top_skills"].apply(lambda x: ", ".join(x[:6]))
            st.dataframe(cp_df[["cluster_name_tr", "share_pct", "avg_salary_usd", "Başlıca Beceriler"]], width="stretch", hide_index=True)
    with k2:
        pca_df = data["pca_sample"]
        if not pca_df.empty:
            fig_pca = px.scatter(
                pca_df, x="pca_x", y="pca_y", color="cluster_name",
                hover_data=["title", "skills_preview", "salary_usd"],
                title="Beceri Vektörlerinin PCA 2B Küme Projeksiyonu (K-Means k=6)",
                opacity=0.72,
            )
            fig_pca.update_layout(height=460)
            st.plotly_chart(fig_pca, width="stretch")

    st.divider()
    st.markdown("### 🎯 Canlı İş İlanı Sınıflandırıcı & Beceri Çıkarıcı Demo (Sunum İçin)")
    presets = {
        "AI / LLM Mühendisi": ("Senior Generative AI & LLM Engineer", "We are hiring an AI Engineer experienced in Python, PyTorch, Large Language Models (LLM), RAG, LangChain, Hugging Face, Docker and Kubernetes on AWS."),
        "Büyük Veri Mühendisi": ("Lead Data Engineer (Spark / Databricks)", "Build large-scale ETL pipelines using Apache Spark, PySpark, Kafka, Airflow, Databricks, Snowflake, SQL, dbt and Apache Parquet on Azure."),
        "Cloud / DevOps Mühendisi": ("Staff Platform & DevOps Engineer", "Manage production cloud infrastructure with Kubernetes, Terraform, Docker, AWS, CI/CD, GitHub Actions, Prometheus, Grafana and Linux."),
        "Full-Stack Web Geliştirici": ("Senior Full-Stack Software Engineer", "Develop modern SaaS web apps using TypeScript, React, Next.js, Node.js, PostgreSQL, Redis, GraphQL and REST API."),
    }
    btn_cols = st.columns(4)
    if "demo_title" not in st.session_state:
        st.session_state["demo_title"] = presets["AI / LLM Mühendisi"][0]
        st.session_state["demo_desc"] = presets["AI / LLM Mühendisi"][1]
    for idx_b, (b_label, (b_t, b_d)) in enumerate(presets.items()):
        if btn_cols[idx_b].button(b_label, width="stretch", key=f"sec4_preset_{idx_b}"):
            st.session_state["demo_title"] = b_t
            st.session_state["demo_desc"] = b_d

    in_title = st.text_input("İlan Başlığı:", key="demo_title")
    in_desc = st.text_area("İlan Açıklaması:", height=110, key="demo_desc")
    predictor = data["live_predictor"]
    if predictor and (in_title or in_desc):
        res = predict_live_job(in_title, in_desc, predictor)
        r1, r2 = st.columns([1.0, 1.1])
        with r1:
            st.success(f"**Tahmin Edilen Meslek Alanı:** {res['predicted_role_tr']} (**%{res['confidence_pct']}** güven)")
            st.info(f"**Atanan Beceri Kümesi:** {res['cluster_name']}")
            st.markdown("**Çıkarılan Teknik Beceriler:** " + (" · ".join(f"`{s}`" for s in res["extracted_skills"]) if res["extracted_skills"] else "*Bulunamadı*"))
        with r2:
            prob_df = pd.DataFrame(res["probabilities"])
            fig_pr = px.bar(
                prob_df, x="probability", y="role_category_tr", orientation="h",
                title="Sınıf Olasılık Dağılımı (%)", labels={"probability": "Olasılık (%)", "role_category_tr": "Meslek Alanı"},
                color="probability", color_continuous_scale="Teal",
            )
            fig_pr.update_layout(yaxis={"categoryorder": "total ascending"}, height=260, showlegend=False)
            st.plotly_chart(fig_pr, width="stretch")


def render_section_5(data: dict) -> None:
    bm = data["benchmarks"]
    st.subheader("5. Büyük Veri Performans (Benchmark) Deneyleri ve Neden-Sonuç Yorumları (233311127 - Mulham Zrık)")
    if not bm:
        st.warning("Benchmark sonuçları henüz bulunamadı.")
        return

    scale_df = pd.DataFrame(bm.get("scale_benchmarks", []))
    fmt_df = pd.DataFrame(bm.get("format_benchmarks", []))
    thr_df = pd.DataFrame(bm.get("thread_scaling_benchmarks", []))
    eng_df = pd.DataFrame(bm.get("engine_comparison_benchmarks", []))
    join_df = pd.DataFrame(bm.get("join_strategy_benchmarks", []))

    st.markdown("#### Deney 1: Veri Ölçeği Etkisi (100 Bin vs 1 Milyon vs 5 Milyon Kayıt)")
    if not scale_df.empty:
        s_col1, s_col2 = st.columns(2)
        with s_col1:
            melted_s = scale_df.melt(
                id_vars=["scale_label"], value_vars=["read_sec", "nlp_sec", "join_agg_window_sec"],
                var_name="Aşama", value_name="Süre (sn)",
            )
            melted_s["Aşama"] = melted_s["Aşama"].map({
                "read_sec": "1. Parquet Okuma",
                "nlp_sec": "2. NLP Beceri Çıkarımı",
                "join_agg_window_sec": "3. Join + Agg + Window",
            })
            fig_sc = px.bar(
                melted_s, x="scale_label", y="Süre (sn)", color="Aşama",
                title="Ölçek Büyüdükçe Adım Bazlı İşlem Süresi (PySpark local[*])",
                labels={"scale_label": "Veri Ölçeği"},
            )
            fig_sc.update_layout(height=360)
            st.plotly_chart(fig_sc, width="stretch")
        with s_col2:
            fig_tp = px.line(
                scale_df, x="scale_label", y="throughput_rows_per_sec", markers=True,
                title="Ölçeklere Göre Veri İşleme Verimliliği (Throughput - Satır/sn)",
                labels={"scale_label": "Veri Ölçeği", "throughput_rows_per_sec": "Satır / Saniye"},
            )
            fig_tp.update_layout(height=360)
            st.plotly_chart(fig_tp, width="stretch")
        st.dataframe(scale_df[["scale_label", "rows", "read_sec", "nlp_sec", "join_agg_window_sec", "total_sec", "throughput_rows_per_sec", "peak_rss_mb"]], width="stretch", hide_index=True)
        render_why_box(
            "Neden Böyle Sonuç Verdi? (Ölçeklenme & Throughput Analizi)",
            "100 bin kayıtta toplam sürenin önemli kısmı JVM görev zamanlama (scheduling) ve Catalyst optimizasyonuna giderken, "
            "1 milyon ve 5 milyon kayıtta sabit başlangıç maliyeti milyonlarca satıra bölünür (amortize olur). "
            "Bu nedenle 1M ve 5M kayıtta satır/saniye throughput değeri (~8.250 satır/sn) 100K'ya kıyasla neredeyse iki katına çıkar."
        )

    st.markdown("#### Deney 2: Depolama Formatı Karşılaştırması (CSV vs Parquet Snappy vs Year-Partitioned Parquet)")
    if not fmt_df.empty:
        f1, f2 = st.columns(2)
        with f1:
            fig_disk = px.bar(
                fmt_df, x="scale_label", y="disk_mb", color="format", barmode="group",
                title="Disk Boyutu Karşılaştırması (MB - Küçük Olan Daha İyi)",
                labels={"scale_label": "Veri Ölçeği", "disk_mb": "Disk Alanı (MB)", "format": "Format"},
            )
            fig_disk.update_layout(height=360)
            st.plotly_chart(fig_disk, width="stretch")
        with f2:
            fig_qsel = px.bar(
                fmt_df, x="scale_label", y="selective_query_sec", color="format", barmode="group",
                title="Seçici Sütun + Filtreli Sorgu Süresi (sn - Küçük Olan Daha İyi)",
                labels={"scale_label": "Veri Ölçeği", "selective_query_sec": "Sorgu Süresi (sn)", "format": "Format"},
            )
            fig_qsel.update_layout(height=360)
            st.plotly_chart(fig_qsel, width="stretch")
        st.dataframe(fmt_df, width="stretch", hide_index=True)
        render_why_box(
            "Neden Böyle Sonuç Verdi? (CSV vs Parquet & Partition Pruning)",
            "CSV tüm sütunları düz metin (satır bazlı) olarak sakladığı için her sorguda tüm gigabaytları satır satır tarayıp metin ayrıştırması yapar. "
            "Parquet ise sütun bazlı (columnar) depolama + Snappy sıkıştırması ile diskte %51.2 daha az yer kaplar, seçici sorgularda yalnızca istenen 3 sütunu okur (**Column Pruning**), "
            "istatistiklerle blok atlar (**Predicate Pushdown**) ve `year` bölümlemesinde eski yılların klasörlerini hiç açmaz (**Partition Pruning**)."
        )

    st.markdown("#### Deney 3: Paralellik (Çekirdek Ölçekleme), Motor (Pandas vs PySpark) ve Join Stratejisi")
    p1, p2, p3 = st.columns(3)
    with p1:
        if not thr_df.empty:
            fig_th = go.Figure()
            fig_th.add_trace(go.Scatter(x=thr_df["threads"], y=thr_df["speedup"], mode="lines+markers+text", name="Gerçek Speedup", text=thr_df["speedup"].apply(lambda x: f"{x:.2f}x"), textposition="top center"))
            fig_th.add_trace(go.Scatter(x=thr_df["threads"], y=thr_df["ideal_linear_speedup"], mode="lines", name="İdeal Lineer", line=dict(dash="dash", color="gray")))
            fig_th.update_layout(title="5M Veride Çekirdek Speedup (local[1..16])", xaxis_title="İş Parçacığı", yaxis_title="Hızlanma (x)", height=360)
            st.plotly_chart(fig_th, width="stretch")
    with p2:
        if not eng_df.empty:
            fig_en = px.line(
                eng_df, x="scale_label", y="elapsed_sec", color="engine", markers=True,
                title="Pandas (Tek İşlem) vs PySpark (local[*]) Kesişimi",
                labels={"scale_label": "Veri Ölçeği", "elapsed_sec": "Süre (sn)", "engine": "Motor"},
            )
            fig_en.update_layout(height=360)
            st.plotly_chart(fig_en, width="stretch")
    with p3:
        if not join_df.empty:
            fig_jn = px.bar(
                join_df, x="strategy", y="elapsed_sec", color="strategy", text="elapsed_sec",
                title="5M Satır Join Stratejisi Kıyaslaması",
                labels={"strategy": "Join Stratejisi", "elapsed_sec": "Süre (sn)"},
            )
            fig_jn.update_traces(texttemplate="%{text:.2f}s", textposition="outside")
            fig_jn.update_layout(height=360, showlegend=False)
            st.plotly_chart(fig_jn, width="stretch")

    render_why_box(
        "Neden Böyle Sonuç Verdi? (Amdahl Yasası, Motor Kesişimi ve Shuffle Maliyeti)",
        "• **Çekirdek Ölçekleme:** 1 izlekten 4–16 izleğe geçildiğinde hızlanma ~2.18x düzeyine çıkar; ardından disk G/Ç paylaşımı ve Shuffle senkronizasyonu (Amdahl Yasası) nedeniyle eğri doyar.<br>"
        "• **Pandas vs PySpark:** 5M ölçeğinde tek çekirdekli Pandas `112.37 sn` sürerken PySpark 16 iş parçacığıyla `19.90 sn` (**5.65x hızlı**) tamamlar.<br>"
        "• **BroadcastHashJoin vs SortMergeJoin:** Küçük boyut tablosunu (`company_sectors`) executorlara yayınlamak (`0.68 sn`), 5 milyon satırın ağ/disk üzerinden yeniden dağıtılıp sıralanmasını (`1.87 sn`) önlediği için **2.76x** hız kazancı sağlar."
    )


def render_section_6(_data: dict) -> None:
    st.subheader("6. Zorunlu 10 Çoktan Seçmeli Sınav Sorusu (5 Seçenekli) ve Sunum Akışı")
    show_all = st.checkbox("Tüm Cevap Anahtarını ve Açıklamalarını Göster", value=False, key="sec6_show_all")
    for q in EXAM_QUESTIONS:
        with st.expander(f"Soru {q['id']}: {q['question']}", expanded=(q["id"] <= 2)):
            choice = st.radio("Seçeneğiniz:", q["options"], index=None, key=f"exam_q_{q['id']}")
            if choice:
                picked_letter = choice.split(")")[0].strip()
                if picked_letter == q["answer"]:
                    st.success(f"✅ Doğru! ({q['answer']}) — {q['explanation']}")
                else:
                    st.error(f"❌ Seçiminiz: {picked_letter}. Doğru Cevap: **{q['answer']}** — {q['explanation']}")
            elif show_all:
                st.info(f"**Doğru Cevap: {q['answer']}** — {q['explanation']}")

    st.divider()
    st.markdown("#### 🎤 15 Dakikalık Ders Sunumu Akış Planı")
    sunum_df = pd.DataFrame([
        {"Süre": "00:00 - 03:00", "Sunucu": "233311006 - Mert Bönceoğlu", "Bölüm": "Bölüm 1", "Anlatılacak Ana Konu": "Problem, araştırma sorusu, açık veri kaynakları, taksonomi ve 100K/1M/5M ölçekleme"},
        {"Süre": "03:00 - 06:00", "Sunucu": "233311026 - Serdar Özen", "Bölüm": "Bölüm 2", "Anlatılacak Ana Konu": "Native PySpark NLP temizleme, özel token kuralları, Top-20 beceriler ve Co-occurrence"},
        {"Süre": "06:00 - 09:00", "Sunucu": "233311032 - Taha Kazım Gölbaşı", "Bölüm": "Bölüm 3", "Anlatılacak Ana Konu": "Spark SQL, Broadcast Join, Window fonksiyonlarıyla yükselen teknolojiler, sektör & şehir analizi"},
        {"Süre": "09:00 - 12:00", "Sunucu": "233311103 - Ele Hashash", "Bölüm": "Bölüm 4", "Anlatılacak Ana Konu": "TF-IDF, Logistic Regression vs Naive Bayes, K-Means/PCA kümeleri ve CANLI DEMO"},
        {"Süre": "12:00 - 15:00", "Sunucu": "233311127 - Mulham Zrık", "Bölüm": "Bölüm 5", "Anlatılacak Ana Konu": "100K-1M-5M ölçek, CSV vs Parquet, Pandas vs PySpark, paralellik ve neden-sonuç yorumları"},
    ])
    st.dataframe(sunum_df, width="stretch", hide_index=True)


SECTION_RENDERERS = [
    render_section_1,
    render_section_2,
    render_section_3,
    render_section_4,
    render_section_5,
    render_section_6,
]


def main() -> None:
    if "active_section" not in st.session_state:
        st.session_state["active_section"] = 0

    data = get_data()
    s1 = data["stage1"]
    s2 = data["stage2"]
    ml = data["ml_metrics"]
    active = st.session_state["active_section"]

    # ==================== SIDEBAR (TIKLANABİLİR MENÜ) ====================
    with st.sidebar:
        st.title("📊 Proje 12")
        st.caption("Büyük Veri Analitiği | Büyük Ölçekli İş İlanları ve Beceri Analizi")
        st.info(
            "**Araştırma Sorusu:**\n\n"
            "*Hangi teknik yetkinliklerin talebi zaman içinde artıyor?*"
        )
        st.markdown("### 🧭 Sunum Bölümleri (Tıklayın)")
        for sec in SECTIONS:
            btn_type = "primary" if active == sec["id"] else "secondary"
            st.button(
                f"{sec['sidebar']}\n{sec['student']}",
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
        st.caption("Teknoloji Yığını: PySpark 4.3 · Spark SQL · Spark MLlib · Apache Parquet · Streamlit · Plotly")

    # ==================== HEADER & KPI ====================
    st.title("🚀 Proje 12: Büyük Ölçekli İş İlanları ve Beceri Analizi")
    st.markdown(
        "Çok yıllı gerçek açık kaynak iş ilanı veri setlerinin **Apache Spark (PySpark)** üzerinde "
        "**100 bin, 1 milyon ve 5 milyon** kayda ölçeklenerek dağıtık NLP, Spark SQL/Window trend analitiği, "
        "Spark MLlib sınıflandırma/kümeleme ve depolama/paralellik performans deneyleriyle incelenmesi."
    )

    c1, c2, c3, c4 = st.columns(4)
    total_5m = s1.get("scale_counts", {}).get("5m", 5_000_000)
    seed_cnt = s1.get("seed_corpus_rows", 0)
    top_lr = ml.get("models_comparison", [{}])[0] if ml else {}
    with c1:
        st.markdown(kpi_html("İşlenen Maks. Veri Hacmi", f"{total_5m:,}".replace(",", "."), "100K · 1M · 5M Ölçekleri"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_html("Gerçek Çekirdek Havuzu", f"{seed_cnt:,}".replace(",", "."), "2023–2026 Çok Yıllı Açık Veri"), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_html("Beceri Taksonomisi", f"{s2.get('taxonomy_skill_count', 83)} Teknik Beceri", f"Kapsama: %{s2.get('skill_coverage_pct', 0)}"), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_html("MLlib Sınıflandırma F1", f"%{top_lr.get('f1', 0)*100:.1f}" if top_lr else "-", "1M Eğitim/Test · 5M Çıkarım"), unsafe_allow_html=True)

    # ==================== ÜST BÖLÜM SEÇİM ÇUBUĞU ====================
    nav_cols = st.columns([1, 1, 1, 1, 1, 1, 0.9])
    for i, sec in enumerate(SECTIONS):
        nav_cols[i].button(
            sec["short"],
            key=f"top_nav_{sec['id']}",
            type="primary" if active == sec["id"] else "secondary",
            width="stretch",
            on_click=set_section,
            args=(sec["id"],),
        )
    nav_cols[6].button(
        "📜 Tümü",
        key="top_nav_all",
        type="primary" if active == "all" else "secondary",
        width="stretch",
        on_click=set_section,
        args=("all",),
    )
    st.divider()

    # ==================== İÇERİK ALANI ====================
    if active == "all":
        st.info("📜 **Tüm Bölümler Modu Açık:** Aşağı kaydırarak projenin 6 bölümünün tamamını kesintisiz inceleyebilirsiniz.")
        for idx, renderer in enumerate(SECTION_RENDERERS):
            renderer(data)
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


if __name__ == "__main__":
    main()
