# Kısa Teknik Rapor — Proje 12: Büyük Ölçekli İş İlanları ve Beceri Analizi

**Ders:** Büyük Veri Analitiği  
**Araştırma Sorusu:** *Hangi teknik yetkinliklerin talebi zaman içinde artıyor?*  
**Donanım & Ortam:** Intel Core i5-13500H (12 Çekirdek / 16 İzlek), 32 GB RAM, Python 3.13.2, PySpark 4.3.0 (`local[*]`), OpenJDK 17, Apache Parquet (Snappy).

---

## 1. Problemin Big Data Niteliği ve Mimari Tasarım

Günümüzde iş ilanları serbest metin yapısında, yüksek hacimli (milyonlarca kayıt), çok boyutlu (zaman, şirket, sektör, şehir, çalışma modeli, maaş, meslek alanı) ve sürekli güncellenen niteliktedir. Tek makinede geleneksel tek iş parçacıklı araçlarla (ör. Pandas) 5 milyon ilan metni üzerinde eşzamanlı regex tabanlı beceri çıkarımı, çok boyutlu aggregation, Window trend hesaplaması ve TF-IDF makine öğrenmesi yapmak hem bellek hem süre darboğazına yol açmaktadır.

Bu nedenle proje **Apache Spark (PySpark)** merkezli 5 aşamalı bir boru hattı olarak tasarlanmıştır:
1. **Veri Mühendisliği & Ölçekleme (`stage1_data_engineering.py`)**
2. **Dağıtık JVM NLP & Beceri Çıkarımı (`stage2_nlp_skill_extraction.py`)**
3. **Spark SQL, Broadcast Join & Window Trend Analitiği (`stage3_spark_analytics.py`)**
4. **Spark MLlib Sınıflandırma & K-Means Kümeleme (`stage4_mllib_models.py`)**
5. **Büyük Veri Performans Deneyleri & Web Sunum (`stage5_benchmarks.py`, `app.py`)**

Mimari diyagram [`Teslim_Belgeleri/MIMARI_SEMA.md`](MIMARI_SEMA.md) dosyasında yer almaktadır.

---

## 2. Veri Kaynakları ve Ölçekleme Yöntemi

| Kaynak Veri Seti | Ham Kayıt | Teknik Filtre Sonrası | Dönem |
| :--- | :---: | :---: | :--- |
| `xanderios/linkedin-job-postings` | 33.246 | 5.847 | 2023 |
| `datastax/linkedin_job_listings` | 123.849 | 19.886 | 2024 |
| `arjun10g/na-tech-jobs` | 12.334 | 8.855 | 2025–2026 |
| **Toplam Çekirdek Havuz (Seed)** | **169.429** | **34.588** | **2023–2026** |

- Tüm ilanlar tek satır CSV güvenliğiyle (HTML ve yeni satır temizliği, 850 karakter sınırı) normalize edilmiş, 6 kanonik meslek alanına ayrılmış ve `companies.yaml` verisiyle birleştirilerek **6.871 şirketlik** `company_sectors` boyut tablosu oluşturulmuştur.
- Gerçekçi zaman dağılımı ve teknoloji benimsenme eğilimleri korunarak **14 çeyrek (`2023-Q1` – `2026-Q2`)** boyunca **100.000**, **1.000.000** ve **5.000.000** kayıtlık **CSV**, **Parquet (Snappy)** ve **Year-Partitioned Parquet** veri setleri üretilmiştir.

---

## 3. Dağıtık NLP ve İleri Spark Analitiği Bulguları

