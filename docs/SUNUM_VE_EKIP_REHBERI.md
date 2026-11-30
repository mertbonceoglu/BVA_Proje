# Ekip Sunum ve Tam Hakimiyet Rehberi (Proje 12)

Bu rehber, 5 arkadaşın derste web arayüzü (`baslat_dashboard.bat` -> `http://localhost:8501`) üzerinden **tek parça ve bütünlüklü** bir sunum yapabilmesi ve hocanın herhangi bir üyeye sorabileceği tüm sorulara eksiksiz cevap verebilmesi için hazırlanmıştır.

---

## 1. Sunumdan Önce 2 Dakikalık Hazırlık
1. Proje klasöründe **`baslat_dashboard.bat`** dosyasına çift tıklayın (tarayıcıda `http://localhost:8501` otomatik açılacaktır).
2. Alternatif olarak terminalden:
   ```powershell
   .\.venv\Scripts\streamlit.exe run app.py --server.port 8501
   ```
3. Tüm grafikler önceden hesaplanmış `artifacts/` klasöründen yüklendiği için sunum sırasında bekleme veya çökme riski yoktur.

---

## 2. 15 Dakikalık Dakika-Dakika Sunum Akışı

### 00:00 – 03:00 | Mert Bönceoğlu (233311006) — *Sekme 1: Mimari & Veri Mühendisliği*
- **Açılacak Yer:** Ekranın sol panelini (Araştırma Sorusu + Ekip) kısaca tanıt, ardından **Sekme 1**'i aç.
- **Ne Söyleyecek?**
  - *"Projemizin amacı, milyonlarca iş ilanından sektörlerin talep ettiği teknik becerileri çıkarmak ve 'Hangi teknik yetkinliklerin talebi zaman içinde artıyor?' sorusunu hem analitik hem de Büyük Veri mühendisliği açısından yanıtlamaktır."*
  - 3 açık kaynak veri setinden (`LinkedIn 2023`, `LinkedIn 2024`, `NA Tech 2025-2026`) **34.588** gerçek teknik ilanı süzdük, 6 meslek alanına ayırdık ve **100 bin, 1 milyon, 5 milyon** satıra ölçekledik.
  - Sol alttaki **Meslek Alanı Dağılımı** ve sağ alttaki **14 Çeyrek Zaman Dağılımı** grafiklerini gösterip sözü Serdar'a bırak.

### 03:00 – 06:00 | Serdar Özen (233311026) — *Sekme 2: NLP & Beceri Çıkarımı*
- **Açılacak Yer:** **Sekme 2**'yi aç.
- **Ne Söyleyecek?**
  - *"Mert'in hazırladığı 5 milyon ham ilan üzerinde Python UDF kullanmadık çünkü UDF'ler JVM-Python arasında serileştirme darboğazı yaratır. Bunun yerine Spark JVM içinde `split + array_intersect` ile 83 beceriyi çıkardık."*
  - Alttaki **Ham İlan -> Temiz Metin -> Çıkarılan Beceriler** sürgüsünü oynatıp canlı bir örneği göster (`C++`, `C#`, `.NET` özel kuralları ile `Go`/`R` bağlam kontrolünü vurgula).
  - **Top-20 Beceri Grafiği** (`Python %13.19`, `SQL %10.10`, `AWS %8.53`), **Treemap** ve **Birlikte Aranan Beceriler** grafiğini gösterip sözü Taha'ya bırak.

### 06:00 – 09:00 | Taha Kazım Gölbaşı (233311032) — *Sekme 3: Zaman, Şehir & Sektör Analitiği*
- **Açılacak Yer:** **Sekme 3**'ü aç.
- **Ne Söyleyecek?**
  - *"Serdar'ın çıkardığı becerileri Spark SQL ve Broadcast Join ile şirketlerin sektör tablosuyla birleştirdik. Dönemsel hacim farkından etkilenmemek için mutlak sayı yerine dönem içi oran (`demand_share_pct`) hesaplayıp Spark Window (`LAG`, 3 çeyrek hareketli ortalama, `DENSE_RANK`) uyguladık."*
  - **En Hızlı Artan 15 Teknoloji** grafiğini göster: **LLM, Computer Vision, Databricks, Terraform, Kubernetes** zirvede; Oracle DB/Excel/Angular gerilemiş durumda.
  - **Sektör x Teknoloji Isı Haritası** ve **Şehir Maaşları** (`San Francisco ~$199.7K`, `New York ~$160.9K`) grafiklerini gösterip sözü Ele'ye bırak.

