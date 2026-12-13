# Proje 12 — Sistem Mimari Şeması

**Ders:** Büyük Veri Analitiği  
**Proje:** Büyük Ölçekli İş İlanları ve Beceri Analizi  
**Araştırma Sorusu:** *"Hangi teknik yetkinliklerin talebi zaman içinde artıyor?"*

---

## 1. Uçtan Uca PySpark Büyük Veri Boru Hattı (5 Aşama)

```mermaid
flowchart TD
    RAW["Açık Kaynak Veri Setleri (HuggingFace): LinkedIn 2023 · LinkedIn 2024 · NA Tech 2025-2026 · companies.yaml"]
    S1["Aşama 1: Veri Mühendisliği — 233311006 Mert Bönceoğlu (src/stage1_data_engineering.py)"]
    SCALED["Ölçeklenmiş Veri Havuzu: 100K · 1M · 5M (CSV, Parquet Snappy, Year-Partitioned Parquet) + company_sectors"]
    S2["Aşama 2: Dağıtık JVM NLP — 233311026 Serdar Özen (src/stage2_nlp_skill_extraction.py)"]
    ENRICHED["5M Zenginleştirilmiş Parquet (clean_text + 83 Teknik Beceri) + LATERAL VIEW posexplode Co-occurrence"]
    S3["Aşama 3: Spark SQL, Broadcast Join & Window — 233311032 Taha Kazım Gölbaşı (src/stage3_spark_analytics.py)"]
    S4["Aşama 4: Spark MLlib — 223311127 Ele Hashash (src/stage4_mllib_models.py)"]
    S5["Aşama 5: Performans Deneyleri — 233311103 Mulham Zrık (src/stage5_benchmarks.py)"]
    ART["Ön-Hesaplanmış Çıktılar (artifacts/: analytics/*.parquet/json, ml/*.json/parquet, benchmarks/*.json/csv)"]
    APP["Projeksiyon Uyumlu Web Sunum Arayüzü — Streamlit + Plotly (app.py)"]

    RAW --> S1
    S1 --> SCALED
    SCALED --> S2
    S2 --> ENRICHED
    ENRICHED --> S3
    ENRICHED --> S4
    SCALED --> S5
    ENRICHED --> S5
    S3 --> ART
    S4 --> ART
    S5 --> ART
    ART --> APP
```

---

## 2. Veri Şeması ve Depolama Katmanı

| Katman | Dosya / Klasör | Biçim | Kapsam / Boyut |
| :--- | :--- | :--- | :--- |
| **Ham Veri** | `data/raw/` | Parquet & YAML | 169.429 ham ilan → **34.588** çekirdek teknik ilan (`seed_corpus`), **6.871** şirket |
| **Ölçeklenmiş Veri** | `data/scaled/jobs_{100k,1m,5m}.{csv,parquet}` & `jobs_5m_partitioned.parquet` | CSV & Parquet (Snappy) | 5M CSV: **4.599,3 MB** \| 5M Parquet: **2.245,7 MB** \| 5M Year-Partitioned: **2.162,7 MB** |
| **Boyut Tabloları** | `data/scaled/company_sectors.parquet`, `skills_taxonomy.parquet` | Parquet | 6.871 şirket (8 sektör) ve 83 teknik beceri (8 kategori) |
| **Analitik & ML Çıktıları** | `artifacts/analytics/`, `artifacts/ml/`, `artifacts/benchmarks/` | Parquet, JSON, CSV | Trendler, yıllık sıralamalar, şehir/sektör/deneyim özetleri, LR/NB metrikleri, K-Means/PCA, `live_predictor.json`, benchmark sonuçları |

---

## 3. Ekip Modül Sorumlulukları

| Öğrenci No | Adı Soyadı | Modül / Dosya | Temel İşlev |
| :--- | :--- | :--- | :--- |
| **233311006** | **Mert Bönceoğlu** | [`src/stage1_data_engineering.py`](../src/stage1_data_engineering.py) | 3 çok yıllı veri setini birleştirme, 6 meslek taksonomisi, tek-satır CSV temizliği ve `100K/1M/5M` ölçekleme |
| **233311026** | **Serdar Özen** | [`src/stage2_nlp_skill_extraction.py`](../src/stage2_nlp_skill_extraction.py) | Python UDF olmadan Native JVM `split + array_intersect` + sembol/bağlam kurallarıyla 83 beceri çıkarımı ve co-occurrence |
| **233311032** | **Taha Kazım Gölbaşı** | [`src/stage3_spark_analytics.py`](../src/stage3_spark_analytics.py) | `BroadcastHashJoin`, `demand_share_pct` normalizasyonu, `LAG`, 3-çeyrek hareketli ortalama ve `DENSE_RANK` analitiği |
| **223311127** | **Ele Hashash** | [`src/stage4_mllib_models.py`](../src/stage4_mllib_models.py) | TF-IDF + L2 normalizasyonu, Logistic Regression vs Naive Bayes, 5M batch çıkarım, K-Means (`k=6`), PCA ve `live_predictor.json` |
| **233311103** | **Mulham Zrık** | [`src/stage5_benchmarks.py`](../src/stage5_benchmarks.py) & [`app.py`](../app.py) | 5 nicel büyük veri performans deneyi ve 5 bölümlü projeksiyon uyumlu Streamlit + Plotly web sunum arayüzü |
