# Öğrenci 1 Konu ve Sunum Rehberi — Mert Bönceoğlu (233311006)

**Sunumdaki Bölümün:** `1️⃣ Veri & Mimari` (Kodu: `src/stage1_data_engineering.py`)  
**Hedef Süre:** ~3 Dakika (Açılış + Aşama 1)

---

## 1. Önce Konuyu Öğren: Senin Kısmın Ne İşe Yarıyor?

Büyük Veri projesinde çöp veriyle veya küçük bir Excel dosyasıyla başlanmaz. Senin bölümün tüm projenin **temelini (ham maddesini)** kurar:

1. **Çok Yıllı Gerçek Veri Kaynaklarını Birleştirme:**
   - Tek bir tarihe ait veri setiyle *"zaman içinde hangi beceriler artıyor?"* sorusu cevaplanamaz. Bu yüzden HuggingFace'deki **3 farklı dönemden** gerçek açık kaynak veri setini indirdik:
     - **LinkedIn 2023:** 33.246 ham ilandan -> **5.847** teknik ilan
     - **LinkedIn 2024:** 123.849 ham ilandan -> **19.886** teknik ilan
     - **NA Tech 2025–2026:** 12.334 ham ilandan -> **8.855** teknik ilan
   - Hemşirelik, garsonluk, sürücülük gibi teknik olmayan ilanları regex filtresiyle eledik. Böylece elimizde **34.588 adet saf teknik iş ilanı** ve **6.871 benzersiz şirket** kaldı.
2. **Veri Temizleme ve Tek-Satır CSV Güvenliği (Çok Önemli Teknik Detay):**
   - Gerçek iş ilanlarının açıklamalarında HTML etiketleri (`<br>`, `<p>`) ve yüzlerce alt satıra geçme (`\n`, `\r`) karakteri vardır.
   - Eğer `\n` temizlenmezse, Spark CSV okurken tek bir ilanı 20 satır sanıp bozar ve `multiLine=False` paralel okumasını engeller!
   - Bu yüzden tüm HTML ve alt satırları temizleyip her açıklamayı en fazla **850 karakterlik tek satır** haline getirdik.