### 09:00 – 12:00 | Ele Hashash (233311103) — *Sekme 4: MLlib & Canlı Demo*
- **Açılacak Yer:** **Sekme 4**'ü aç.
- **Ne Söyleyecek?**
  - *"Biz sadece geçmişi saymadık, Spark MLlib ile 1 milyon ilan üzerinde (800K eğitim / 200K test) TF-IDF + Logistic Regression ve Naive Bayes modellerini kıyasladık. Logistic Regression %91.99 doğruluk ve 0.9185 F1 aldı; ayrıca 5M ilan üzerinde 222 saniyede dağıtık çıkarım yaptı."*
  - **K-Means (k=6)** kümeleri ve **PCA 2B** grafiğinde **Databricks + Spark + Scala** kümesinin **$199.036** ile en yüksek maaşlı küme olduğunu göster.
  - **En etkileyici an:** Sayfanın en altındaki **"Canlı İş İlanı Sınıflandırıcı"** bölümünde 2 hazır butona (`AI / LLM Mühendisi`, `Büyük Veri Mühendisi`) tıkla ve modelin anında becerileri ayıklayıp %99+ güvenle meslek alanını tahmin etmesini göster! Sözü Mulham'a bırak.

### 12:00 – 15:00 | Mulham Zrık (233311127) — *Sekme 5 & 6: Performans Deneyleri & Kapanış*
- **Açılacak Yer:** **Sekme 5**'i aç.
- **Ne Söyleyecek?**
  - *"Büyük Veri dersinin kalbi olan performans ve neden-sonuç analizlerini burada yaptık:"*
  - **100K -> 1M -> 5M Ölçek:** 100K'da throughput `4.463 satır/sn` iken 1M ve 5M'de sabit JVM maliyeti amortize olduğu için `~8.250 satır/sn`'ye çıktı.
  - **CSV vs Parquet (5M):** Diskte %51.2 tasarruf (`4.6 GB -> 2.25 GB`), seçici sorguda **15.1 kat hız** (`4.19s -> 0.28s`) -> *Nedeni: Sütun bazlı depolama, Column Pruning ve Predicate Pushdown.*
  - **Pandas vs PySpark (5M):** PySpark `19.9s`, Pandas `112.4s` (**5.65x hızlı**).
  - **BroadcastHashJoin vs SortMergeJoin:** `0.68s` vs `1.87s` (**2.76x hızlı**) -> *Nedeni: 5M satırın Shuffle edilmemesi.*
  - Son olarak **Sekme 6**'ya tıklayıp 10 sınav sorusunu da sisteme entegre ettiğimizi belirterek sunumu kapat.

---

## 3. Hocanın Herkese Sorabileceği 15 Kritik Soru ve Net Cevapları

> **Önemli:** Hoca bir kişinin konusunu başka bir üyeye sorabilir. Herkes aşağıdaki 15 cevabı bir kez okumalıdır!

1. **Soru: Veriniz nereden geliyor? Tamamı sentetik mi?**  
   *Cevap:* Hayır. HuggingFace'deki 3 gerçek açık kaynak veri setinden (`LinkedIn 2023`, `LinkedIn 2024`, `NA Tech Jobs 2025-2026`) filtrelenen **34.588 gerçek teknik ilan** çekirdek havuzumuzu oluşturuyor. Yönerge gereği 100K, 1M ve 5M deneyleri için bu gerçek havuz zaman ve trend dağılımı korunarak PySpark ile ölçeklendi.

2. **Soru: Neden Python UDF yerine Native Spark fonksiyonları kullandınız?**  
   *Cevap:* Python UDF her satırı JVM'den Python alt süreçlerine serileştirip geri taşır; 5 milyon satırda ciddi yavaşlama yaratır. Biz `F.split`, `F.array_intersect` ve `F.regexp_extract_all` kullanarak her şeyi doğrudan Spark JVM içinde Catalyst Optimizer ile çalıştırdık.

3. **Soru: `Go` ve `R` gibi kısa harfli dilleri metinden nasıl yanlışsız çıkardınız?**  
   *Cevap:* Küçük harfe çevirmeden önce büyük harfli `Go` / `R` kontrolü yapıp, yanında `developer, engineer, rust, python, sql, statistics` gibi bağlam kelimeleri varsa kabul ettik. Ayrıca `C++`, `C#`, `.NET` noktalama silinmeden önce özel tokena çevrildi.

4. **Soru: Parquet neden CSV'den 15-17 kat hızlı çalıştı?**  
   *Cevap:* CSV satır bazlıdır ve her sorguda 4.6 GB metni baştan sona ayrıştırır. Parquet ise sütun bazlıdır ve Snappy sıkıştırması kullanır: sorguda istemediğimiz 850 karakterlik `description` sütunu hiç okunmaz (**Column Pruning**) ve istatistiklerle bloklar atlanır (**Predicate Pushdown**).

