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
| **233311103** | **Ele Hashash** | Öğrenci 4 | [`src/stage4_mllib_models.py`](src/stage4_mllib_models.py) | Spark MLlib ile TF-IDF + L2 normalizasyon boru hattı, Multinomial Logistic Regression (%91.99 doğruluk) vs Naive Bayes (%77.45) sınıflandırma, 5M batch çıkarım, K-Means/PCA kümeleme ve canlı demo modeli |
| **233311127** | **Mulham Zrık** | Öğrenci 5 | [`src/stage5_benchmarks.py`](src/stage5_benchmarks.py) & [`app.py`](app.py) | 100K/1M/5M ölçek, CSV vs Parquet vs Partitioned Parquet, `local[1..16]` paralellik, Pandas vs PySpark, BroadcastHashJoin vs SortMergeJoin deneyleri ve 5 sekmeli projeksiyon uyumlu Streamlit + Plotly Web Dashboard |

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

## 4. Kurulum ve Çalıştırma

### Ön Koşullar (Otomatik Taşınabilir Kurulum)
1. Sanal ortamı oluşturup bağımlılıkları kurun:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. Taşınabilir OpenJDK 17 ve Windows Hadoop (`winutils.exe`, `hadoop.dll`) bileşenlerini indirin:
   ```powershell
   .\.venv\Scripts\python.exe -m src.setup_runtime
   ```

### Web Dashboard'u Başlatma (Sunum İçin)
Hazır hesaplanmış özet artefaktları (`artifacts/`) doğrudan depoda bulunduğu için sunumda dashboard'u tek tıkla başlatabilirsiniz:
- Çift tıklayın: **`baslat_dashboard.bat`**
- Veya komut satırından:
  ```powershell
  .\.venv\Scripts\streamlit.exe run app.py --server.port 8501 --browser.gatherUsageStats false
  ```

### Tüm 5M PySpark Boru Hattını Sıfırdan Çalıştırma
```powershell
.\.venv\Scripts\python.exe run_pipeline.py
```

---

## 5. Klasör Yapısı ve Teslimat Dosyaları

- **Sunum Web Uygulaması:** [`app.py`](app.py) / [`baslat_dashboard.bat`](baslat_dashboard.bat)
- **Veri & PySpark Modülleri:** [`src/`](src/) (`stage1..stage5`, `setup_runtime.py`, `export_exam_docx.py`)
- **Teslim Belgeleri (`Teslim_Belgeleri/`):**
  - Mimari Şema: [`Teslim_Belgeleri/MIMARI_SEMA.md`](Teslim_Belgeleri/MIMARI_SEMA.md)
  - Kısa Teknik Rapor: [`Teslim_Belgeleri/TEKNIK_RAPOR.md`](Teslim_Belgeleri/TEKNIK_RAPOR.md)
  - 10 Sınav Sorusu (Word): [`Teslim_Belgeleri/Proje12_10_Sinav_Sorusu.docx`](Teslim_Belgeleri/Proje12_10_Sinav_Sorusu.docx)
- **Ekip Sunum & Konu Anlatım Rehberleri:** [`Sunum_ve_Anlatim_Rehberleri/`](Sunum_ve_Anlatim_Rehberleri/00_Genel_Konu_Anlatimi_Herkes_Okusun.md)
- **Jupyter Notebook:** [`notebooks/Proje12_Is_Ilanlari_ve_Beceri_Analizi.ipynb`](notebooks/Proje12_Is_Ilanlari_ve_Beceri_Analizi.ipynb)