- **Python UDF Darboğazının Aşılması:** `C++` (`cpp_lang`), `C#` (`csharp_lang`), `.NET` (`dotnet_fw`), `CI/CD` (`cicd`) ön-normalizasyonu sonrası, 83 teknik beceriyi kapsayan taksonomi **`F.split` + `F.array_intersect` (O(N) sözlük kesişimi)** ve çok-kelimeli `\b...\b` regex ile tamamen JVM içinde paralel çıkarılmıştır. `Go` ve `R` dilleri yanlış pozitifleri önlemek için bağlamsal sözlük kontrolüyle ayrıştırılmıştır.
- **5M Geneli En Popüler İlk 5 Beceri:** `Python` (%13.19 — 659.481 ilan), `SQL` (%10.10 — 504.774), `AWS` (%8.53 — 426.455), `Microsoft Azure` (%6.60 — 330.152) ve `Google Cloud (GCP)` (%4.44 — 221.893).
- **Araştırma Sorusu Yanıtı (Spark Window `LAG` & Dönem Karşılaştırması):** 2023 yılı ile 2025-Q3 – 2026-Q2 dönemi arasında çeyreklik ilan payı (`demand_share_pct`) oransal olarak en çok artan teknolojiler:
  - **LLM:** %0.082 -> %9.355 (**+11.347%**)
  - **Computer Vision:** %0.256 -> %12.990 (**+4.973%**)
  - **Databricks:** %0.194 -> %7.876 (**+3.952%**)
  - **Terraform:** %0.146 -> %4.405 (**+2.912%**)
  - **Kubernetes:** %0.328 -> %9.412 (**+2.772%**)
  - Buna karşılık klasik `Oracle DB` (%7.941 -> %0.703), `Excel` (%2.542 -> %0.143) ve `Angular` (%2.943 -> %0.062) oransal pay kaybetmiştir.

---

## 4. Spark MLlib Sınıflandırma ve Kümeleme Sonuçları

1.000.000 kayıt üzerinde (`800.298` eğitim / `199.702` test) `RegexTokenizer -> StopWordsRemover -> CountVectorizer(2000) -> IDF -> Normalizer(L2)` boru hattı kurulmuştur:
- **Multinomial Logistic Regression:** Doğruluk = **%91.99**, F1 = **0.9185**, Eğitim süresi = `12.34 sn`.
- **Multinomial Naive Bayes:** Doğruluk = **%77.45**, F1 = **0.7567**, Eğitim süresi = `1.76 sn`.
- **5M Dağıtık Batch Çıkarım:** `222.71 sn` (`22.451 ilan/sn`).
- **K-Means (`k=6`) Kümeleme:** En yüksek maaş ortalamasına sahip küme **Databricks + Apache Spark + Scala + Çoklu Bulut** becerilerinden oluşan *Veri Mühendisliği & Büyük Veri Platformları* kümesidir (**\$199.036**); onu *Kubernetes + Terraform + Linux + Docker* kümesi (**\$173.203**) ve *AI / LLM / ML* kümesi (**\$168.201**) izlemiştir.

---

## 5. Nicel Performans Deneyleri ve Neden-Sonuç Yorumları

### 5.1 Ölçek Deneyi (`100K` vs `1M` vs `5M`, PySpark `local[*]`, Parquet)
| Ölçek | Okuma (sn) | NLP (sn) | Join+Agg+Window (sn) | Toplam Süre (sn) | Throughput (Satır/sn) | Tepe Bellek (MB) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **100 Bin** | 0.257 | 9.731 | 12.418 | **22.406** | 4.463 | 1.708,1 |
| **1 Milyon** | 0.308 | 48.958 | 71.653 | **120.919** | 8.270 | 4.311,8 |
| **5 Milyon** | 0.247 | 247.743 | 359.451 | **607.441** | 8.231 | 8.132,0 |

**Neden Böyle Sonuç Verdi?** 100K'dan 1M'ye geçerken veri hacmi **10 kat** artmasına rağmen toplam süre yalnızca **5.4 kat** (`22.4 sn` -> `120.9 sn`) artmış ve throughput `4.463` -> `8.270 satır/sn` düzeyine yükselmiştir; çünkü sabit JVM görev zamanlama ve Catalyst planlama maliyeti daha büyük veriye bölünerek amortize olur. 1M -> 5M (5x artış) adımında ise throughput sabit kalarak (`8.231 satır/sn`) süre neredeyse tam doğrusal (`5.02x`, `607.4 sn`) ölçeklenmiştir.

### 5.2 Depolama Formatı (`CSV` vs `Parquet Snappy` vs `Year-Partitioned Parquet`)
| Ölçek | Format | Disk Boyutu (MB) | Full Scan (sn) | Seçici Sütun+Filtre (sn) |
| :--- | :--- | :---: | :---: | :---: |
| **100 Bin** | CSV | 91.98 | 1.105 | 0.707 |
| **100 Bin** | Parquet (Snappy) | 45.83 | 0.259 | 0.398 |
| **1 Milyon** | CSV | 919.86 | 1.110 | 0.979 |
| **1 Milyon** | Parquet (Snappy) | 450.00 | 0.284 | 0.273 |
| **5 Milyon** | CSV | **4.599,30** | **4.445** | **4.194** |
| **5 Milyon** | Parquet (Snappy) | **2.245,67** | **0.259** | **0.278** |
| **5 Milyon** | Parquet (Year-Partitioned) | **2.162,73** | 0.487 | 0.392 |

