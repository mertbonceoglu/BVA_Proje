# Proje 12 — Kısa Teknik Rapor

**Ders:** Büyük Veri Analitiği  
**Proje Başlığı:** Büyük Ölçekli İş İlanları ve Beceri Analizi  
**Araştırma Sorusu:** *Hangi teknik yetkinliklerin talebi zaman içinde artıyor?*  
**Sunum Arayüzü:** Streamlit + Plotly İnteraktif Web Dashboard ([`app.py`](../app.py))

---

## 1. Problem Tanımı ve Araştırma Sorusu

Yazılım, veri ve bulut bilişim ekosisteminde işverenlerin talep ettiği teknik yetkinlikler hızla değişmektedir. Bu projede milyonlarca iş ilanı metni üzerinde **dağıtık doğal dil işleme (NLP)**, **ilişkisel büyük veri analitiği (Spark SQL & Window)** ve **ölçeklenebilir makine öğrenmesi (Spark MLlib)** uygulanarak *"Hangi teknik yetkinliklerin talebi zaman içinde artıyor?"* sorusu nicel olarak yanıtlanmıştır.

---

## 2. Ekip Üyeleri ve Teknik Katkı Dağılımı

| Öğrenci No | Adı Soyadı | Rol | Modül | Teknik Katkı Özeti |
| :--- | :--- | :--- | :--- | :--- |
| **233311006** | **Mert Bönceoğlu** | Öğrenci 1 | [`src/stage1_data_engineering.py`](../src/stage1_data_engineering.py) | 3 açık kaynak veri setini birleştirme, 6 meslek grubu taksonomisi, `company_sectors` boyut tablosu, `100K / 1M / 5M` CSV & Parquet & Year-Partitioned Parquet ölçekleme |
| **233311026** | **Serdar Özen** | Öğrenci 2 | [`src/stage2_nlp_skill_extraction.py`](../src/stage2_nlp_skill_extraction.py) | Native Spark JVM `split + array_intersect` + çok-kelimeli eşleştirme ile 83 teknik beceri çıkarımı ve `LATERAL VIEW posexplode` co-occurrence analizi |
| **233311032** | **Taha Kazım Gölbaşı** | Öğrenci 3 | [`src/stage3_spark_analytics.py`](../src/stage3_spark_analytics.py) | Spark SQL, `BroadcastHashJoin`, `demand_share_pct` normalizasyonu, `LAG`, 3-çeyrek hareketli ortalama ve `DENSE_RANK` analitiği |
| **223311127** | **Ele Hashash** | Öğrenci 4 | [`src/stage4_mllib_models.py`](../src/stage4_mllib_models.py) | Spark MLlib TF-IDF + L2 normalizasyon boru hattı, Logistic Regression (%91.99) vs Naive Bayes (%77.45), 5M batch çıkarım, K-Means (`k=6`), PCA ve canlı tahmin ağırlıkları |
| **233311103** | **Mulham Zrık** | Öğrenci 5 | [`src/stage5_benchmarks.py`](../src/stage5_benchmarks.py) & [`app.py`](../app.py) | 5 büyük veri performans deneyi (`100K/1M/5M`, CSV vs Parquet, Pandas vs PySpark, `local[1..16]`, Join stratejileri) ve Streamlit + Plotly Web Dashboard |

---

## 3. Veri Kaynakları ve Ölçekleme Metodolojisi

- **Açık Kaynak Çekirdek Havuz (`seed_corpus`):**
  1. `xanderios/linkedin-job-postings` (2023): 33.246 ham kayıt → **5.847** teknik ilan
  2. `datastax/linkedin_job_listings` (2024): 123.849 ham kayıt → **19.886** teknik ilan
  3. `arjun10g/na-tech-jobs` (2025–2026) + `companies.yaml`: 12.334 ham kayıt → **8.855** teknik ilan
- **Toplam Çekirdek:** **34.588** gerçek teknik iş ilanı ve **6.871** benzersiz şirket (`company_sectors` boyut tablosu).
- **Ölçekleme ve Zaman Sürekliliği:** Çekirdek havuz, `2023-Q1` – `2026-Q2` arası **14 çeyrek** boyunca zaman/beceri dağılımı korunarak PySpark DAG üzerinde **100.000**, **1.000.000** ve **5.000.000** satıra ölçeklenmiştir. Tüm metin alanları `multiLine=False` paralel CSV okuması için HTML/yeni satır temizliğiyle tek satır (maks. 850 karakter) haline getirilmiştir.

---

## 4. Teknik Mimari ve Analitik Bulgular

