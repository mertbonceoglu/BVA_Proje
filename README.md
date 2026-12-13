# Proje 12: Büyük Ölçekli İş İlanları ve Beceri Analizi

**Ders:** Büyük Veri Analitiği  
**Araştırma Sorusu:** *Hangi teknik yetkinliklerin talebi zaman içinde artıyor?*  
**Web Sunum Arayüzü:** Streamlit + Plotly İnteraktif Dashboard (`app.py` / `baslat_dashboard.bat`)

---

## 1. Ekip Üyeleri ve Modül Bazlı Teknik Katkılar

> Tüm ekip üyeleri boru hattının tamamına hakim olmak üzere uçtan uca ortak mimaride çalışmış; dersteki sunum ve teknik derinlik odağı aşağıdaki 5 modüle ayrılmıştır:

| Öğrenci No | Adı Soyadı | Sunum Odağı | Sorumlu Olduğu Modül | Teknik Katkı Özeti |
| :--- | :--- | :--- | :--- | :--- |
| **233311006** | **Mert Bönceoğlu** | Öğrenci 1 | [`src/stage1_data_engineering.py`](src/stage1_data_engineering.py) | 3 çok yıllı açık kaynak veri setini birleştirme, 6 meslek taksonomisi sınıflandırması, `company_sectors` boyut tablosu ve PySpark ile 100K / 1M / 5M CSV & Parquet & Year-Partitioned Parquet ölçekleme |
| **233311026** | **Serdar Özen** | Öğrenci 2 | [`src/stage2_nlp_skill_extraction.py`](src/stage2_nlp_skill_extraction.py) | Python UDF darboğazı olmadan Native JVM `split + array_intersect` + çok-kelimeli ifade eşleştirmesiyle 5M ilandan 83 teknik beceri çıkarımı ve `LATERAL VIEW posexplode` co-occurrence analizi |
| **233311032** | **Taha Kazım Gölbaşı** | Öğrenci 3 | [`src/stage3_spark_analytics.py`](src/stage3_spark_analytics.py) | Spark SQL, Broadcast Join (`company_sectors` ve `skills_taxonomy`) ve Window (`LAG`, 3-çeyrek hareketli ortalama, `DENSE_RANK`) fonksiyonlarıyla zaman/şehir/sektör/maaş analitiği |
| **223311127** | **Ele Hashash** | Öğrenci 4 | [`src/stage4_mllib_models.py`](src/stage4_mllib_models.py) | Spark MLlib ile TF-IDF + L2 normalizasyon boru hattı, Multinomial Logistic Regression (%91.99 doğruluk) vs Naive Bayes (%77.45) sınıflandırma, 5M batch çıkarım, K-Means/PCA kümeleme ve canlı demo modeli |
| **233311103** | **Mulham Zrık** | Öğrenci 5 | [`src/stage5_benchmarks.py`](src/stage5_benchmarks.py) & [`app.py`](app.py) | 100K/1M/5M ölçek, CSV vs Parquet vs Partitioned Parquet, `local[1..16]` paralellik, Pandas vs PySpark, BroadcastHashJoin vs SortMergeJoin deneyleri ve 5 sekmeli projeksiyon uyumlu Streamlit + Plotly Web Dashboard |

---

## 2. Açık Kaynak Veri Kaynakları (2023 – 2026)

1. **LinkedIn Job Postings (2023):** `xanderios/linkedin-job-postings` (33.246 ham kayıt -> 5.847 teknik ilan)
2. **LinkedIn Job Listings (2024):** `datastax/linkedin_job_listings` (123.849 ham kayıt -> 19.886 teknik ilan)
3. **NA Tech Jobs Enriched & Companies (2025–2026):** `arjun10g/na-tech-jobs` (12.334 ham kayıt -> 8.855 teknik ilan)

Toplam **34.588** gerçek teknik iş ilanı ve **6.871** benzersiz şirket çekirdek havuzu (`seed_corpus`), 14 çeyreklik zaman sürekliliği (`2023-Q1` – `2026-Q2`) korunarak PySpark ile **100.000**, **1.000.000** ve **5.000.000** kayıt ölçeklerine genişletilmiştir.

---

## 3. Temel Deney ve Analiz Bulguları