5. **Soru: Partitioned Parquet (Yıla göre bölümleme) ne işe yarar?**  
   *Cevap:* `year >= 2025` gibi bir filtrede Spark `year=2023` ve `year=2024` klasörlerini diskten hiç açmaz (**Partition Pruning**).

6. **Soru: Broadcast Join ne zaman kullanılır, avantajı nedir?**  
   *Cevap:* Büyük bir tabloyu (5M iş ilanı) küçük bir boyut tablosuyla (`6.871` şirketlik sektör tablosu) birleştirirken kullanılır. Küçük tablo tüm executorlara kopyalandığı için 5 milyon satır ağ üzerinden Shuffle edilmez (`0.68s` vs `1.87s`).

7. **Soru: Zaman analizinde neden sadece ilan sayısı (`COUNT`) değil, `demand_share_pct` kullandınız?**  
   *Cevap:* Çeyrekler arasında toplam ilan sayısı değişir. Bir becerinin mutlak adedi toplam hacim arttığı için artıyor görünebilir; çeyrek toplamına bölerek gerçek talep payı değişimini ölçtük.

8. **Soru: Window fonksiyonlarından hangilerini kullandınız?**  
   *Cevap:* `LAG` (bir önceki çeyreğe göre büyüme oranı), `AVG OVER (ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` (3 çeyrek hareketli ortalama) ve `DENSE_RANK` (yıllık sıralama değişimi).

9. **Soru: Logistic Regression neden Naive Bayes'ten daha yüksek doğruluk verdi (%91.99 vs %77.45)?**  
   *Cevap:* Naive Bayes tüm kelimelerin birbirinden bağımsız olduğunu varsayar. Logistic Regression ise TF-IDF özellik ağırlıklarını sınıflar arası ortak korelasyonları dikkate alarak optimize ettiği için çok sınıflı metin sınıflandırmada daha başarılıdır.

10. **Soru: TF-IDF ve L2 Normalizasyonu ne işe yarıyor?**  
    *Cevap:* IDF çok sık geçen sıradan kelimelerin ağırlığını düşürür, L2 normalizasyonu ise kısa ve uzun iş ilanlarını aynı birim vektör ölçeğine getirir.

11. **Soru: K-Means kümelemede kaç küme seçtiniz ve en yüksek maaşlı küme hangisi çıktı?**  
    *Cevap:* `k=5, 6, 8` ve Bisecting K-Means'i Silhouette ile kıyasladık; 6 meslek yapısıyla uyumlu yorumlanabilirliği en net `k=6` oldu. En yüksek ortalama maaş **Databricks + Apache Spark + Scala + Çoklu Bulut** kümesinde (**\$199.036**) çıktı.

12. **Soru: Çekirdek sayısını 1'den 16'ya çıkarınca neden tam 16 kat hızlanmadı (~2.1x oldu)?**  
    *Cevap:* **Amdahl Yasası** nedeniyle: seri yürütülen driver adımları, paylaşılan disk G/Ç bant genişliği ve shuffle senkronizasyonu doğrusal 16x hızlanmayı sınırlar.

13. **Soru: Pandas ile PySpark arasındaki fark deneyinizde nasıl çıktı?**  
    *Cevap:* 5M satırda Pandas tek çekirdekte `112.37 sn` sürerken ve `8.5 GB` RAM'e çıkarken, PySpark 16 izlekle `19.90 sn` (**5.65x hızlı**) sürdü.

14. **Soru: Canlı demo (Sekme 4) sunum sırasında arkada Spark'ı yeniden başlatıyor mu?**  
    *Cevap:* Hayır! Aşama 4'te eğitilen Spark MLlib modelinin kelime hazinesi, IDF vektörleri, Logistic Regression katsayıları ve K-Means merkezleri `live_predictor.json` olarak dışa aktarıldı. Web arayüzü aynı matematiksel TF-IDF + Softmax hesabını milisaniyeler içinde yapar.

15. **Soru: Bu projede tüm grup üyeleri nasıl katkı sağladı?**  
    *Cevap:* Mimari uçtan uca tek bir boru hattı olarak kurgulandı; her modül bir öncekinin çıktısını kullanıyor (Stage 1 -> Stage 2 -> Stage 3 & 4 -> Stage 5 & Dashboard) ve herkes kendi odak modülünün yanı sıra tüm boru hattının mantığına hakim.
