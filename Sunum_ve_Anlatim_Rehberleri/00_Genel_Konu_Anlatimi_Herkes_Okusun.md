# Proje 12 — Herkes İçin Genel Konu Anlatımı ve Büyük Resim Rehberi

> **Bu dosya kimin için?** 5 ekip arkadaşının tamamı (`Mert`, `Serdar`, `Taha`, `Ele`, `Mulham`) içindir.  
> Hoca derste *"Herkes projenin tamamına hakim olacak"* dediği için, kendi konuna çalışmadan önce bu dosyayı **10 dakikada** okuman yeterli.  
>
> **Sunum Arayüzü Nasıl Çalışır?**  
> 120 kişilik sınıfta projeksiyondan rahat okunması için arayüz aydınlık, büyük puntolu ve tek sütunlu geniş grafiklerle tasarlandı. Ana başlık ve 4 KPI özeti yalnızca **1. bölümün başında** görünür; sol paneldeki ekip butonlarından veya bölüm sonlarındaki **Sonraki ➡️** butonundan geçiş yaptığında yeni bölüm otomatik olarak sayfanın **en başından** açılır. Ekranda sadece terimler için 1 cümlelik kısa hatırlatma kartları vardır; detaylı sözel anlatımı aşağıdaki ve kendi bireysel rehberindeki notlardan yapacaksınız. (10 sınav sorusu ise ayrı Word dosyası `Teslim_Belgeleri/Proje12_10_Sinav_Sorusu.docx` olarak hazırlanmıştır.)

---

## 1. Projemiz Tek Cümlede Nedir?
Gerçek açık kaynak iş ilanlarını **Apache Spark (PySpark)** üzerinde **5 milyon kayda** ölçekleyip içlerinden **83 teknik beceriyi** çıkaran, **zaman içinde hangi teknolojilerin yükselişte olduğunu** Window fonksiyonlarıyla bulan, **makine öğrenmesiyle** meslek tahmini/kümeleme yapan ve **büyük veri performansını** (CSV vs Parquet, Pandas vs PySpark, Paralellik) ölçen uçtan uca bir Büyük Veri Analitiği sistemidir.

**Araştırma Sorumuz:** *"Hangi teknik yetkinliklerin talebi zaman içinde artıyor?"*

---

## 2. 5 Aşama Birbirine Nasıl Bağlanır? (Zincir Mantığı)

1. **Mert (Aşama 1 — Veri Mühendisliği):** İnternetten 3 gerçek açık kaynak iş ilanı veri setini alır (2023, 2024, 2025–2026), temizler, meslek alanlarını etiketler ve PySpark ile **100 bin, 1 milyon ve 5 milyon** satırlık CSV + Parquet dosyalarını üretir. *(Ham maddeyi hazırlar.)*
2. **Serdar (Aşama 2 — Dağıtık NLP):** Mert'in ürettiği 5 milyon ilanın başlık ve açıklama metinlerini Spark içinde temizler ve **83 teknik beceriyi** (`Python`, `SQL`, `AWS`, `LLM`, `Kubernetes`, `C++`, `C#` vb.) çıkarır. *(Ham metinden yapısal beceri listesi çıkarır.)*
3. **Taha (Aşama 3 — Spark SQL & Window):** Serdar'ın çıkardığı becerileri şirketlerin sektör tablosuyla birleştirir (**Broadcast Join**). Çeyrekler arasında (`2023-Q1` → `2026-Q2`) hangi becerinin talep payının arttığını Spark **Window** fonksiyonlarıyla (`LAG`, hareketli ortalama, `DENSE_RANK`) hesaplar. *(Araştırma sorumuzun cevabını verir.)*
4. **Ele (Aşama 4 — Spark MLlib):** Temiz metin ve becerilerden **TF-IDF** vektörleri çıkarır; yeni bir ilan geldiğinde meslek alanını tahmin eden **Logistic Regression (%91.99 doğruluk)** modelini ve ilanları 6 gruba ayıran **K-Means** kümeleme modelini eğitir. *(Sisteme yapay zeka / tahmin gücü katar.)*
5. **Mulham (Aşama 5 — Performans Deneyleri & Web Sunum):** Tüm sistemin **100K → 1M → 5M** ölçeklerinde, **CSV vs Parquet**, **Pandas vs PySpark**, **çekirdek sayısı (`local[1..16]`)** ve **Join stratejisi** hızlarını ölçer, *"Neden böyle sonuç verdi?"* sorusunu açıklar ve hepimizin sunacağı bu **Web Dashboard** arayüzünü oluşturur.

---

## 3. Bilmeniz Gereken 10 Temel Kavram (Sözlük)

