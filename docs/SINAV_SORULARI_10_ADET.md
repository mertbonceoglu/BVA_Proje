# Proje 12 — Çoktan Seçmeli 10 Sınav Sorusu (5 Seçenekli)

**Proje:** Büyük Ölçekli İş İlanları ve Beceri Analizi  
*(Not: Bu sorular proje yönergesindeki zorunlu "Proje ile alakalı çoktan seçmeli 5 seçenekli 10 sınav sorusu hazırlanacaktır" maddesi kapsamında hazırlanmıştır ve aynı zamanda Web Dashboard'un 6. Sekmesinde etkileşimli olarak yer almaktadır.)*

---

### Soru 1
Büyük ölçekli iş ilanlarından teknik beceri çıkarımı yaparken PySpark'ta Python UDF yerine Native JVM fonksiyonlarının (`split`, `array_intersect`, `regexp_extract_all`) tercih edilmesinin temel nedeni nedir?
- A) Python UDF'lerin yalnızca tek satırlı CSV dosyalarında çalışabilmesi
- B) JVM ile Python worker süreçleri arasındaki satır bazlı serileştirme (Pickle/Arrow) darboğazını ortadan kaldırarak Catalyst Optimizer tarafından doğrudan optimize edilebilmesi
- C) Native Regex fonksiyonlarının otomatik olarak K-Means kümeleme yapması
- D) Python UDF'lerin Parquet dosyalarını okuyamaması
- E) Native Regex ifadelerinin GPU üzerinde CUDA çekirdekleriyle çalışması

### Soru 2
Projemizde 5 milyon iş ilanı içeren büyük tabloyu 6.871 satırlık `company_sectors` boyut tablosu ile birleştirirken `BroadcastHashJoin` (0.677 sn) stratejisinin `SortMergeJoin` (1.870 sn) stratejisine kıyasla 2.76 kat hızlı olmasının temel sebebi nedir?
- A) BroadcastHashJoin'in 5 milyon satırlık büyük tabloyu sürücü (driver) belleğine toplaması
- B) Küçük boyut tablosunun tüm executor düğümlerine kopyalanmasıyla 5 milyon satırlık büyük tablo için ağ/disk üzerinden Shuffle (karıştırma ve sıralama) maliyetinin sıfırlanması
- C) SortMergeJoin'in yalnızca CSV formatıyla çalışabilmesi
- D) BroadcastHashJoin'in Parquet sıkıştırmasını devre dışı bırakması
- E) SortMergeJoin'in Window fonksiyonlarıyla uyumlu olmaması

### Soru 3
Araştırma sorumuz olan *"Hangi teknik yetkinliklerin talebi zaman içinde artıyor?"* analizinde çeyreklik ham ilan sayıları yerine `demand_share_pct` (dönem içi talep payı %) ve Spark `Window` fonksiyonu (`LAG`, 3 çeyrek hareketli ortalama) kullanılmasının nedeni nedir?
- A) Çeyrekler arasında toplam ilan hacmi değişebileceğinden mutlak sayıların yanıltıcı olabilmesi; oransal pay ve Window LAG/hareketli ortalama ile gerçek yapısal büyüme hızının ölçülebilmesi
- B) Spark SQL'de `COUNT(*)` fonksiyonunun `GROUP BY` ile kullanılamaması
- C) Window fonksiyonlarının veriyi otomatik olarak 100K satıra küçültmesi
- D) `LAG` fonksiyonunun eksik maaş verilerini doldurmak için zorunlu olması
- E) Hareketli ortalamanın dosya boyutunu küçültmesi

### Soru 4
Aynı 5 milyon iş ilanı verisi CSV (4.599 MB) ve Apache Parquet Snappy (2.246 MB) formatlarında saklandığında Parquet'nin diskte %51.2 daha az yer kaplaması ve seçici sütun sorgularında 15.1 kat hızlı (4.194 sn vs 0.278 sn) çalışmasının nedeni hangi iki özelliğin birleşimidir?
- A) Satır bazlı metin kodlaması ve şemasız depolama
- B) Sütun bazlı (Columnar) depolama sayesinde Column Pruning (yalnızca seçilen sütunları okuma) + sayfa istatistikleriyle Predicate Pushdown ve sütun içi yüksek sıkıştırma
- C) Parquet dosyalarının yalnızca 1 çekirdek ile okunması
- D) CSV dosyalarının UTF-8 desteklememesi
- E) Parquet'nin tüm metin sütunlarını otomatik silmesi

### Soru 5
Yıla göre bölümlenmiş (`partitionBy('year')`) Parquet yapısında `year >= 2025` filtresi verildiğinde Spark'ın eski yıllara (`2023`, `2024`) ait klasörleri diskten hiç okumamasına ne ad verilir?
- A) Broadcast Join
- B) Tokenization
- C) Partition Pruning (Bölüm Budaması)
- D) One-Hot Encoding
- E) Gradient Descent

### Soru 6
Projemizde iş ilanı metinlerinden beceri çıkarımı yapılırken `C++`, `C#`, `.NET`, `CI/CD` gibi ifadelerin noktalama temizliğinden ÖNCE özel tokenlara (`cpp_lang`, `csharp_lang`, `dotnet_fw`, `cicd`) dönüştürülmesinin ve `Go` / `R` dilleri için bağlam kontrolü yapılmasının amacı nedir?
- A) Spark MLlib'in büyük harf okuyamaması
- B) Noktalama temizliği sırasında `+`, `#`, `.` karakterlerinin kaybolmasını önlemek ve İngilizce metinlerdeki sıradan `go`/`r` harflerinin yanlış pozitif (false positive) üretmesini engellemek
- C) CSV dosyalarının özel karakterleri şifrelemesi
- D) Naive Bayes algoritmasının sadece alt tire (`_`) kabul etmesi
- E) Disk alanından %50 tasarruf sağlamak

