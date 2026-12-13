# Öğrenci 3 Konu ve Sunum Rehberi — Taha Kazım Gölbaşı (233311032)

**Sunumdaki Bölümün:** `3️⃣ Zaman & Sektör` (Kodu: `src/stage3_spark_analytics.py`)  
**Hedef Süre:** ~3 Dakika

---

## 1. Önce Konuyu Öğren: Senin Kısmın Ne İşe Yarıyor?

Projemizin temel araştırma sorusu şudur: **"Hangi teknik yetkinliklerin talebi zaman içinde artıyor?"**  
İşte bu sorunun doğrudan cevabını **senin bölümün** verir! Serdar'ın 5 milyon ilandan çıkardığı beceri listelerini (`extracted_skills`) alıp çok boyutlu analiz edersin:

1. **Broadcast Join (Şirket → Sektör ve Beceri → Kategori Birleştirme):**
   - 5 milyon satırlık iş ilanı tablosunu (`jobs_5m_enriched`) Mert'in hazırladığı `company_sectors` (6.871 satır) ve `skills_taxonomy` (83 satır) tablolarıyla **`F.broadcast(...)`** kullanarak birleştirdik.
   - *Neden Broadcast?* Küçük boyut tabloları her worker belleğine kopyalanır, böylece 5 milyon satır ağ üzerinden karıştırılıp (**Shuffle**) sıralanmadan tek seferde birleşir.
2. **Neden Ham İlan Sayısı Değil de `demand_share_pct` (Talep Payı %)?**
   - 2023-Q2'de toplam 150K ilan varken 2024-Q3'te 586K ilan var. Eğer sadece adet sayarsanız her şey artmış gibi görünür!
   - Bu yanılgıyı önlemek için her becerinin o çeyrekteki ilan sayısını, o çeyreğin toplam ilan sayısına böldük: **`demand_share_pct`**. Böylece gerçek yapısal talep kaymasını ölçtük.
3. **Spark `Window` Fonksiyonları (`LAG`, 3-Çeyrek Hareketli Ortalama, `DENSE_RANK`):**
   - **`LAG("demand_share_pct", 1)`:** Her becerinin bir önceki çeyrekteki payını yan sütuna getirip çeyreklik büyüme oranını (`qoq_growth_pct`) hesapladık.
   - **`rowsBetween(-2, 0)` ile 3-Çeyrek Hareketli Ortalama:** Anlık dalgalanmaları yumuşatarak ana trend çizgisini çıkardık.
   - **`DENSE_RANK()`:** 2023, 2024, 2025 ve 2026 yıllarında teknolojilerin sıralamada nasıl yükselip düştüğünü hesapladık.
4. **Çarpıcı Bulgularımız:**
   - **Yükselen Yıldızlar (2023 vs 2025/2026):** **LLM** (`%0.08 → %9.36`), **Computer Vision** (`%0.26 → %12.99`), **Databricks** (`%0.19 → %7.88`), **Terraform** (`%0.15 → %4.41`), **Kubernetes** (`%0.33 → %9.41`).
   - **Pay Kaybedenler:** **Oracle DB** (`%7.94 → %0.70`), **Excel** (`%2.54 → %0.14`), **Angular** (`%2.94 → %0.06`).
   - **Şehir & Maaşlar:** En yüksek maaş ortalaması **San Francisco** (**\$199.696**; öne çıkan beceri: *Python, LLM, SQL*), ardından **Costa Mesa** (**\$181.964**) ve **New York** (**\$160.944**).

---

## 2. Ekrana Bakarak Derste Ne Anlatacaksın? (Adım Adım)

> Projeksiyonda **Bölüm 3 (`3️⃣ Zaman & Sektör`)** açıkken şu sırayla konuş:

1. **Üstteki 3 Kavram Kartı + Grafik 1 (Çeyreklik Trend Çizgisi):**
   - *"Serdar'ın çıkardığı becerileri üstteki kartlarda gördüğünüz **Broadcast Join** yöntemiyle şirket-sektör tablosuyla birleştirdik. Çeyrekler arası ilan hacmi değiştiği için **Talep Payı Normalizasyonu (`demand_share_pct`)** ve **Spark Window (`LAG` & `DENSE_RANK`)** uyguladık."*
   - Çizgi grafiği işaret et: *"Özellikle 2024 sonundan 2026'ya doğru **LLM, Databricks, Kubernetes ve PyTorch** paylarının hızla tırmandığını görüyoruz."* *(İstersen radio butondan '3-Çeyrek Hareketli Ortalama'ya tıklayıp çizginin nasıl pürüzsüzleştiğini göster.)*
