# Öğrenci 4 Konu ve Sunum Rehberi — Ele Hashash (233311103)

**Sunumdaki Bölümün:** `4️⃣ MLlib & Demo` (Kodu: `src/stage4_mllib_models.py`)  
**Hedef Süre:** ~3 Dakika

---

## 1. Önce Konuyu Öğren: Senin Kısmın Ne İşe Yarıyor?

İlk 3 aşama geçmiş veriyi temizledi, becerileri çıkardı ve trendleri saydı. Senin bölümün ise projeye **Makine Öğrenmesi (Spark MLlib)** ekler:
1. **Denetimli Sınıflandırma (Supervised):** Yeni, etiketsiz bir iş ilanı metni geldiğinde bu ilanın 6 bilişim alanından hangisine ait olduğunu (*Veri Bilimi & AI*, *Backend*, *Cloud/DevOps*, *Frontend/Mobil*, *Siber Güvenlik*, *BT/QA*) otomatik tahmin etmek.
2. **Denetimsiz Kümeleme (Unsupervised):** Hiç etiket kullanmadan ilanları beceri benzerliklerine göre doğal gruplara ayırmak.

Teknik akış şöyle işler:
1. **Metin Vektörleştirme (TF-IDF Boru Hattı):**
   - `RegexTokenizer` (metni kelimelere böler) → `StopWordsRemover` (*the, and, with* gibi gereksiz İngilizce kelimeleri atar) → `CountVectorizer(vocabSize=2000)` (en sık 2.000 teknik/anlamlı kelimeyi sayar) → `IDF` (her ilanda geçen sıradan kelimelerin ağırlığını düşürür) → `Normalizer(p=2.0)` (uzun ve kısa ilanları L2 normuyla aynı uzunluğa dengeler).
2. **İki Modelin Karşılaştırılması (1.000.000 Kayıt: 800K Eğitim / 200K Test):**
   - **Multinomial Logistic Regression:** **%91.99 Doğruluk**, **0.9185 F1 Skoru** (Eğitim: `12.34 sn`).
   - **Multinomial Naive Bayes:** **%77.45 Doğruluk**, **0.7567 F1 Skoru** (Eğitim: `1.76 sn`).
   - *Neden Logistic Regression çok daha başarılı oldu?* Naive Bayes tüm kelimelerin birbirinden tamamen bağımsız olduğunu varsayar. Logistic Regression ise kelimeler arası ortak ilişkileri (ör. `PyTorch + LLM + Python` birlikteliğini) ağırlık matrisiyle öğrendiği için çok sınıflı metinlerde çok daha yüksek başarı verir.
   - **5M Batch Çıkarım:** Eğittiğimiz modeli **5.000.000** ilanın tamamına uyguladık ve `222.71 sn`'de (**22.451 ilan/sn**) dağıtık tahmin aldık.
3. **K-Means (`k=6`) & Bisecting K-Means & PCA Kümeleme:**
   - $k \in \{5, 6, 8\}$ ve `Bisecting K-Means` algoritmalarını **Silhouette (Cosine)** skoruyla test ettik. Yorumlanabilir 6 ana profil için $k=6$ seçtik.
   - **En çarpıcı keşif:** Kümeler arasında en yüksek maaş ortalaması **Küme 3: Databricks + Apache Spark + Scala + Çoklu Bulut** kümesinde (**\$199.036**) çıktı! Onu **Kubernetes + Terraform + Linux + Docker** kümesi (**\$173.203**) ve **AI / LLM / ML** kümesi (**\$168.201**) izledi.
   - 2.000 boyutlu beceri vektörlerini görselleştirebilmek için Spark **`PCA(k=2)`** ile 2 boyuta indirdik.
4. **Canlı Demo Sırrı (`live_predictor.json`):**
   - Sunum sırasında her butona bastığımızda Spark JVM'i yeniden başlatmak 15 saniye bekletirdi. Bunun yerine Spark MLlib'in öğrendiği kelime hazinesi, IDF ve Logistic Regression katsayılarını `live_predictor.json` dosyasına aktardık. Web arayüzü birebir aynı TF-IDF + Softmax hesabını **milisaniyeler içinde** yapar!

---

## 2. Ekrana Bakarak Derste Ne Anlatacaksın? (Adım Adım)

> Projeksiyonda **Bölüm 4 (`4️⃣ MLlib & Demo`)** açıkken şu sırayla konuş:

