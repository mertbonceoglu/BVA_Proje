# Mimari Şema ve Veri Akış Tasarımı — Proje 12

**Proje Adı:** Büyük Ölçekli İş İlanları ve Beceri Analizi  
**Araştırma Sorusu:** *Hangi teknik yetkinliklerin talebi zaman içinde artıyor?*

---

## 1. Uçtan Uca Sistem Mimarisi (Mermaid Diyagramı)

```mermaid
flowchart TB
    subgraph S1["Aşama 1: Veri Mühendisliği & Ölçekleme (233311006 - Mert Bönceoğlu)"]
        D1["LinkedIn Job Postings 2023 (Parquet)"]
        D2["LinkedIn Job Listings 2024 (Parquet)"]
        D3["NA Tech Jobs & Companies 2025-2026 (Parquet + YAML)"]
        D1 & D2 & D3 --> F1["Teknik İlan Filtreleme + Tek Satır Normalizasyonu + 6 Rol Taksonomisi"]
        F1 --> S_Seed["Temiz Çekirdek Havuz (Seed Corpus) + company_sectors Boyut Tablosu"]
        S_Seed --> SC["PySpark Dağıtık Ölçekleme (2023-Q1 .. 2026-Q2)"]
        SC --> O100["100 Bin Kayıt (CSV & Parquet)"]
        SC --> O1M["1 Milyon Kayıt (CSV & Parquet)"]
        SC --> O5M["5 Milyon Kayıt (CSV, Parquet & Year-Partitioned Parquet)"]
    end

    subgraph S2["Aşama 2: Dağıtık NLP & Beceri Çıkarımı (233311026 - Serdar Özen)"]
        O5M --> N1["Native JVM Ön-Normalizasyon (C++ -> cpp_lang, C# -> csharp_lang, .NET -> dotnet_fw, Go/R Bağlam Kontrolü)"]
        N1 --> N2["F.regexp_extract_all ile 80 Teknik Beceri Çıkarımı"]
        N2 --> N3["jobs_5m_enriched.parquet + LATERAL VIEW posexplode Co-occurrence"]
    end

    subgraph S3["Aşama 3: Spark SQL, Join & Window Analitiği (233311032 - Taha Kazım Gölbaşı)"]
        N3 --> J1["Spark Broadcast Join (jobs_5m_enriched ⋈ company_sectors ⋈ skills_taxonomy)"]
        J1 --> W1["Window Fonksiyonları: LAG, 3-Çeyrek Hareketli Ortalama, DENSE_RANK"]
        J1 --> A1["Çok Boyutlu Spark SQL Aggregation (Çeyrek, Sektör, Şehir, Çalışma Tipi, Maaş)"]
    end

    subgraph S4["Aşama 4: Spark MLlib Sınıflandırma & Kümeleme (233311103 - Ele Hashash)"]
        N3 --> M1["TF-IDF Boru Hattı (RegexTokenizer -> StopWordsRemover -> CountVectorizer -> IDF -> Normalizer L2)"]
        M1 --> M2["Denetimli: Multinomial Logistic Regression vs Naive Bayes (800K Eğitim / 200K Test + 5M Çıkarım)"]
        M1 --> M3["Denetimsiz: K-Means (k=5,6,8) & Bisecting K-Means + Silhouette + PCA 2B"]
        M2 & M3 --> M4["Canlı Tahmin Ağırlıkları (live_predictor.json)"]
    end

    subgraph S5["Aşama 5: Performans Deneyleri & Web Sunum (233311127 - Mulham Zrık)"]
        O100 & O1M & O5M --> B1["Ölçek (100K/1M/5M) · Format (CSV/Parquet/Partitioned) · Paralellik (local[1..16]) · Pandas vs PySpark · Broadcast vs SortMerge"]
        W1 & A1 & M2 & M3 & M4 & B1 --> UI["Streamlit + Plotly İnteraktif Türkçe Web Dashboard (6 Sekme)"]
    end
```

---

## 2. Veri Akışı ve Katman Sorumlulukları

1. **Veri Katmanı (`data/raw/` ve `data/scaled/`):**
   - Ham veriler HuggingFace üzerinden açık kaynak Parquet/YAML dosyaları olarak alınır.
   - Ölçeklenmiş veriler **100K**, **1M** ve **5M** kayıt olmak üzere hem satır bazlı **CSV** hem de sütun bazlı **Parquet (Snappy)** + **Year-Partitioned Parquet** formatlarında tutulur.
2. **Dağıtık İşleme Motoru (`Apache Spark 4.3.0 / PySpark`):**
   - `local[*]` modunda 16 mantıksal iş parçacığı, Arrow bellek içi dönüşümü ve `BroadcastHashJoin` optimizasyonuyla çalışır.
   - `stage2` aşamasında Python UDF kullanılmadan tamamen JVM içi Catalyst ifadeleriyle metin temizleme ve beceri çıkarımı yapılır.
3. **Analitik ve Öğrenme Katmanı (`artifacts/analytics/`, `artifacts/ml/`, `artifacts/benchmarks/`):**
   - Dashboard'un sunum sırasında saniyeler içinde açılabilmesi için tüm Spark analiz sonuçları, MLlib metrikleri, canlı tahmin ağırlıkları ve benchmark ölçümleri hafif özet artefaktları olarak dışa aktarılır.
4. **Sunum ve Karar Destek Katmanı (`app.py`):**
   - 5 grup üyesinin her birinin kendi teknik modülünü canlı grafikler, filtreler ve canlı ML demo aracı üzerinden sunabileceği 6 sekmeli web arayüzüdür.