- **Zaman Trendi (Araştırma Sorusu Yanıtı):** 2023'ten 2025–2026 dönemine geçerken çeyreklik talep payını oransal olarak en hızlı artıran teknolojiler **LLM** (`%0.082` -> `%9.355`), **Computer Vision** (`%0.256` -> `%12.990`), **Databricks** (`%0.194` -> `%7.876`), **Terraform** (`%0.146` -> `%4.405`) ve **Kubernetes** (`%0.328` -> `%9.412`) olmuştur.
- **Genel Talep (5M Kayıt):** En sık aranan ilk 5 beceri **Python (%13.19)**, **SQL (%10.10)**, **AWS (%8.53)**, **Microsoft Azure (%6.60)** ve **Google Cloud / GCP (%4.44)** olarak ölçülmüştür.
- **MLlib Sınıflandırma & Kümeleme:** 800.298 eğitim / 199.702 test ilanı üzerinde **Multinomial Logistic Regression %91.99 doğruluk (F1 = 0.9185)** elde ederken, K-Means (`k=6`) kümeleri arasında en yüksek ortalama maaş **Databricks + Apache Spark + Scala + Çoklu Bulut** kümesinde (**\$199.036**) gözlenmiştir.
- **CSV vs Parquet (5M Kayıt):** CSV diskte **4.599,3 MB** yer kaplarken Parquet (Snappy) **2.245,67 MB** (%51.2 tasarruf) tutmuş; seçici sütun+filtre sorgusunu **4.194 sn** yerine **0.278 sn**'de (**15.1x hızlı**), tam taramayı ise **4.445 sn** yerine **0.259 sn**'de (**17.2x hızlı**) tamamlamıştır.
- **Pandas vs PySpark (5M Kayıt):** Pandas tek işlemle **112.366 sn** sürerken PySpark (`local[*]`) **19.895 sn** (**5.65x hızlı**) sürmüştür.
- **Join Stratejisi (5M Kayıt):** `BroadcastHashJoin` (**0.677 sn**), `SortMergeJoin` stratejisinden (**1.870 sn**) **2.76x daha hızlı** çalışmıştır.

---

## 4. Sistem Mimarisi (Özet Akış)

Detaylı mimari şema ve veri katmanı tablosu için: [`Teslim_Belgeleri/MIMARI_SEMA.md`](Teslim_Belgeleri/MIMARI_SEMA.md)

```mermaid
flowchart LR
    A["Açık Veri (34.6K)"] --> B["Stage 1: 100K/1M/5M CSV & Parquet"]
    B --> C["Stage 2: Native JVM NLP (83 Beceri)"]
    C --> D["Stage 3: Broadcast Join & Window"]
    C --> E["Stage 4: MLlib (LR/NB/K-Means/PCA)"]
    B --> F["Stage 5: 5M Benchmark Deneyleri"]
    D --> G["Streamlit + Plotly Web Dashboard (app.py)"]
    E --> G
    F --> G
```

---

## 5. Avantajlar, Dezavantajlar ve Sistem Kısıtları

- **Native JVM NLP vs Python UDF:** `split + array_intersect` serileştirme darboğazını kaldırır; ancak karmaşık dilbilgisel olumsuzlama cümlelerini ayrıştırmaz.
- **BroadcastHashJoin vs SortMergeJoin:** Küçük boyut tablolarında Shuffle'ı sıfırlayarak 2.76x hız kazandırır; ancak boyut tablosu büyürse executor belleğinde OOM riski doğurur.
- **Parquet & Bölümleme:** Sütun budama 15–17x hız ve %51.2 disk tasarrufu sağlar; ancak `year >= 2025` sorgusunda 4 yıllık bölümlemenin yarısı tarandığı için küçük alt dosya metadata maliyeti (`0.392 sn` vs `0.278 sn`) gözlenmiştir.
- **850 Karakter Sınırı & Sentetik Ölçekleme:** Paralel tek-satır CSV okuması (`multiLine=False`) için 850 karakter kesimi `%47.69` kapsama üretir; sentetik ölçekleme istatistiksel dağılımı korur ancak çekirdek havuz dışından yeni benzersiz metin çeşitliliği eklemez.

---

## 6. Kurulum ve Çalıştırma

### Depoyu Klonlama
```powershell
git clone https://github.com/mertbonceoglu/BVA_Proje.git
cd BVA_Proje
```

### Hızlı Başlatma (Web Dashboard — Tek Tık)
Hazır hesaplanmış 5M analiz ve model çıktıları (`artifacts/`) doğrudan depoda bulunduğu için sunum arayüzünü ek veri üretmeden başlatabilirsiniz:
- **`baslat_dashboard.bat`** dosyasına çift tıklayın. İlk çalıştırmada `.venv` sanal ortamını ve `requirements.txt` bağımlılıklarını otomatik kurup `http://localhost:8501` adresinde dashboard'u açar.

