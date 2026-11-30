# Öğrenci 2 Konu ve Sunum Rehberi — Serdar Özen (233311026)

**Sunumdaki Bölümün:** `2️⃣ NLP & Beceriler` (Kodu: `src/stage2_nlp_skill_extraction.py`)  
**Hedef Süre:** ~3 Dakika

---

## 1. Önce Konuyu Öğren: Senin Kısmın Ne İşe Yarıyor?

Mert'in hazırladığı 5 milyon iş ilanı sadece uzun İngilizce cümlelerden oluşur. Bilgisayarın *"Bu ilanda Python, Kubernetes, LLM isteniyor"* diyebilmesi için bu metinlerin temizlenip içinden **83 teknik becerinin** ayıklanması gerekir. Senin bölümün projenin **NLP (Doğal Dil İşleme) motorudur**.

Burada anlatacağın **3 çok önemli mühendislik başarısı** var:

1. **Neden Python UDF Kullanmadık? (Büyük Veri Mühendisliği Farkı):**
   - Birçok öğrenci PySpark'ta beceri çıkarmak için Python fonksiyonu (`@udf`) yazar. Ama Python UDF kullandığınızda Spark veriyi JVM (Java) belleğinden alıp Python alt süreçlerine satır satır taşır (**serileştirme darboğazı**). 5 milyon satırda bu saatler sürer!
   - Biz bunun yerine **%100 Spark JVM içinde** çalışan yerleşik fonksiyonlar kullandık:
     - Tek kelimeli beceriler (`python`, `sql`, `aws`, `docker`, `kubernetes`, `pytorch` vb.) için metni kelimelere bölüp **`F.split` + `F.array_intersect`** ile $O(N)$ hızında sözlük kesişimi yaptık.
     - Çok kelimeli beceriler (`machine learning`, `apache spark`, `power bi`, `generative ai` vb.) için küçük ve hızlı bir **`F.regexp_extract_all`** çalıştırdık.
     - Çıkan eşleşmeleri (ör. `k8s` → `kubernetes`, `pyspark` → `apache_spark`) Spark `create_map` ile tek kanonik isimde birleştirdik.
2. **Özel Noktalama ve Yanlış Pozitif (False Positive) Tuzaklarını Nasıl Çözdük?**
   - Eğer metindeki noktalamayı direkt silerseniz `C++` ve `C#` sadece `"c"` harfine dönüşür, `.NET` yok olur! Bu yüzden küçük harfe çevirdikten hemen sonra, noktalama silinmeden **önce** `C++` → `cpp_lang`, `C#` → `csharp_lang`, `.NET` → `dotnet_fw`, `CI/CD` → `cicd` tokenlarına çevirdik.
   - İkinci büyük tuzak: **`Go` ve `R` dilleri!** İngilizce metinde *"go to our website"* dediğinizde `go` kelimesi geçer. Eğer düz ararsanız her ilana Golang yazmış gibi olur! Biz büyük harfli `\bGo\b` veya `\bR\b` görüldüğünde, **ancak aynı ilanda** `developer, engineer, rust, python, sql, statistics` gibi bağlam kelimeleri varsa kabul ettik.
3. **Birlikte Aranan Beceriler (Co-occurrence) Nasıl Hesaplandı?**
   - 5 milyon satırda klasik self-join (`tablo JOIN tablo`) çok ağır bir Shuffle yaratır. Biz Spark SQL'de **`LATERAL VIEW posexplode`** kullanarak her ilanın kendi beceri listesi içindeki ikilileri (`i < j`) satır içi ürettik ve Shuffle maliyetini minimuma indirdik.

---

## 2. Ekrana Bakarak Derste Ne Anlatacaksın? (Adım Adım)

> Projeksiyonda **Bölüm 2 (`2️⃣ NLP & Beceriler`)** açıkken şu sırayla konuş:

