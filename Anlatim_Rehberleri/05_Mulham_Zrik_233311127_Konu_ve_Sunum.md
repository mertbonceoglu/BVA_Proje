# Öğrenci 5 Konu ve Sunum Rehberi — Mulham Zrık (233311127)

**Sunumdaki Bölümün:** `5️⃣ Benchmark` (Kodu: `src/stage5_benchmarks.py` ve `app.py`)  
**Hedef Süre:** ~3 Dakika (Final + Neden-Sonuç Yorumları)

---

## 1. Önce Konuyu Öğren: Senin Kısmın Ne İşe Yarıyor?

Hoca yönergede büyük harflerle şunu istiyor: **"Sonuçta yalnızca 'çalıştı' değil, neden böyle sonuç verdiği yorumlanmalı."**  
İşte Büyük Veri Analitiği dersinin kalbi olan **nicel deneyler, karşılaştırmalar ve neden-sonuç yorumları** senin bölümündedir!

Toplam **4 büyük performans deneyi** yürüttün (tüm sayılar aynı bilgisayarda ölçülmüş gerçek deney sonuçlarıdır):

1. **Deney 1 — Ölçek Deneyi (`100 Bin` vs `1 Milyon` vs `5 Milyon` Kayıt):**
   - `100 Bin`: **22.41 sn** (`4.463 satır/sn`, `1.708 MB` RAM)
   - `1 Milyon`: **120.92 sn** (`8.270 satır/sn`, `4.312 MB` RAM)
   - `5 Milyon`: **607.44 sn** (`8.231 satır/sn`, `8.132 MB` RAM)
   - **Neden?** 100K'dan 1M'ye veri **10 kat** artmasına rağmen süre sadece **5.4 kat** arttı ve verimlilik (throughput) `4.463 → 8.270 satır/sn`'ye fırladı! Çünkü Spark'ın sabit JVM görev planlama ve Catalyst derleme maliyeti milyonlarca satıra bölünerek **amortize olur**. 1M'den 5M'ye ise throughput sabit kalıp süre tam doğrusal (`5x`) ölçeklenir.
2. **Deney 2 — Depolama Formatı (`CSV` vs `Parquet Snappy` vs `Year-Partitioned Parquet`):**
   - 5 Milyon kayıtta **CSV: 4.599 MB (~4.6 GB)** iken **Parquet: 2.246 MB (%51.2 disk tasarrufu)**.
   - 5 Milyon seçici sorgu (`year >= 2025` ve sadece 3 sütun): **CSV 4.19 sn** vs **Parquet 0.28 sn (15.1x hızlı!)**.
   - 5 Milyon tam tarama (`Full Scan`): **CSV 4.45 sn** vs **Parquet 0.26 sn (17.2x hızlı!)**.
   - **Neden?**
     - CSV satır bazlıdır: sadece maaş ortalaması alsan bile 850 karakterlik `description` metnini her satırda okuyup ayrıştırmak zorundadır.
     - Parquet **sütun bazlı (columnar)** + Snappy sıkıştırmalıdır: istemediğimiz `description` sütunu diskten hiç okunmaz (**Column Pruning**) ve sayfa istatistikleriyle ilgisiz bloklar atlanır (**Predicate Pushdown**).
     - `Year-Partitioned Parquet` ise `year >= 2025` filtresinde `year=2023, 2024` klasörlerini hiç açmaz (**Partition Pruning**); ancak çoklu küçük alt klasör metadata taraması yüzünden 5M'de tek katmanlı 16-parçalı Parquet ile çok yakın (`0.39 sn` vs `0.28 sn`) sonuç vermiştir.