2. **Grafik 2 — Talebi En Hızlı Artan İlk 12 Teknoloji (Araştırma Sorusu Yanıtı):**
   - *"Araştırma sorumuzun net cevabı bu grafikte: 2023 ortalamasına kıyasla 2025–2026 döneminde payını oransal olarak en çok artıran teknolojiler **LLM (+%11.347)**, **Computer Vision (+%4.973)**, **Databricks (+%3.952)**, **Terraform (+%2.912)** ve **Kubernetes (+%2.772)** oldu. Buna karşılık Oracle DB ve Excel gibi geleneksel teknolojiler pay kaybetti."*
3. **Grafik 3 — Yıllık Popülerlik Sıralaması (`DENSE_RANK`):**
   - *"Spark Window `DENSE_RANK` fonksiyonuyla 2026 ilk 10 teknolojisinin 2023'ten 2026'ya kesintisiz sıra yükselişini çıkardık: örneğin **LLM** 59. sıradan **9. sıraya**, **Databricks** 50. sıradan **5. sıraya**, **Kubernetes** 42. sıradan **7. sıraya** tırmandı."*
4. **Grafik 4 — Sektör × İlk 10 Teknoloji Isı Haritası:**
   - *"Broadcast Join sayesinde teknoloji talebini 8 sektöre böldük. Örneğin AI & Data Platforms sektöründe Python ve LLM yoğunlaşırken, Cybersecurity sektöründe Kubernetes/AWS ve güvenlik araçları öne çıkıyor."*
5. **Grafik 5 & 6 — İlk 10 Şehir ve Deneyim × Çalışma Modeli Maaşları:**
   - *"Şehir kırılımında hacim olarak **New York (178K ilan)** ve **San Francisco (176K ilan)** başı çekerken, ortalama maaşta San Francisco **\$199.696** ile zirvede. Alttaki grafikte ise deneyime göre (Giriş'ten Lider/Yönetici'ye) ve çalışma modeline (Ofis, Uzaktan, Hibrit) göre maaş kırılımını görüyoruz. Şimdi bu verilerle makine öğrenmesi modellerini nasıl eğittiğimizi anlatması için sözü Ele'ye veriyorum."* *(Alttaki **Sonraki: 4️⃣ MLlib & Demo ➡️** butonuna bas — sayfa otomatik olarak Ele'nin bölümünün en başından açılacaktır.)*

---

## 3. Sana Gelebilecek 4 Özel Soru ve Cevabı

- **Soru 1: Spark'ta `GROUP BY` ile `Window` fonksiyonu arasındaki fark nedir?**  
  *Cevap:* `GROUP BY` satırları özetleyerek tek satıra düşürür; `Window` ise satırları yok etmeden (`partitionBy` + `orderBy`) bir önceki çeyrek değerine (`LAG`) veya kayan ortalamaya erişmemizi sağlar.
- **Soru 2: Büyüme sıralamasında neden `WHERE total_5m_mentions >= 15000` filtresi koydunuz?**  
  *Cevap:* Çok nadir geçen bir becerinin 10 ilandan 50 ilana çıkması yapay olarak +%400 büyüme gibi görünmesin diye, istatistiksel olarak anlamlı (5M içinde en az 15 bin kez geçmiş) teknolojileri sıraladık.
- **Soru 3: `explode` işlemi nedir, ne zaman yapılır?**  
  *Cevap:* Her iş ilanında `extracted_skills` bir dizi (Array) halindedir (ör. `["python", "sql", "aws"]`). `F.explode` bu diziyi açarak her beceri için ayrı bir satır oluşturur ki `groupBy("skill")` yapabilelim.
- **Soru 4: Sektör tablosuyla Join yaparken neden `left` join kullandınız?**  
  *Cevap:* Eğer bir şirket boyut tablosunda bulunmazsa bile ana 5 milyon iş ilanı kaybı yaşanmasın diye `left` join yaptık ve boş kalanları varsayılan kategoriyle doldurduk.