1. **Üstteki 3 Özet Kartı ve 3 Kavram Kartı:**
   - *"Mert'in hazırladığı 5 milyon ilandan 83 teknik beceriyi çıkardık. Üstteki kavram kartlarında özetlediğimiz gibi Python UDF yerine Spark JVM içinde `split + array_intersect` kullandık; `C++`, `C#`, `.NET` sembollerini noktalama öncesi koruduk, `Go` ve `R` dillerini ise yalnızca teknik bağlamda saydık."*
2. **Grafik 1 — En Çok Talep Edilen İlk 15 Teknik Beceri:**
   - *"5 milyon iş ilanı genelinde açık ara lider beceriler **Python (%13.2)**, **SQL (%10.1)** ve ardından bulut üçlüsü **AWS (%8.5)**, **Microsoft Azure (%6.6)** ve **GCP (%4.4)** oldu. Ardından **Apache Spark (%4.4)** geliyor."* *(İstersen üstteki kategori filtresinden 'Yapay Zeka, ML & LLM' seçip gösterebilirsin; sayfa yerinden oynamadan grafik güncellenir.)*
3. **Grafik 2 — Teknoloji Kategorileri Treemap:**
   - *"83 beceriyi 8 ana kategoriye ayırdık. Treemap'te gördüğünüz gibi toplam talebin en büyük dilimlerini Programlama Dilleri, Bulut & DevOps ve Yapay Zeka / Büyük Veri kategorileri oluşturuyor."*
4. **Grafik 3 — Birlikte En Sık Aranan İlk 15 Teknoloji Çifti (Co-occurrence):**
   - *"Sektör teknolojileri tek başına istemiyor. En sık birlikte aranan ikili **Python + SQL**, onu **Python + AWS** ve **AWS + Azure** takip ediyor."*
5. **En Alttaki Örnek İlan Üzerinde Beceri Çıkarımı:**
   - *"Bakın gerçek bir ilanın başlığı ve ham metin kesitinden sistemimiz alttaki mavi beceri rozetlerini otomatik çıkarıyor. Şimdi bu becerilerin yıllara, şehirlere ve sektörlere göre nasıl değiştiğini anlatması için sözü Taha'ya veriyorum."* *(Alttaki **Sonraki: 3️⃣ Zaman & Sektör ➡️** butonuna bas — sayfa otomatik olarak Taha'nın bölümünün en başından açılacaktır.)*

---

## 3. Sana Gelebilecek 4 Özel Soru ve Cevabı

- **Soru 1: Neden kapsama oranı %47.69 çıktı, geri kalan %52'de neden beceri yok?**  
  *Cevap:* Açık kaynak LinkedIn ilanlarının bir kısmı genel yönetim/ürün veya kısa özetli ilanlar olduğu için ve tek satır güvenliği kapsamında açıklamaları ilk 850 karakterle sınırladığımız için ilk kısımda spesifik teknoloji adı geçmeyen ilanlar %0 beceri aldı; toplamda **2.384.317 ilanda** açık teknik beceri yakalandı.
- **Soru 2: `PySpark` ve `Spark` geçerse iki kez mi sayılıyor?**  
  *Cevap:* Hayır! Hem kanonik haritada ikisi de `apache_spark` tokenına çevrilir hem de en sonda `F.array_distinct` uygulandığı için bir ilanda bir beceri en fazla 1 kez sayılır.
- **Soru 3: `array_intersect` neden regex'ten hızlı?**  
  *Cevap:* Tek regex içinde 80 kelime aramak geri izleme (backtracking) maliyeti yaratır; metni bir kez boşluktan bölüp sözlükle kesişim almak ise karma/küme aramasına yakın lineer sürede çalışır.
- **Soru 4: Co-occurrence'ta neden sadece Top-20 beceriyi aldınız?**  
  *Cevap:* 83 becerinin tamamının ikili kombinasyonu $83 \times 82 / 2 = 3.403$ çift üretir; anlamlı ve okunabilir en baskın birliktelikleri çıkarmak için Top-20 becerinin çiftlerini hesapladık.