3. **Deney 3 — Pandas (Tek İşlem) vs PySpark (16 İzlek):**
   - `100K`: PySpark `0.96 sn` vs Pandas `2.28 sn` (**2.38x**)
   - `1M`: PySpark `4.68 sn` vs Pandas `21.84 sn` (**4.66x**)
   - `5M`: PySpark `19.90 sn` vs Pandas `112.37 sn` (**5.65x hızlı!** — ayrıca Pandas 5M'de `8.5 GB` RAM tüketirken PySpark `5.27 GB` ile tamamladı).
   - **Neden?** Pandas CPython'da tek iş parçacığı üzerinde regex taramasını sırayla yürütür; PySpark ise 16 CPU izleğine paralel dağıtır.
4. **Deney 4 — Paralellik (`local[1..16]`) ve Join Stratejisi:**
   - **Paralellik:** `local[1]` (`2.76s`) → `local[4]` (`1.27s`, **2.18x**) → `local[8]` (`1.47s`, `1.88x`) → `local[16]` (`1.32s`, **2.10x**).
     - **Neden 16x değil?** **Amdahl Yasası!** 4 izlekten sonra CPU artık beklemez; darboğaz **disk G/Ç (I/O) bant genişliği paylaşımı ve shuffle senkronizasyonuna** kaydığı için hızlanma ~2.1x seviyesinde doyar.
   - **Join Stratejisi (5M satır × 6.871 şirket):** `BroadcastHashJoin` (`0.68 sn`) vs `SortMergeJoin` (`1.87 sn` — **2.76x hızlı!**).
     - **Neden?** BroadcastJoin 5 milyon satırın ağ/disk üzerinden yeniden dağıtılıp sıralanmasını (**Shuffle**) tamamen önler.

---

## 2. Ekrana Bakarak Derste Ne Anlatacaksın? (Adım Adım)

> Projeksiyonda **Bölüm 5 (`5️⃣ Benchmark`)** açıkken şu sırayla konuş (her deneyin altında büyük sarı **💡 Terim & Neden-Sonuç** kutusu hazır duruyor; o kutuları işaret ederek anlat):

1. **Deney 1 — Ölçek Grafikleri (`100K · 1M · 5M`) + `Throughput & JVM Amortizasyonu`:**
   - *"100 binden 5 milyon kayda ölçekledik. İkinci grafikte gördüğünüz gibi 100K'da saniyede 4.463 satır işlerken, 1M ve 5M'de ~8.250 satır/sn'ye çıktık. Nedeni: Spark'ın sabit JVM ve planlama maliyeti büyük veride milyonlarca satıra bölünerek amortize oldu."*
2. **Deney 2 — CSV vs Parquet Grafikleri + `Column Pruning & Predicate Pushdown`:**
   - *"Parquet diskte **%51.2** daha az yer kapladı (4.599 MB → 2.246 MB) ve seçici sorguda CSV'den **15.1 kat**, tam taramada **17.2 kat** hızlı çalıştı. Nedeni: Sütun bazlı depolama sayesinde 850 karakterlik metin sütununu hiç okumadan (**Column Pruning**) sadece gereken 3 sütunu çekmemizdir."*
3. **Deney 3 — Pandas vs PySpark Grafiği + `Tek Çekirdek vs Dağıtık Paralellik`:**
   - *"5 milyon satırda tek çekirdekli Pandas **112.4 saniye** sürerken PySpark **19.9 saniyede** (**5.65 kat hızlı**) bitirdi ve daha az bellek tüketti."*
4. **Deney 4 — Paralellik (`local[1..16]`) ve Join Grafikleri + `Amdahl Yasası & Shuffle Maliyeti`:**
   - *"Çekirdek sayısını 1'den 16'ya çıkardığımızda hızlanma 4 çekirdekte **2.18x** ile tepe yapıp doydu; çünkü Amdahl Yasası gereği disk G/Ç paylaşımı ve shuffle senkronizasyonu doğrusal 16x'i sınırlar."*
   - *"Son grafikte ise 5M satırda **BroadcastHashJoin** (`0.68 sn`), Shuffle yapan **SortMergeJoin**'den (`1.87 sn`) **2.76 kat** hızlı çalıştı. Projemizin kodları Git'te, teknik raporumuz ve 10 sınav sorusu da Word/Markdown belgeleri olarak hazır. Dinlediğiniz için teşekkür ederiz, sorularınızı alabiliriz."*

---

## 3. Sana Gelebilecek 4 Özel Soru ve Cevabı

- **Soru 1: `local[8]` neden `local[4]`'ten azıcık daha yavaş (`1.47s` vs `1.27s`) çıktı?**  
  *Cevap:* Bu sorgu 5M Parquet verisi üzerinde görece kısa (~1.3 sn) bir disk+shuffle sorgusu olduğu için, 8 ve 16 izlekte 16/32 görev arası thread bağlam değiştirme (context switch) ve eşzamanlı disk okuma rekabeti milisaniyelik ek yük getiriyor. Daha ağır CPU-yoğun işlemlerde (ör. Stage 2 NLP) 16 izlek tam kapasite fark yaratıyor.
- **Soru 2: Year-Partitioned Parquet neden normal Parquet'ten biraz yavaş (`0.39s` vs `0.28s`) kaldı?**  
  *Cevap:* Veri 2023–2026 arası sadece 4 yıla bölündüğü ve filtre `year >= 2025` ile 2 yılı (yaklaşık yarısını) kapsadığı için, iki ayrı alt dizindeki çoklu küçük dosya footer okuma maliyeti normal 16-parçalı Parquet'in çok hızlı (`0.28s`) taramasıyla başa baş geldi. 100+ günlük partisyonda fark daha belirgin olur.
- **Soru 3: Broadcast Join ne zaman tehlikelidir / kullanılmaz?**  
  *Cevap:* Birleştirilen ikinci tablo da çok büyükse (ör. gigabaytlarca), tüm executorların RAM'ine kopyalanması `OutOfMemoryError` hatasına yol açar; o durumda `SortMergeJoin` gerekir.
- **Soru 4: Bu web sunum arayüzü (`app.py`) nasıl çalışıyor?**  
  *Cevap:* Tüm Spark aşamaları sonuçları `artifacts/` altına Parquet ve JSON olarak kaydeder; Streamlit + Plotly arayüzü bu sonuçları ve MLlib ağırlıklarını okuyarak saniyeler içinde interaktif ve projeksiyona uygun büyük grafikler üretir.