### Aşama 2 — Dağıtık NLP ve Beceri Çıkarımı
- **JVM İçi İşleme:** Python UDF serileştirme darboğazı olmadan `F.split` + `F.array_intersect` ve çok-kelimeli `F.regexp_extract_all` kullanılmıştır. Türkçe JVM locale'inden kaynaklı `'I'` → `'ı'` kaybını önlemek için `en-US` JVM locale ve `Iİı` → `iii` ön-dönüşümü uygulanmıştır.
- **Özel Kurallar:** `C++`, `C#`, `.NET`, `CI/CD` noktalama öncesi özel tokenlara dönüştürülmüş; `"No SQL"` ifadesinin yanlış `SQL` üretmesi önlenmiş; `Go` ve `R` yalnızca teknik bağlam eşliğinde sayılmıştır.
- **5M Genel Bulgular:** En sık aranan ilk 5 beceri **Python (%13.19)**, **SQL (%10.10)**, **AWS (%8.53)**, **Microsoft Azure (%6.60)** ve **Google Cloud / GCP (%4.44)** olmuş; toplam kapsama oranı **%47.69** (2.384.317 ilan) ölçülmüştür.

### Aşama 3 — Spark SQL, Broadcast Join ve Window Trendleri
- **Zaman Normalizasyonu:** Çeyrek hacimleri farklı olduğu için ham adet yerine dönem içi pay (`demand_share_pct`) kullanılmıştır.
- **Araştırma Sorusu Yanıtı (2023 vs 2025-Q3–2026-Q2):** En hızlı yükselenler **LLM (`%0.082 → %9.355`, +%11.347%)**, **Computer Vision (`%0.256 → %12.990`, +%4.973%)**, **Databricks (`%0.194 → %7.876`, +%3.952%)**, **Terraform (`%0.146 → %4.405`, +%2.912%)** ve **Kubernetes (`%0.328 → %9.412`, +%2.772%)** olmuştur. En çok pay kaybedenler **Oracle DB (-%91.15)**, **Excel (-%94.37)** ve **Angular (-%97.90)** olarak bulunmuştur.
- **Yıllık `DENSE_RANK` (2023 → 2026):** `LLM` 59 → 9, `Databricks` 50 → 5, `Kubernetes` 42 → 7, `Apache Spark` 25 → 3 sıralarına yükselmiştir. Şehirlerde **New York** (178.354 ilan) hacimde, **San Francisco** (**\$199.696**) maaşta liderdir.

### Aşama 4 — Spark MLlib Sınıflandırma ve Kümeleme
- **Denetimli Sınıflandırma (1M: 800.298 Eğitim / 199.702 Test):** TF-IDF (`vocabSize=2000`, `minDF=40`) + L2 normalizasyonu üzerinde **Multinomial Logistic Regression %91.99 doğruluk (F1 = 0.9185)** elde ederek **Multinomial Naive Bayes'i (%77.45 doğruluk, F1 = 0.7567)** geride bırakmıştır. 5M batch çıkarım **222.71 sn**'de (**22.451 ilan/sn**) tamamlanmıştır.
- **Denetimsiz Kümeleme (`k=6`):** K-Means (`k=5, 6, 8`) ve `Bisecting K-Means` Cosine Silhouette ile kıyaslanmıştır. En yüksek ortalama maaş **Küme 3: Büyük Veri & Spark Platformları** (`Databricks + Apache Spark + Scala`, **\$199.036**) kümesinde gözlenmiştir. Canlı demo ağırlıkları `live_predictor.json` olarak dışa aktarılarak arayüzde milisaniye altı çıkarım sağlanmıştır.

### Aşama 5 — Büyük Veri Performans Deneyleri (Nicel Ölçümler)
1. **Ölçek (`100K → 1M → 5M`):** `22.41 sn` (`4.463 satır/sn`, `1.708 MB`) → `120.92 sn` (`8.270 satır/sn`, `4.312 MB`) → `607.44 sn` (`8.231 satır/sn`, `8.132 MB`). Sabit JVM/planlama maliyeti büyük veride amortize olduğu için throughput yaklaşık 2 katına çıkmıştır.
2. **Format (`CSV vs Parquet Snappy vs Year-Partitioned`):** 5M'de CSV **4.599,3 MB** iken Parquet **2.245,7 MB** (**%51.2 tasarruf**); seçici sorgu **4.194 sn → 0.278 sn (15.1x hızlı)**, tam tarama **4.445 sn → 0.259 sn (17.2x hızlı)** sürmüştür (Column Pruning & Predicate Pushdown).
3. **Motor (`Pandas vs PySpark`):** 5M'de Pandas **112.366 sn** (`8.512 MB` RSS) vs PySpark **19.895 sn** (`5.270 MB` RSS) — **5.65x hızlı**.
4. **Paralellik (`local[1..16]`):** `2.762s (1.00x)` → `1.268s (2.18x)` → `1.468s (1.88x)` → `1.316s (2.10x)`. Amdahl Yasası gereği 4 izlekten sonra disk G/Ç paylaşımı hızlanmayı ~2.1x'te doyurmuştur.
5. **Join Stratejisi (5M × 6.871 şirket):** `BroadcastHashJoin` (**0.677 sn**) vs `SortMergeJoin` (**1.870 sn**) — **2.76x hızlı** (Shuffle maliyetinin sıfırlanması).

