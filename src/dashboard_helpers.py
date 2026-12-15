"""Dashboard veri yükleme, canlı ML tahmin motoru ve 10 sınav sorusu yardımcıları."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    ANALYTICS_DIR,
    BENCHMARKS_DIR,
    ML_DIR,
    SKILL_DISPLAY_MAP,
)
from src.stage2_nlp_skill_extraction import (
    MULTI_PHRASE_REGEX,
    SINGLE_WORD_VARIANTS,
    SKILL_VARIANT_TO_CANONICAL,
)

_LIVE_SINGLE_SET = set(SINGLE_WORD_VARIANTS.keys())
_LIVE_MULTI_RE = re.compile(MULTI_PHRASE_REGEX)
_LIVE_GO_RAW_RE = re.compile(r"\bGo\b")
_LIVE_GO_CTX_SET = {"developer", "engineer", "programming", "rust", "python", "java", "kubernetes", "backend", "microservices"}
_LIVE_R_RAW_RE = re.compile(r"\bR\b")
_LIVE_R_CTX_SET = {"python", "sql", "sas", "matlab", "statistics", "statistical", "rstudio", "tableau", "analytics"}
_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
    "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were",
    "will", "with", "you", "your", "our", "we", "this", "or", "all",
}


def extract_skills_live(title: str, description: str) -> tuple[str, list[str]]:
    raw_combined = f"{title} {description}"
    s = raw_combined.lower()
    s = re.sub(r"c\+\+", " cpp_lang ", s)
    s = re.sub(r"c#", " csharp_lang ", s)
    s = re.sub(r"(?<![a-z0-9])\.net(?:\s+core)?\b", " dotnet_fw ", s)
    s = re.sub(r"ci\s*/\s*cd|ci-cd", " cicd ", s)
    norm = re.sub(r"\s{2,}", " ", re.sub(r"[^a-z0-9_\s]+", " ", s)).strip()

    tokens = norm.split(" ")
    token_set = set(tokens)
    seen = []
    for tok in tokens:
        if tok in _LIVE_SINGLE_SET:
            canon = SKILL_VARIANT_TO_CANONICAL[tok]
            if canon not in seen:
                seen.append(canon)
    for m in _LIVE_MULTI_RE.findall(norm):
        canon = SKILL_VARIANT_TO_CANONICAL.get(m, m)
        if canon not in seen:
            seen.append(canon)
    if _LIVE_GO_RAW_RE.search(raw_combined) and (token_set & _LIVE_GO_CTX_SET) and "golang_skill" not in seen:
        seen.append("golang_skill")
    if _LIVE_R_RAW_RE.search(raw_combined) and (token_set & _LIVE_R_CTX_SET) and "r_lang" not in seen:
        seen.append("r_lang")
    return norm, seen


def predict_live_job(title: str, description: str, predictor: dict) -> dict:
    """Spark MLlib tarafından dışa aktarılan TF-IDF + LogisticRegression + K-Means ağırlıklarıyla anında tahmin yapar."""
    norm_clean, skills = extract_skills_live(title, description)
    ml_text = f"{title.lower()} {title.lower()} {norm_clean} {' '.join(skills)}"
    tokens = [t for t in re.split(r"[^a-z0-9_]+", ml_text) if len(t) >= 2 and t not in _STOP_WORDS]

    vocab = predictor["vocab"]
    vocab_idx = {w: i for i, w in enumerate(vocab)}
    idf = np.asarray(predictor["idf"], dtype=np.float64)
    vec = np.zeros(len(vocab), dtype=np.float64)
    for tok in tokens:
        idx = vocab_idx.get(tok)
        if idx is not None:
            vec[idx] += 1.0
    vec *= idf
    norm_val = np.linalg.norm(vec)
    if norm_val > 0:
        vec /= norm_val

    coef = np.asarray(predictor["lr_coef_matrix"], dtype=np.float64)
    intercept = np.asarray(predictor["lr_intercepts"], dtype=np.float64)
    logits = coef @ vec + intercept
    logits -= np.max(logits)
    probs = np.exp(logits)
    probs /= np.sum(probs)

    best_idx = int(np.argmax(probs))
    prob_list = [
        {
            "role_category": predictor["labels"][i],
            "role_category_tr": predictor["labels_tr"][i],
            "probability": round(float(probs[i]) * 100.0, 2),
        }
        for i in np.argsort(probs)[::-1]
    ]

    # K-Means küme tahmini
    sk_vocab = predictor["skill_vocab"]
    sk_idx = {w: i for i, w in enumerate(sk_vocab)}
    sk_idf = np.asarray(predictor["skill_idf"], dtype=np.float64)
    sk_vec = np.zeros(len(sk_vocab), dtype=np.float64)
    for sk in skills:
        i = sk_idx.get(sk)
        if i is not None:
            sk_vec[i] += 1.0
    sk_vec *= sk_idf
    sk_norm = np.linalg.norm(sk_vec)
    if sk_norm > 0:
        sk_vec /= sk_norm

    centers = np.asarray(predictor["cluster_centers"], dtype=np.float64)
    dists = np.linalg.norm(centers - sk_vec, axis=1)
    best_cluster = int(np.argmin(dists))

    return {
        "extracted_skills": [SKILL_DISPLAY_MAP.get(s, s) for s in skills],
        "predicted_role": predictor["labels"][best_idx],
        "predicted_role_tr": predictor["labels_tr"][best_idx],
        "probability_pct": round(float(probs[best_idx]) * 100.0, 2),
        "probabilities": prob_list,
        "cluster_name": predictor["cluster_names"][best_cluster],
        "clean_text_preview": norm_clean[:300],
    }


def load_json(path: Path) -> dict | list:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_parquet(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)


def load_all_artifacts() -> dict:
    return {
        "stage1": load_json(ANALYTICS_DIR / "stage1_summary.json"),
        "stage2": load_json(ANALYTICS_DIR / "stage2_summary.json"),
        "stage3": load_json(ANALYTICS_DIR / "stage3_summary.json"),
        "cleaning_examples": load_json(ANALYTICS_DIR / "stage2_cleaning_examples.json"),
        "sample_jobs": load_parquet(ANALYTICS_DIR / "sample_jobs.parquet"),
        "top_skills": load_parquet(ANALYTICS_DIR / "top_skills_5m.parquet"),
        "skill_categories": load_parquet(ANALYTICS_DIR / "skill_categories_5m.parquet"),
        "cooccurrence": load_parquet(ANALYTICS_DIR / "skill_cooccurrence_5m.parquet"),
        "trends_quarterly": load_parquet(ANALYTICS_DIR / "skill_trends_quarterly.parquet"),
        "growth_ranking": load_parquet(ANALYTICS_DIR / "skill_growth_ranking.parquet"),
        "yearly_ranks": load_parquet(ANALYTICS_DIR / "skill_yearly_ranks.parquet"),
        "sector_matrix": load_parquet(ANALYTICS_DIR / "sector_skill_matrix.parquet"),
        "city_summary": load_parquet(ANALYTICS_DIR / "city_skill_summary.parquet"),
        "work_exp": load_parquet(ANALYTICS_DIR / "worktype_experience_summary.parquet"),
        "ml_metrics": load_json(ML_DIR / "ml_metrics.json"),
        "pca_sample": load_parquet(ML_DIR / "cluster_pca_sample.parquet"),
        "live_predictor": load_json(ML_DIR / "live_predictor.json"),
        "benchmarks": load_json(BENCHMARKS_DIR / "benchmark_results.json"),
    }


EXAM_QUESTIONS = [
    {
        "id": 1,
        "question": "Büyük ölçekli iş ilanlarından teknik beceri çıkarımı yaparken PySpark'ta Python UDF yerine Native JVM fonksiyonlarının (`split`, `array_intersect`, `regexp_extract_all`) tercih edilmesinin temel nedeni nedir?",
        "options": [
            "A) Python UDF'lerin yalnızca tek satırlı CSV dosyalarında çalışabilmesi",
            "B) JVM ile Python worker süreçleri arasındaki satır bazlı serileştirme (Pickle/Arrow) darboğazını ortadan kaldırarak Catalyst Optimizer tarafından doğrudan optimize edilebilmesi",
            "C) Native Regex fonksiyonlarının otomatik olarak K-Means kümeleme yapması",
            "D) Python UDF'lerin Parquet dosyalarını okuyamaması",
            "E) Native Regex ifadelerinin GPU üzerinde CUDA çekirdekleriyle çalışması",
        ],
        "answer": "B",
        "explanation": "PySpark'ta Python UDF kullanımı veriyi JVM'den Python alt süreçlerine serileştirip geri taşır; buna karşın yerleşik Spark SQL/JVM fonksiyonları Catalyst Optimizer planı içinde doğrudan paralel çalışır.",
    },
    {
        "id": 2,
        "question": "Projemizde 5 milyon iş ilanı içeren büyük tabloyu 6.871 satırlık `company_sectors` boyut tablosu ile birleştirirken `BroadcastHashJoin` (0.677 sn) stratejisinin `SortMergeJoin` (1.870 sn) stratejisine kıyasla 2.76 kat hızlı olmasının temel sebebi nedir?",
        "options": [
            "A) BroadcastHashJoin'in 5 milyon satırlık büyük tabloyu sürücü (driver) belleğine toplaması",
            "B) Küçük boyut tablosunun tüm executor düğümlerine kopyalanmasıyla 5 milyon satırlık büyük tablo için ağ/disk üzerinden Shuffle (karıştırma ve sıralama) maliyetinin sıfırlanması",
            "C) SortMergeJoin'in yalnızca CSV formatıyla çalışabilmesi",
            "D) BroadcastHashJoin'in Parquet sıkıştırmasını devre dışı bırakması",
            "E) SortMergeJoin'in Window fonksiyonlarıyla uyumlu olmaması",
        ],
        "answer": "B",
        "explanation": "Küçük boyut tablosu broadcast edildiğinde her executor yerel belleğinde hash tablosu tutar ve 5M satırlık büyük tablo ağ üzerinden shuffle edilmeden map-side join tamamlanır.",
    },
    {
        "id": 3,
        "question": "Araştırma sorumuz olan 'Hangi teknik yetkinliklerin talebi zaman içinde artıyor?' analizinde çeyreklik ham ilan sayıları yerine `demand_share_pct` (dönem içi talep payı %) ve Spark `Window` fonksiyonu (`LAG`, 3 çeyrek hareketli ortalama) kullanılmasının nedeni nedir?",
        "options": [
            "A) Çeyrekler arasında toplam ilan hacmi değişebileceğinden mutlak sayıların yanıltıcı olabilmesi; oransal pay ve Window LAG/hareketli ortalama ile gerçek yapısal büyüme hızının ölçülebilmesi",
            "B) Spark SQL'de `COUNT(*)` fonksiyonunun `GROUP BY` ile kullanılamaması",
            "C) Window fonksiyonlarının veriyi otomatik olarak 100K satıra küçültmesi",
            "D) `LAG` fonksiyonunun eksik maaş verilerini doldurmak için zorunlu olması",
            "E) Hareketli ortalamanın dosya boyutunu küçültmesi",
        ],
        "answer": "A",
        "explanation": "Dönemsel ilan sayısı arttığında her becerinin mutlak adedi artabilir; çeyrek toplamına oranlayarak (`demand_share_pct`) ve `LAG` + hareketli ortalama uygulayarak gerçek talep kaymaları tespit edilir.",
    },
    {
        "id": 4,
        "question": "Aynı 5 milyon iş ilanı verisi CSV (4.599 MB) ve Apache Parquet Snappy (2.246 MB) formatlarında saklandığında Parquet'nin diskte %51.2 daha az yer kaplaması ve seçici sütun sorgularında 15.1 kat hızlı (4.194 sn vs 0.278 sn) çalışmasının nedeni hangi iki özelliğin birleşimidir?",
        "options": [
            "A) Satır bazlı metin kodlaması ve şemasız depolama",
            "B) Sütun bazlı (Columnar) depolama sayesinde Column Pruning (yalnızca seçilen sütunları okuma) + sayfa istatistikleriyle Predicate Pushdown ve sütun içi yüksek sıkıştırma",
            "C) Parquet dosyalarının yalnızca 1 çekirdek ile okunması",
            "D) CSV dosyalarının UTF-8 desteklememesi",
            "E) Parquet'nin tüm metin sütunlarını otomatik silmesi",
        ],
        "answer": "B",
        "explanation": "Parquet sütun bazlı depolama ile benzer veri tiplerini yan yana sıkıştırır ve sorgu sırasında yalnızca gerekli sütunları (Column Pruning) ve ilgili satır gruplarını (Predicate Pushdown) okur.",
    },
    {
        "id": 5,
        "question": "Yıla göre bölümlenmiş (`partitionBy('year')`) Parquet yapısında `year >= 2025` filtresi verildiğinde Spark'ın eski yıllara (`2023`, `2024`) ait klasörleri diskten hiç okumamasına ne ad verilir?",
        "options": [
            "A) Broadcast Join",
            "B) Tokenization",
            "C) Partition Pruning (Bölüm Budaması)",
            "D) One-Hot Encoding",
            "E) Gradient Descent",
        ],
        "answer": "C",
        "explanation": "Partition Pruning sayesinde Catalyst Optimizer filtre koşulunu dosya yolu dizinlerine uygular ve `year=2023`, `year=2024` dizinlerini I/O aşamasında tamamen atlar.",
    },
    {
        "id": 6,
        "question": "Projemizde iş ilanı metinlerinden beceri çıkarımı yapılırken `C++`, `C#`, `.NET`, `CI/CD` gibi ifadelerin noktalama temizliğinden ÖNCE özel tokenlara (`cpp_lang`, `csharp_lang`, `dotnet_fw`, `cicd`) dönüştürülmesinin ve `Go` / `R` dilleri için bağlam kontrolü yapılmasının amacı nedir?",
        "options": [
            "A) Spark MLlib'in büyük harf okuyamaması",
            "B) Noktalama temizliği sırasında `+`, `#`, `.` karakterlerinin kaybolmasını önlemek ve İngilizce metinlerdeki sıradan `go`/`r` harflerinin yanlış pozitif (false positive) üretmesini engellemek",
            "C) CSV dosyalarının özel karakterleri şifrelemesi",
            "D) Naive Bayes algoritmasının sadece alt tire (`_`) kabul etmesi",
            "E) Disk alanından %50 tasarruf sağlamak",
        ],
        "answer": "B",
        "explanation": "Doğrudan noktalama silinirse `C++` ve `C#` sadece `c` harfine indirgenir; `Go` ve `R` bağlamsız aranırsa yüz binlerce yanlış eşleşme üretir. Ön-normalizasyon bu iki hatayı önler.",
    },
    {
        "id": 7,
        "question": "Spark MLlib sınıflandırma ve kümeleme boru hattında `CountVectorizer` sonrasında `IDF` ve `Normalizer(p=2.0)` (L2 normalizasyonu) uygulanmasının temel katkısı nedir?",
        "options": [
            "A) İlan metinlerini Türkçeden İngilizceye çevirmek",
            "B) Her ilanda geçen genel kelimelerin ağırlığını azaltıp ayırt edici teknik terimleri öne çıkarmak ve uzun/kısa ilanlar arasındaki vektör uzunluğu farkını L2 normuyla dengelemek",
            "C) Test veri setini eğitim veri setine eklemek",
            "D) Sınıf etiketlerini rastgele değiştirmek",
            "E) İşlemci çekirdek sayısını 16'dan 1'e düşürmek",
        ],
        "answer": "B",
        "explanation": "IDF sık geçen sıradan kelimeleri baskılarken, L2 normalizasyonu farklı uzunluktaki iş ilanlarının aynı ölçekte karşılaştırılmasını sağlar (Naive Bayes için de negatif değer üretmez).",
    },
    {
        "id": 8,
        "question": "100 bin, 1 milyon ve 5 milyon kayıtlı benchmark deneylerinde veri hacmi büyüdükçe PySpark (`19.895 sn`) ile tek süreçli Pandas (`112.366 sn`) arasındaki hız farkının 5.65 kata çıkmasının temel nedeni nedir?",
        "options": [
            "A) Pandas'ın 100K satırda disk kullanmaması, 5M satırda ise yalnızca Python 2 kullanması",
            "B) Pandas'ın CPython'da tek iş parçacığı üzerinde metin regex işlemlerini sıralı yürütüp yüksek bellek tüketmesine karşın, PySpark'ın işi 16 iş parçacığına paralel bölerek sabit başlangıç maliyetini milyonlarca satırda amortize etmesi",
            "C) PySpark'ın 100K veride Parquet okuyamaması",
            "D) Pandas'ın regex desteklememesi",
            "E) PySpark'ın veriyi internete yükleyip işlemesi",
        ],
        "answer": "B",
        "explanation": "Dağıtık motorların sabit bir görev zamanlama (scheduling) maliyeti vardır; veri büyüdükçe paralel işleme kazancı bu sabit maliyeti aşar ve 5M satırda Pandas'ı 5.65 kat geride bırakır.",
    },
    {
        "id": 9,
        "question": "Aşama 4'te eğitilen denetimli sınıflandırma modeli (`LogisticRegression`, %91.99 doğruluk) ile denetimsiz kümeleme modeli (`K-Means`, k=6) arasındaki temel fark hangi seçenekte doğru verilmiştir?",
        "options": [
            "A) Logistic Regression etiketsiz veriyi gruplar; K-Means meslek etiketlerini ezberler",
            "B) Logistic Regression önceden etiketlenmiş `role_category` sınıflarını Accuracy/F1 ile tahmin etmeyi öğrenirken; K-Means etiket kullanmadan ilanları beceri benzerliklerine göre Silhouette skoruyla doğal kümelere ayırır",
            "C) Her iki algoritma da yalnızca sayısal maaş sütunuyla çalışır",
            "D) K-Means sadece 2 sınıf üretebilir",
            "E) Logistic Regression test verisi olmadan eğitilemez ve değerlendirilemez",
        ],
        "answer": "B",
        "explanation": "Denetimli öğrenme (Logistic Regression) bilinen `role_category` etiketlerini öngörürken, denetimsiz kümeleme (K-Means) beceri vektörleri arasındaki benzerlikten doğal gruplar keşfeder.",
    },
    {
        "id": 10,
        "question": "Paralellik deneyinde `local[1]`'den `local[16]`'ya çıkıldığında hızlanmanın (Speedup) ideal doğrusal çizgi olan `16x` yerine ~`2.1x` düzeyinde doymasının (Amdahl Yasası etkisi) nedeni aşağıdakilerden hangisidir?",
        "options": [
            "A) CPU çekirdeklerinin sayısının artmasının veriyi bozması",
            "B) Disk G/Ç (I/O) bant genişliği paylaşımı, görev dağıtım/Shuffle senkronizasyonu ve seri yürütülen sürücü (driver) adımlarının toplam süre içinde pay tutması",
            "C) Spark'ın 8 çekirdekten fazlasını kullanamaması",
            "D) Parquet dosyalarının sıkıştırmasının bozulması",
            "E) OpenJDK 17'nin çoklu iş parçacığını engellemesi",
        ],
        "answer": "B",
        "explanation": "Amdahl Yasası gereği paralel olmayan (seri) kısımlar, paylaşılan disk/bellek bant genişliği ve shuffle senkronizasyon maliyetleri teorik 16x lineer hızlanmayı sınırlar.",
    },
]