### Manuel Kurulum (Alternatif)
1. Sanal ortamı oluşturup bağımlılıkları kurun:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. Web Dashboard'u başlatın:
   ```powershell
   .\.venv\Scripts\streamlit.exe run app.py --server.port 8501 --browser.gatherUsageStats false
   ```

### Tüm 5M PySpark Boru Hattını Sıfırdan Çalıştırma
Ham veri indirip 100K / 1M / 5M verilerini, NLP çıkarımını, MLlib modellerini ve benchmark'ları baştan üretmek isterseniz taşınabilir OpenJDK 17 + Windows Hadoop (`winutils.exe`, `hadoop.dll`) kurulumundan sonra pipeline'ı çalıştırın:
```powershell
.\.venv\Scripts\python.exe -m src.setup_runtime
.\.venv\Scripts\python.exe run_pipeline.py
```

---

## 7. Klasör Yapısı

- **Sunum Web Uygulaması:** [`app.py`](app.py) / [`baslat_dashboard.bat`](baslat_dashboard.bat)
- **Mimari Şema & Kısa Teknik Rapor:** [`Teslim_Belgeleri/MIMARI_SEMA.md`](Teslim_Belgeleri/MIMARI_SEMA.md) · [`Teslim_Belgeleri/TEKNIK_RAPOR.md`](Teslim_Belgeleri/TEKNIK_RAPOR.md)
- **Veri & PySpark Modülleri:** [`src/`](src/) (`stage1..stage5`, `setup_runtime.py`)
- **Ekip Sunum & Konu Anlatım Rehberleri:** [`Sunum_ve_Anlatim_Rehberleri/`](Sunum_ve_Anlatim_Rehberleri/00_Genel_Konu_Anlatimi_Herkes_Okusun.md)
- **Jupyter Notebook:** [`notebooks/Proje12_Is_Ilanlari_ve_Beceri_Analizi.ipynb`](notebooks/Proje12_Is_Ilanlari_ve_Beceri_Analizi.ipynb)

---

## 8. Akademik Kaynakça (APA 7)

- Amdahl, G. M. (1967). Validity of the single processor approach to achieving large scale computing capabilities. *Proceedings of the April 18–20, 1967, Spring Joint Computer Conference (AFIPS '67)*, 483–485. https://doi.org/10.1145/1465482.1465560
- Armbrust, M., Xin, R. S., Lian, C., Huai, Y., Liu, D., Bradley, J. K., Meng, X., Kaftan, T., Franklin, M. J., Ghodsi, A., & Zaharia, M. (2015). Spark SQL: Relational data processing in Spark. *Proceedings of the 2015 ACM SIGMOD International Conference on Management of Data*, 1383–1394. https://doi.org/10.1145/2723372.2742797
- Meng, X., Bradley, J., Yavuz, B., Sparks, E., Venkataraman, S., Liu, D., Freeman, J., Tsai, D. B., Amde, M., Owen, S., Xin, D., Xin, R., Franklin, M. J., Zadeh, R., Zaharia, M., & Talwalkar, A. (2016). MLlib: Machine learning in Apache Spark. *Journal of Machine Learning Research*, 17(34), 1–7. https://jmlr.org/papers/v17/15-237.html
- Zaharia, M., Xin, R. S., Wendell, P., Das, T., Armbrust, M., Dave, A., Meng, X., Rosen, J., Venkataraman, S., Franklin, M. J., Ghodsi, A., Gonzalez, J., Shenker, S., & Stoica, I. (2016). Apache Spark: A unified engine for big data processing. *Communications of the ACM*, 59(11), 56–65. https://doi.org/10.1145/2934664
- Apache Software Foundation. (2025). *Apache Spark SQL, DataFrames and Datasets Guide & MLlib Documentation*. https://spark.apache.org/docs/latest/
- Apache Software Foundation. (2025). *Apache Parquet Documentation: Columnar Storage Format*. https://parquet.apache.org/docs/
- Arjun10g. (2025). *NA Tech Jobs Enriched & Companies Dataset* [Veri seti]. HuggingFace. https://huggingface.co/datasets/arjun10g/na-tech-jobs
- DataStax. (2024). *LinkedIn Job Listings Dataset* [Veri seti]. HuggingFace. https://huggingface.co/datasets/datastax/linkedin_job_listings
- Xanderios. (2023). *LinkedIn Job Postings Dataset* [Veri seti]. HuggingFace. https://huggingface.co/datasets/xanderios/linkedin-job-postings