1. **Üstteki 3 Büyük Başarı Kartı ve 3 Kavram Kartı:**
   - *"1 milyon iş ilanı üzerinde (%80 eğitim, %20 test) Spark MLlib ile iki model eğittik: **Logistic Regression %91.99 doğruluk (0.919 F1)** alarak Naive Bayes'i (%77.45) geçti. Ayrıca eğittiğimiz modeli **5 milyon ilanın tamamına** saniyede **22.451 ilan** hızıyla uyguladık."*
   - Hemen altındaki 3 kavram kartını kısaca açıkla: **TF-IDF + L2 Normalizasyonu**, **Logistic Regression vs Naive Bayes** farkı ve **K-Means & PCA**.
2. **Grafik 1 — Hata Matrisi (Confusion Matrix):**
   - *"200 bin test ilanı üzerindeki hata matrisinde köşegen üzerindeki koyu mavi kareler doğru tahminleri gösteriyor. Tüm 6 meslek alanında çok temiz ayrım sağladık."*
3. **Grafik 2 — K-Means (`k=6`) Beceri Kümeleri ve Ortalama Maaşlar:**
   - *"Etiketsiz kümeleme ile K-Means ilanları 6 doğal beceri grubuna ayırdı. En yüksek ortalama maaşın **Databricks + Apache Spark + Scala** kümesinde (**\$199.036**), ikinci sırada **Kubernetes + Terraform + Docker** kümesinde (**\$173.203**) olduğunu keşfettik."*
4. **Grafik 3 — PCA 2B Küme Projeksiyonu:**
   - *"Yüksek boyutlu beceri vektörlerini Spark PCA ile 2 boyuta indirgediğimizde her teknoloji ekosisteminin uzayda ayrı bölgelerde kümelendiğini görüyoruz."*
5. **Canlı İş İlanı Sınıflandırıcı Demo (Sunumun En Etkileyici Anı!):**
   - *"Şimdi modelimizi canlı test edelim!"* de ve sırayla **🧱 Büyük Veri Mühendisi** veya **☁️ Cloud / DevOps** butonuna tıkla (sayfa yerinden oynamadan anında güncellenir; istersen başlığa/açıklamaya hocanın söylediği bir teknolojiyi de yazabilirsin).
   - *"Gördüğünüz gibi model metindeki becerileri anında çıkardı, %99+ güvenle meslek alanını ve K-Means kümesini tahmin etti. Şimdi tüm bu sistemin büyük veri altındaki hız ve performans deneylerini anlatması için sözü Mulham'a bırakıyorum."* *(Alttaki **Sonraki: 5️⃣ Benchmark ➡️** butonuna bas — sayfa otomatik olarak Mulham'ın bölümünün en başından açılacaktır.)*

---

## 3. Sana Gelebilecek 4 Özel Soru ve Cevabı

- **Soru 1: `Logistic Regression` neden `Naive Bayes`'ten yavaş eğitildi (`12.34s` vs `1.76s`)?**  
  *Cevap:* Naive Bayes yalnızca kelime frekanslarını sayan tek geçişli kapalı form bir hesap yapar. Logistic Regression ise kayıp fonksiyonunu minimize etmek için iteratif optimizasyon (L-BFGS, `maxIter=25`) çalıştırır; karşılığında da %14.5 puan daha yüksek doğruluk verir.
- **Soru 2: İlan başlığını (`title`) neden `ml_text` içine 2 kez eklediniz?**  
  *Cevap:* İş ilanlarında mesleği en net belirten yer başlıktır (açıklamalarda şirket yan hakları gibi genel metinler de vardır). Başlığı 2 kez ekleyerek başlık kelimelerinin TF ağırlığını yükselttik.
- **Soru 3: K-Means'te Silhouette skoru neden 0.12–0.16 civarında çıktı?**  
  *Cevap:* İş ilanlarında Python ve SQL gibi ortak beceriler birden fazla kümede kesiştiği için (ör. hem Veri Bilimi hem Backend ilanlarında Python geçer) yüksek boyutlu seyrek (sparse) metin vektörlerinde Cosine Silhouette 0.10–0.20 bandında çıkması doğaldır; buna rağmen küme merkezleri maaş ve teknoloji bazında çok net ayrışmıştır.
- **Soru 4: Naive Bayes neden L2 normalizasyonu sonrasında da çalışabildi?**  
  *Cevap:* `CountVectorizer`, `IDF` ve `Normalizer(p=2.0)` işlemlerinin tamamı negatif olmayan ($\ge 0$) değerler üretir; `Multinomial Naive Bayes` negatif olmayan değerler istediği için boru hattıyla tam uyumludur.