---

## 5. Avantajlar, Dezavantajlar ve Sistem Kısıtları

- **Native JVM vs Python UDF:** JVM içi `split + array_intersect` serileştirme darboğazını kaldırır; ancak karmaşık dilbilgisel bağımlılıklar (ör. olumsuzlama cümleleri) için sınırlı kalır.
- **BroadcastHashJoin vs SortMergeJoin:** Küçük boyut tablolarında Shuffle'ı sıfırlayarak 2.76x hız sağlar; ancak boyut tablosu büyürse tüm executor belleğine sığmayıp `OutOfMemoryError` riski oluşturacağından `SortMergeJoin` zorunlu hale gelir.
- **Parquet & Bölümleme (Partitioning):** Sütun budama ile 15–17x hız ve %51.2 disk tasarrufu sunar; ancak 4 yıllık bölümlemede iki yıllık aralık (`year >= 2025`) verinin yarısını taradığından çoklu alt dizin metadata açma maliyeti nedeniyle `0.392 sn` vs tek-katman Parquet `0.278 sn` ölçülmüştür.
- **850 Karakter Tek-Satır Sınırı & Sentetik Ölçekleme:** `multiLine=False` paralel CSV okuması için açıklamaların ilk 850 karakterle sınırlandırılması `%47.69` beceri kapsaması üretmiştir. Ayrıca `34.588 → 5M` sentetik ölçekleme sistem performansını ve zaman sürekliliğini gerçekçi biçimde test etse de çekirdek havuz dışından yeni benzersiz şirket/metin çeşitliliği üretmez.
- **Logistic Regression vs Naive Bayes & Donanım Doygunluğu:** Logistic Regression kelimeler arası korelasyonu öğrenerek %91.99 doğruluk verirken Naive Bayes'ten (`1.76 sn` vs `12.34 sn`) ~7 kat uzun eğitilir. Tek düğümlü local modda 4 iş parçacığı sonrası hızlanma disk G/Ç nedeniyle doyar.

---

## 6. Akademik Kaynakça (APA 7) ve Teknik Dokümantasyonlar

- Amdahl, G. M. (1967). Validity of the single processor approach to achieving large scale computing capabilities. *Proceedings of the April 18–20, 1967, Spring Joint Computer Conference (AFIPS '67)*, 483–485. https://doi.org/10.1145/1465482.1465560
- Armbrust, M., Xin, R. S., Lian, C., Huai, Y., Liu, D., Bradley, J. K., Meng, X., Kaftan, T., Franklin, M. J., Ghodsi, A., & Zaharia, M. (2015). Spark SQL: Relational data processing in Spark. *Proceedings of the 2015 ACM SIGMOD International Conference on Management of Data*, 1383–1394. https://doi.org/10.1145/2723372.2742797
- Meng, X., Bradley, J., Yavuz, B., Sparks, E., Venkataraman, S., Liu, D., Freeman, J., Tsai, D. B., Amde, M., Owen, S., Xin, D., Xin, R., Franklin, M. J., Zadeh, R., Zaharia, M., & Talwalkar, A. (2016). MLlib: Machine learning in Apache Spark. *Journal of Machine Learning Research*, 17(34), 1–7. https://jmlr.org/papers/v17/15-237.html
- Zaharia, M., Xin, R. S., Wendell, P., Das, T., Armbrust, M., Dave, A., Meng, X., Rosen, J., Venkataraman, S., Franklin, M. J., Ghodsi, A., Gonzalez, J., Shenker, S., & Stoica, I. (2016). Apache Spark: A unified engine for big data processing. *Communications of the ACM*, 59(11), 56–65. https://doi.org/10.1145/2934664
- Apache Software Foundation. (2025). *Apache Spark SQL, DataFrames and Datasets Guide & MLlib Documentation*. https://spark.apache.org/docs/latest/
- Apache Software Foundation. (2025). *Apache Parquet Documentation: Columnar Storage Format*. https://parquet.apache.org/docs/
- Arjun10g. (2025). *NA Tech Jobs Enriched & Companies Dataset* [Veri seti]. HuggingFace. https://huggingface.co/datasets/arjun10g/na-tech-jobs
- DataStax. (2024). *LinkedIn Job Listings Dataset* [Veri seti]. HuggingFace. https://huggingface.co/datasets/datastax/linkedin_job_listings
- Xanderios. (2023). *LinkedIn Job Postings Dataset* [Veri seti]. HuggingFace. https://huggingface.co/datasets/xanderios/linkedin-job-postings