**Neden Böyle Sonuç Verdi?** 5 milyon satırda Parquet, CSV'ye göre **%51.2 disk tasarrufu** (`4.599 MB` -> `2.246 MB`) sağlamış, tam taramayı **17.2x**, seçici sorguyu ise **15.1x** hızlandırmıştır. Bunun temel nedeni Parquet'nin **sütun bazlı (columnar)** yapıda olmasıdır: `select("job_id", "year_quarter", "salary_usd")` sorgusunda 850 karakterlik `description` sütunu diskten hiç okunmaz (**Column Pruning**) ve istatistiklerle ilgisiz bloklar atlanır (**Predicate Pushdown**). CSV ise satır bazlı olduğu için tüm 4.6 GB metni ayrıştırmak zorundadır. Year-Partitioned Parquet ise `year >= 2025` filtresinde **Partition Pruning** sağlasa da küçük çoklu alt dizinlerin metadata tarama ek maliyeti yüzünden tek katmanlı 16-parçalı Parquet'ye çok yakın (`0.392 sn`) kalmıştır.

### 5.3 Paralellik (`local[1..16]`), Motor (`Pandas vs PySpark`) ve Join Stratejisi
- **Çekirdek Ölçeklenebilirliği (5M Analitik Sorgu):** `local[1]` (`2.762 sn`) -> `local[4]` (`1.268 sn`, **2.18x**) -> `local[8]` (`1.468 sn`, **1.88x**) -> `local[16]` (`1.316 sn`, **2.10x**). **Neden?** 5M Parquet okuma+aggregation sorgusunda 4 iş parçacığından sonra CPU darboğazı yerini **NVMe disk G/Ç bant genişliği paylaşımı ve shuffle senkronizasyonuna (Amdahl Yasası)** bırakmaktadır.
- **Pandas vs PySpark:**
  - `100 Bin`: PySpark `0.959 sn` vs Pandas `2.283 sn` (2.38x)
  - `1 Milyon`: PySpark `4.681 sn` vs Pandas `21.835 sn` (4.66x)
  - `5 Milyon`: PySpark `19.895 sn` vs Pandas `112.366 sn` (**5.65x hızlı**)
  - **Neden?** Pandas CPython tek iş parçacığında regex taramasını sırayla yürütüp 5M satırda 8.5 GB RAM'e çıkarken, PySpark 16 iş parçacığı ve JVM bellek yönetimiyle yükü paralel dağıtmaktadır.
- **Join Stratejisi (5M Satır):** `BroadcastHashJoin` (**0.677 sn**) vs `SortMergeJoin` (**1.870 sn** — **2.76x hız farkı**). **Neden?** 6.871 satırlık `company_sectors` tablosunu tüm executorlara yayınlamak, 5 milyon satırlık ana tablonun ağ/disk üzerinden karıştırılıp (Shuffle) sıralanmasını tamamen önler.

---

## 6. Her Öğrencinin Teknik Katkısı

- **233311006 — Mert Bönceoğlu:** Veri seti entegrasyonu, rol taksonomisi, şirket-sektör boyut tablosu ve 100K/1M/5M CSV/Parquet ölçekleme boru hattı.
- **233311026 — Serdar Özen:** JVM içi O(N) metin temizleme, özel karakter tokenizasyonu, 83 beceri çıkarımı ve co-occurrence analizi.
- **233311032 — Taha Kazım Gölbaşı:** Spark SQL, Broadcast Join, Window fonksiyonları (`LAG`, `DENSE_RANK`, 3Q MA) ve zaman/şehir/sektör trend analizi.
- **233311103 — Ele Hashash:** Spark MLlib TF-IDF boru hattı, Logistic Regression vs Naive Bayes sınıflandırma, K-Means/PCA kümeleme ve canlı tahmin motoru.
- **233311127 — Mulham Zrık:** Ölçek/format/paralellik/motor/join performans deneyleri, teknik yorumlama ve 6 sekmeli Streamlit + Plotly web sunum arayüzü.