### Soru 7
Spark MLlib sınıflandırma ve kümeleme boru hattında `CountVectorizer` sonrasında `IDF` ve `Normalizer(p=2.0)` (L2 normalizasyonu) uygulanmasının temel katkısı nedir?
- A) İlan metinlerini Türkçeden İngilizceye çevirmek
- B) Her ilanda geçen genel kelimelerin ağırlığını azaltıp ayırt edici teknik terimleri öne çıkarmak ve uzun/kısa ilanlar arasındaki vektör uzunluğu farkını L2 normuyla dengelemek
- C) Test veri setini eğitim veri setine eklemek
- D) Sınıf etiketlerini rastgele değiştirmek
- E) İşlemci çekirdek sayısını 16'dan 1'e düşürmek

### Soru 8
100 bin, 1 milyon ve 5 milyon kayıtlı benchmark deneylerinde veri hacmi büyüdükçe PySpark (`19.895 sn`) ile tek süreçli Pandas (`112.366 sn`) arasındaki hız farkının 5.65 kata çıkmasının temel nedeni nedir?
- A) Pandas'ın 100K satırda disk kullanmaması, 5M satırda ise yalnızca Python 2 kullanması
- B) Pandas'ın CPython'da tek iş parçacığı üzerinde metin regex işlemlerini sıralı yürütüp yüksek bellek tüketmesine karşın, PySpark'ın işi 16 iş parçacığına paralel bölerek sabit başlangıç maliyetini milyonlarca satırda amortize etmesi
- C) PySpark'ın 100K veride Parquet okuyamaması
- D) Pandas'ın regex desteklememesi
- E) PySpark'ın veriyi internete yükleyip işlemesi

### Soru 9
Aşama 4'te eğitilen denetimli sınıflandırma modeli (`LogisticRegression`, %91.99 doğruluk) ile denetimsiz kümeleme modeli (`K-Means`, k=6) arasındaki temel fark hangi seçenekte doğru verilmiştir?
- A) Logistic Regression etiketsiz veriyi gruplar; K-Means meslek etiketlerini ezberler
- B) Logistic Regression önceden etiketlenmiş `role_category` sınıflarını Accuracy/F1 ile tahmin etmeyi öğrenirken; K-Means etiket kullanmadan ilanları beceri benzerliklerine göre doğal kümelere ayırır
- C) Her iki algoritma da yalnızca sayısal maaş sütunuyla çalışır
- D) K-Means sadece 2 sınıf üretebilir
- E) Logistic Regression test verisi olmadan eğitilemez ve değerlendirilemez

### Soru 10
Paralellik deneyinde `local[1]`'den `local[16]`'ya çıkıldığında hızlanmanın (Speedup) ideal doğrusal çizgi olan `16x` yerine ~`2.1x` düzeyinde doymasının (Amdahl Yasası etkisi) nedeni aşağıdakilerden hangisidir?
- A) CPU çekirdeklerinin sayısının artmasının veriyi bozması
- B) Disk G/Ç (I/O) bant genişliği paylaşımı, görev dağıtım/Shuffle senkronizasyonu ve seri yürütülen sürücü (driver) adımlarının toplam süre içinde pay tutması
- C) Spark'ın 8 çekirdekten fazlasını kullanamaması
- D) Parquet dosyalarının sıkıştırmasının bozulması
- E) OpenJDK 17'nin çoklu iş parçacığını engellemesi

---

## Cevap Anahtarı ve Kısa Açıklamalar

| Soru | Doğru Cevap | Açıklama |
| :---: | :---: | :--- |
| **1** | **B** | Python UDF JVM-Python serileştirmesi yapar; Native JVM fonksiyonları Catalyst planında paralel çalışır. |
| **2** | **B** | Küçük boyut tablosunun broadcast edilmesi 5M satırlık ana tablonun Shuffle edilmesini önler. |
| **3** | **A** | Dönemsel toplam ilan sayısı değiştiği için oransal pay (`demand_share_pct`) ve Window `LAG`/hareketli ortalama gerçek trendi yakalar. |
| **4** | **B** | Parquet sütun bazlı depolama, Column Pruning, Predicate Pushdown ve yüksek sıkıştırma sağlar. |
| **5** | **C** | `partitionBy('year')` yapısında filtreye uymayan klasörlerin atlanması Partition Pruning'dir. |
| **6** | **B** | `+`, `#`, `.` sembollerini korumak ve sıradan İngilizce `go`/`r` kelimelerini elemek içindir. |
| **7** | **B** | IDF ayırt ediciliği artırır, L2 normalizasyonu ise ilan uzunluğu farkını dengeler. |
| **8** | **B** | PySpark çok çekirdekli paralel yürütme ile 5M satırda tek iş parçacıklı Pandas'ı 5.65x geride bırakır. |
| **9** | **B** | Logistic Regression denetimli sınıflandırma, K-Means ise denetimsiz kümeleme yöntemidir. |
| **10** | **B** | Amdahl Yasası gereği I/O paylaşımı ve shuffle senkronizasyonu doğrusal 16x hızlanmayı sınırlar. |