- **PySpark (`local[*]`):** Apache Spark'ın Python arayüzüdür. `local[*]` bilgisayarımızdaki **16 mantıksal CPU izleğinin tamamını** paralel kullanır.
- **Apache Parquet (Snappy):** Veriyi satır satır değil **sütun sütun (columnar)** saklar. Bu sayede hem diskte **%51.2 daha az yer** kaplar hem de sadece seçilen sütunları okuduğu için (**Column Pruning**) CSV'den **15–17 kat hızlı** çalışır.
- **Partition Pruning:** Veriyi `year=2023, 2024, 2025, 2026` klasörlerine bölünce `year >= 2025` sorgusunda Spark'ın eski yıl klasörlerini hiç açmamasıdır.
- **Python UDF vs Native JVM:** Python UDF her satırı JVM'den Python'a taşıdığı için yavaştır. Biz **Native Spark fonksiyonları** (`split`, `array_intersect`, `regexp_extract_all`) kullandık.
- **BroadcastHashJoin vs SortMergeJoin:** Küçük tabloyu (`6.871` şirket) tüm işçilere kopyalamak (Broadcast), 5 milyon satırın ağ/diskte karıştırılmasını (**Shuffle**) önler (`0.68 sn` vs `1.87 sn`).
- **Spark Window (`LAG`, `DENSE_RANK`):** Satırları gruplamadan (tek satıra düşürmeden) bir önceki çeyrekle karşılaştırma veya yıl içi sıralama yapmamızı sağlar.
- **TF-IDF + L2 Normalizasyonu:** Sık geçen sıradan kelimelerin ağırlığını düşürüp teknik terimleri öne çıkaran, uzun/kısa ilanları aynı ölçeğe getiren metin sayısallaştırma yöntemidir.
- **Denetimli vs Denetimsiz Öğrenme:** `Logistic Regression` önceden etiketli meslekleri tahmin eder (denetimli); `K-Means` etiketsiz veride benzer becerileri kendi gruplar (denetimsiz).
- **Amdahl Yasası:** Çekirdek sayısını 1'den 16'ya çıkarsak bile seri adımlar ve disk G/Ç paylaşımı yüzünden hızlanma sonsuza kadar doğrusal artmaz (~2.1x'te doyar).
- **Throughput (Satır/sn):** Saniyede işlenen kayıt sayısıdır. Büyük veride sabit JVM başlangıç maliyeti milyonlarca satıra bölündüğü için throughput 100K'dan 1M/5M'ye geçerken ~2 katına çıkar (`4.463` → `~8.250 satır/sn`).

---

## 4. Hoca Farklı Bir Üyeye Sorarsa: 15 Hızlı Soru–Cevap

1. **Veriler gerçek mi?** Evet, HuggingFace'deki 3 gerçek açık kaynak veri setinden (`LinkedIn 2023`, `LinkedIn 2024`, `NA Tech 2025-2026`) süzülen **34.588 gerçek teknik ilan**, zaman ve trend dağılımı korunarak 5M'ye ölçeklendi.
2. **Araştırma sorunuzun cevabı ne çıktı?** Talebi oransal olarak en hızlı artan teknolojiler **LLM (+%11.347)**, **Computer Vision (+%4.973)**, **Databricks (+%3.952)**, **Terraform (+%2.912)** ve **Kubernetes (+%2.772)**; gerileyenler ise **Oracle DB**, **Excel** ve **Angular** oldu.
3. **5M ilanda en popüler 3 beceri hangisi?** **Python (%13.19)**, **SQL (%10.10)**, **AWS (%8.53)**.
4. **Parquet neden CSV'den 15 kat hızlı?** Sütun bazlı okuma (**Column Pruning**), istatistikle blok atlama (**Predicate Pushdown**) ve Snappy sıkıştırma sayesinde.
5. **5M'de PySpark mı Pandas mı kazandı?** PySpark `19.90 sn`, Pandas `112.37 sn` (**PySpark 5.65 kat hızlı**).
6. **Join'de neden Broadcast seçtiniz?** 5M satırda Shuffle maliyetini sıfırladığı için **2.76 kat** (`0.68s` vs `1.87s`) hız sağladı.
7. **Sınıflandırmada hangi model daha iyi çıktı?** **Multinomial Logistic Regression (%91.99 doğruluk, 0.9185 F1)**, Naive Bayes'ten (%77.45) çok daha başarılı oldu.
8. **K-Means'te en çok maaş alan küme hangisi?** **Databricks + Apache Spark + Scala + Çoklu Bulut** kümesi (**\$199.036**).
9. **Canlı demo Spark'ı her tuşta yeniden mi çalıştırıyor?** Hayır, Spark MLlib'in eğittiği kelime sözlüğü, IDF ve katsayı ağırlıkları `live_predictor.json` olarak kaydedildi; arayüz aynı hesabı milisaniyede yapıyor.
10. **C++ ve Go gibi kelimeleri nasıl hatasız yakaladınız?** `C++`, `C#`, `.NET` noktalama silinmeden önce özel tokena (`cpp_lang`, `csharp_lang`, `dotnet_fw`) çevrildi; `Go` ve `R` sadece yanlarında teknik bağlam kelimeleri varsa sayıldı.
11. **Neden sunumda mutlak ilan sayısı yerine `%` oran (`demand_share_pct`) kullandınız?** Çeyrekler arası toplam ilan adedi değiştiği için gerçek yükselişi ancak dönem içi pay (%) gösterir.
12. **100K'dan 5M'ye çıkınca sistem çöktü mü?** Hayır, 32 GB RAM'li makinede tepe bellek `8.13 GB`'ta kalarak `607.4 sn`'de sorunsuz tamamlandı.
13. **Web arayüzü veriyi nasıl bu kadar hızlı açıyor?** 5 milyon satırın ön-işleme ve Spark hesaplamaları pipeline ile önceden `artifacts/` klasörüne özetlendi; arayüz doğrudan bu sonuçları ve canlı tahmin modelini kullanıyor.
14. **Ekip olarak nasıl çalıştınız?** Herkes tüm mimariyi birlikte tasarlayıp onayladı, tek bütünleşik boru hattı üzerinden herkesin kendi uzmanlık alanını derinleştirerek sunacağı bir yapı kurduk.
15. **Projeyi yeniden baştan çalıştırmak istersek?** Tek komutla `python run_pipeline.py` tüm 5 aşamayı 100K/1M/5M için yeniden çalıştırır.