3. **6 Meslek Alanı Taksonomisi ve Şirket–Sektör Boyut Tablosu:**
   - Her ilanı başlık ve açıklama anahtar kelimelerine göre **6 ana bilişim alanına** ayırdık (*Backend & Yazılım*, *Veri Bilimi & AI*, *Bulut & DevOps*, *Siber Güvenlik*, *BT Yönetimi & QA*, *Frontend & Mobil*).
   - Şirketleri de `companies.yaml` dosyasından faydalanarak 8 sektörlü `company_sectors` boyut tablosuna bağladık (Taha Aşama 3'te bununla Broadcast Join yapacak).
4. **PySpark ile 100K, 1M ve 5M Ölçekleme + Zaman Sürekliliği:**
   - Hoca *"en az 3 farklı veri büyüklüğünde deney yapın"* dediği için çekirdek havuzumuzu PySpark üzerinde **100.000**, **1.000.000** ve **5.000.000** satıra ölçekledik.
   - Bu verileri **hem CSV hem Parquet (Snappy)** hem de 5M için **Yıla Göre Bölümlenmiş (`Year-Partitioned`) Parquet** olarak kaydettik.
   - Zaman etiketlerini `2023-Q1` ile `2026-Q2` arasındaki **14 çeyreğe** dağıtarak zaman sürekliliği sağladık.

---

## 2. Ekrana Bakarak Derste Ne Anlatacaksın? (Adım Adım)

> Projeksiyonda **Bölüm 1 (`1️⃣ Veri & Mimari`)** açıkken şu sırayla konuş:

1. **Giriş (Üst Başlık + Araştırma Sorusu + 4 KPI Kartı):**
   - *(Not: Ana başlık ve 4 KPI kartı sadece senin bölümünün en üstünde yer alır, diğer bölümlerde tekrar etmez.)*
   - *"Merhaba hocam, arkadaşlar. Projemiz Büyük Ölçekli İş İlanları ve Beceri Analizi. Temel araştırma sorumuz: **Hangi teknik yetkinliklerin talebi zaman içinde artıyor?**"*
   - Üstteki 4 büyük kartı işaret et: *"Toplam **5 milyon** iş ilanını, **34.588 gerçek açık kaynak ilan** çekirdeğinden ölçekleyerek **83 teknik beceri** üzerinden inceledik."*
2. **5 Kutulu Boru Hattı Akışı:**
   - *"Sistemimiz birbirinden kopuk parçalar değil, tek bir Spark boru hattıdır: Ben veriyi hazırlayıp 100K–1M–5M ölçeklerine getiriyorum; Serdar metinlerden beceri çıkarıyor; Taha zaman ve sektör trendlerini hesaplıyor; Ele makine öğrenmesi modellerini eğitiyor; Mulham ise performans deneylerini yürütüyor."*
3. **Kaynak Veri, Ölçek Kartları ve 3 Temel Kavram Kartı:**
   - *"2023, 2024 ve 2025–2026 dönemine ait 3 açık kaynak veri setinden yaklaşık 170 bin ilanı tarayıp 34.588 teknik ilanı süzdük ve CSV + Parquet + Partitioned Parquet olarak 100 bin, 1 milyon ve 5 milyon kayda ölçekledik."*
   - Kartların altındaki 3 kavram kutusuna kısaca değin: **Taksonomi Sınıflandırması** (6 meslek grubu), **Sentetik Ölçekleme** (istatistiksel dağılım korunarak 5M'ye genişletme) ve **Parquet & Yıl Bölümleme**.
4. **Grafik 1 — Meslek Alanı Dağılımı ve Ort. Maaş:**
   - *"5 milyon ilanın çoğunluğunu Backend & Yazılım (~2.96M) oluştururken, en yüksek ortalama maaşın **Veri Bilimi, Yapay Zeka & Analitik** (**\$177.662**) ve **Bulut/DevOps** (**\$161.482**) alanlarında olduğunu görüyoruz."*
5. **Grafik 2 — 14 Çeyrek Zaman Dağılımı:**
   - *"Verimiz 2023-Q1'den 2026-Q2'ye kadar kesintisiz 14 çeyreğe yayılmış durumda. Şimdi bu ham ilanlardan teknik becerilerin nasıl çıkarıldığını anlatması için sözü Serdar'a bırakıyorum."* *(En alttaki **Sonraki: 2️⃣ NLP & Beceriler ➡️** butonuna bas — ekran otomatik olarak Serdar'ın bölümünün en başından açılacaktır.)*

---

## 3. Sana Gelebilecek 4 Özel Soru ve Cevabı

- **Soru 1: 5 milyon satırı Python döngüsüyle mi ürettiniz?**  
  *Cevap:* Hayır, Pandas döngüsü 5M satırda belleği taşırırdı. Çekirdek havuzu Spark'a alıp `broadcast` + `global_seq` filtresiyle tamamen 16 iş parçacıklı Spark DAG üzerinde paralel ürettik.
- **Soru 2: Neden açıklamaları 850 karakter ve tek satır yaptınız?**  
  *Cevap:* Çok satırlı (`\n`) açıklamalar Spark'ın CSV'yi paralel parçalara bölerek okumasını engeller; tek satır normalizasyonu hem veri bozulmasını önler hem de 5M CSV'yi ~4.6 GB seviyesinde yönetilebilir tutar.
- **Soru 3: 100K ve 1M alt kümelerini nasıl oluşturdunuz?**  
  *Cevap:* Çekirdek havuzu önce deterministik karıştırıp 5M'yi ürettik, ardından `job_id` üzerinden paralel filtreyle tam **1.000.000** ve **100.000** satırlık CSV & Parquet kopyalarını aldık.
- **Soru 4: Sektör bilgisini neden ayrı tabloda (`company_sectors`) tuttunuz?**  
  *Cevap:* Normalizasyon ve Taha'nın Aşama 3'te gerçek bir **Spark Broadcast Join** uygulayabilmesi (ayrıca Mulham'ın BroadcastHashJoin vs SortMergeJoin kıyası yapabilmesi) için yıldız şema benzeri boyut tablosu kurduk.
