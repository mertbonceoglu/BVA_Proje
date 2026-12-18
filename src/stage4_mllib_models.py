"""
Aşama 4 (Öğrenci 4 - 223311127 Ele Hashash):
Spark MLlib ile TF-IDF Özellik Çıkarımı, Çok Sınıflı Meslek Sınıflandırması
(Logistic Regression & Naive Bayes), Denetimsiz K-Means / Bisecting K-Means
Kümeleme, PCA 2B Projeksiyonu ve Web Arayüzü için Canlı Tahmin Dışa Aktarımı.
"""
from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd
from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression, NaiveBayes
from pyspark.ml.clustering import BisectingKMeans, KMeans
from pyspark.ml.evaluation import ClusteringEvaluator, MulticlassClassificationEvaluator
from pyspark.ml.feature import (
    IDF,
    PCA,
    CountVectorizer,
    Normalizer,
    RegexTokenizer,
    StopWordsRemover,
    StringIndexer,
)
from pyspark.sql import DataFrame, functions as F

from src.config import DATA_SCALED_DIR, ML_DIR, ROLE_CATEGORIES_TR, SKILL_DISPLAY_MAP
from src.spark_session import get_spark_session


def infer_cluster_name(top_terms: list[str], idx: int) -> tuple[str, str]:
    joined = " ".join(top_terms).lower()
    top4 = set(top_terms[:4])
    if (top_terms and top_terms[0] in ("power_bi", "tableau", "excel", "looker")) or (
        {"power_bi", "tableau"} <= top4
    ):
        return "İş Zekası (BI) & Veri Ambarı", "İş Zekası (BI) & Veri Ambarı"
    if any(k in joined for k in ("databricks", "apache_spark", "scala", "snowflake", "airflow", "kafka")):
        return "Büyük Veri & Spark Platformları", "Büyük Veri & Spark Platformları"
    if top4 & {"kubernetes", "terraform", "docker", "linux", "cicd"}:
        return "Konteyner, DevOps & Bulut Altyapısı", "Konteyner, DevOps & Altyapı"
    if any(k in joined for k in ("pytorch", "tensorflow", "llm", "generative_ai", "machine_learning", "computer_vision")):
        return "Yapay Zeka, LLM & Makine Öğrenmesi", "Yapay Zeka, LLM & ML"
    if any(k in joined for k in ("javascript", "react", "typescript", "nodejs", "nextjs", "csharp_lang")):
        return "Web, Mobil & Full-Stack", "Web, Mobil & Full-Stack"
    if any(k in joined for k in ("azure", "aws", "gcp", "java", "oracle_db", "mongodb", "agile")):
        return "Kurumsal Bulut & Backend Sistemleri", "Kurumsal Bulut & Backend"
    return f"Yazılım Mühendisliği Küme {idx + 1}", f"Yazılım Küme {idx + 1}"


def _confusion_matrix_from_predictions(predictions: DataFrame, n_classes: int) -> np.ndarray:
    rows = predictions.groupBy("label", "prediction").count().toPandas()
    matrix = np.zeros((n_classes, n_classes), dtype=np.int64)
    for row in rows.itertuples(index=False):
        matrix[int(row.label), int(row.prediction)] = int(row.count)
    return matrix


def _metrics_from_confusion_matrix(
    matrix: np.ndarray, labels: list[str]
) -> tuple[float, list[dict]]:
    per_class_metrics = []
    class_f1_scores = []
    for idx, label in enumerate(labels):
        tp = int(matrix[idx, idx])
        fn = int(matrix[idx, :].sum() - tp)
        fp = int(matrix[:, idx].sum() - tp)
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
        class_f1_scores.append(f1)
        per_class_metrics.append({
            "role_category": label,
            "role_category_tr": ROLE_CATEGORIES_TR.get(label, label),
            "support": int(matrix[idx, :].sum()),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        })
    macro_f1 = float(np.mean(class_f1_scores)) if class_f1_scores else 0.0
    return round(macro_f1, 4), per_class_metrics


def run_stage4() -> dict:
    t0 = time.perf_counter()
    ML_DIR.mkdir(parents=True, exist_ok=True)

    print("=== Aşama 4: Spark MLlib (TF-IDF + Sınıflandırma + K-Means Kümeleme + PCA) ===")
    spark = get_spark_session("Proje12-Stage4-SparkMLlib", driver_memory="12g", shuffle_partitions=32)

    try:
        df_1m = spark.read.parquet(str(DATA_SCALED_DIR / "jobs_1m_enriched.parquet"))

        # Başlık ağırlığını artırmak için başlığı 2 kez ekleyip temiz metinle birleştir
        ml_df = (
            df_1m.select(
                "job_id",
                "title",
                "role_category",
                "clean_text",
                "extracted_skills",
                "salary_usd",
            )
            .withColumn(
                "ml_text",
                F.concat_ws(
                    " ",
                    F.lower(F.col("title")),
                    F.lower(F.col("title")),
                    F.col("clean_text"),
                    F.concat_ws(" ", F.col("extracted_skills")),
                ),
            )
            .cache()
        )
        total_1m = ml_df.count()
        print(f"[MLlib] Eğitim + Test veri seti: {total_1m:,} kayıt (%80 Eğitim / %20 Test)")

        # 1) Ortak TF-IDF Özellik Boru Hattı
        indexer = StringIndexer(inputCol="role_category", outputCol="label", handleInvalid="skip")
        tokenizer = RegexTokenizer(inputCol="ml_text", outputCol="raw_tokens", pattern="[^a-z0-9_]+", minTokenLength=2)
        remover = StopWordsRemover(inputCol="raw_tokens", outputCol="filtered_tokens")
        cv = CountVectorizer(inputCol="filtered_tokens", outputCol="tf_features", vocabSize=2000, minDF=40.0)
        idf = IDF(inputCol="tf_features", outputCol="tfidf_raw", minDocFreq=40)
        normalizer = Normalizer(inputCol="tfidf_raw", outputCol="features", p=2.0)

        prep_pipeline = Pipeline(stages=[indexer, tokenizer, remover, cv, idf, normalizer])

        train_df, test_df = ml_df.randomSplit([0.8, 0.2], seed=42)
        prep_model = prep_pipeline.fit(train_df)

        train_feat = prep_model.transform(train_df).select("job_id", "role_category", "label", "features").cache()
        test_feat = prep_model.transform(test_df).select("job_id", "role_category", "label", "features").cache()
        train_cnt = train_feat.count()
        test_cnt = test_feat.count()

        labels = list(prep_model.stages[0].labels)
        vocab = list(prep_model.stages[3].vocabulary)
        idf_values = prep_model.stages[4].idf.toArray().tolist()

        # 2) Denetimli Sınıflandırma: Logistic Regression vs Multinomial Naive Bayes
        evaluators = {
            "accuracy": MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy"),
            "f1": MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="f1"),
            "weightedPrecision": MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="weightedPrecision"),
            "weightedRecall": MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="weightedRecall"),
        }

        print("[MLlib] Multinomial Logistic Regression eğitiliyor...")
        t_lr = time.perf_counter()
        lr = LogisticRegression(featuresCol="features", labelCol="label", maxIter=25, regParam=0.01, family="multinomial")
        lr_model = lr.fit(train_feat)
        lr_preds = lr_model.transform(test_feat).cache()
        lr_metrics = {k: round(float(ev.evaluate(lr_preds)), 4) for k, ev in evaluators.items()}
        lr_metrics["train_time_sec"] = round(time.perf_counter() - t_lr, 2)

        print("[MLlib] Multinomial Naive Bayes eğitiliyor...")
        t_nb = time.perf_counter()
        nb = NaiveBayes(featuresCol="features", labelCol="label", smoothing=1.0, modelType="multinomial")
        nb_model = nb.fit(train_feat)
        nb_preds = nb_model.transform(test_feat).cache()
        nb_metrics = {k: round(float(ev.evaluate(nb_preds)), 4) for k, ev in evaluators.items()}
        nb_metrics["train_time_sec"] = round(time.perf_counter() - t_nb, 2)

        n_cls = len(labels)
        cm_matrix = _confusion_matrix_from_predictions(lr_preds, n_cls)
        nb_cm_matrix = _confusion_matrix_from_predictions(nb_preds, n_cls)
        lr_macro_f1, per_class_metrics = _metrics_from_confusion_matrix(cm_matrix, labels)
        nb_macro_f1, nb_per_class_metrics = _metrics_from_confusion_matrix(nb_cm_matrix, labels)

        lr_metrics["macro_f1"] = lr_macro_f1
        nb_metrics["macro_f1"] = nb_macro_f1

        print(f"[MLlib] LR F1={lr_metrics['f1']} Acc={lr_metrics['accuracy']} | NB F1={nb_metrics['f1']} Acc={nb_metrics['accuracy']}")

        # 5M veri üzerinde dağıtık çıkarım (batch inference throughput testi)
        t_inf = time.perf_counter()
        df_5m = spark.read.parquet(str(DATA_SCALED_DIR / "jobs_5m_enriched.parquet")).withColumn(
            "ml_text",
            F.concat_ws(" ", F.lower(F.col("title")), F.lower(F.col("title")), F.col("clean_text"), F.concat_ws(" ", F.col("extracted_skills"))),
        )
        feat_5m = prep_model.transform(df_5m).select("job_id", "features")
        pred_5m_counts = (
            lr_model.transform(feat_5m)
            .groupBy("prediction")
            .count()
            .toPandas()
        )
        inf_5m_sec = round(time.perf_counter() - t_inf, 2)
        pred_5m_dist = [
            {
                "role_category": labels[int(r.prediction)],
                "role_category_tr": ROLE_CATEGORIES_TR.get(labels[int(r.prediction)], labels[int(r.prediction)]),
                "predicted_count_5m": int(r.count),
            }
            for r in pred_5m_counts.itertuples(index=False)
        ]

        # 3) Denetimsiz Kümeleme: Beceri odaklı TF-IDF + K-Means (k=5,6,8) & BisectingKMeans (k=6)
        skill_only_df = (
            ml_df.filter(F.size("extracted_skills") >= 2)
            .withColumn("skill_doc", F.concat_ws(" ", F.col("extracted_skills")))
            .sample(withReplacement=False, fraction=0.30, seed=42)
            .cache()
        )
        sk_tok = RegexTokenizer(inputCol="skill_doc", outputCol="sk_tokens", pattern="\\s+", minTokenLength=2)
        sk_cv = CountVectorizer(inputCol="sk_tokens", outputCol="sk_tf", vocabSize=100, minDF=20.0)
        sk_idf = IDF(inputCol="sk_tf", outputCol="sk_tfidf", minDocFreq=20)
        sk_norm = Normalizer(inputCol="sk_tfidf", outputCol="sk_features", p=2.0)
        sk_pipe = Pipeline(stages=[sk_tok, sk_cv, sk_idf, sk_norm]).fit(skill_only_df)
        sk_feat = sk_pipe.transform(skill_only_df).select("job_id", "title", "role_category", "salary_usd", "extracted_skills", "sk_features").cache()
        sk_vocab = list(sk_pipe.stages[1].vocabulary)
        sk_idf_vals = sk_pipe.stages[2].idf.toArray().tolist()

        sil_eval = ClusteringEvaluator(featuresCol="sk_features", predictionCol="cluster", metricName="silhouette", distanceMeasure="cosine")
        k_comparisons = []
        kmeans_models = {}
        for k in (5, 6, 8):
            km = KMeans(featuresCol="sk_features", predictionCol="cluster", k=k, seed=42, maxIter=25)
            km_model = km.fit(sk_feat)
            km_pred = km_model.transform(sk_feat)
            sil = float(sil_eval.evaluate(km_pred))
            k_comparisons.append({"algorithm": "K-Means", "k": k, "silhouette_cosine": round(sil, 4)})
            kmeans_models[k] = (km_model, km_pred)

        bkm = BisectingKMeans(featuresCol="sk_features", predictionCol="cluster", k=6, seed=42, maxIter=25)
        bkm_model = bkm.fit(sk_feat)
        bkm_sil = float(sil_eval.evaluate(bkm_model.transform(sk_feat)))
        k_comparisons.append({"algorithm": "Bisecting K-Means", "k": 6, "silhouette_cosine": round(bkm_sil, 4)})

        # Yorumlanabilir 6 ana küme için K-Means (k=6) seçimi
        final_km, final_km_pred = kmeans_models[6]
        centers = final_km.clusterCenters()

        cluster_stats_pdf = (
            final_km_pred.groupBy("cluster")
            .agg(
                F.count("*").alias("sample_count"),
                F.round(F.avg("salary_usd"), 0).alias("avg_salary_usd"),
            )
            .orderBy("cluster")
            .toPandas()
        )
        cluster_profiles = []
        cluster_name_map = {}
        total_clustered = max(int(cluster_stats_pdf["sample_count"].sum()), 1)
        for cid, center in enumerate(centers):
            top_idx = np.argsort(center)[::-1][:8]
            top_toks = [sk_vocab[i] for i in top_idx if center[i] > 0]
            top_disp = [SKILL_DISPLAY_MAP.get(t, t) for t in top_toks]
            base_name_tr, base_name_short = infer_cluster_name(top_toks, cid)
            name_tr = f"Küme {cid + 1}: {base_name_tr}"
            name_short = f"K{cid + 1}: {base_name_short}"
            cluster_name_map[cid] = name_tr
            row_stat = cluster_stats_pdf[cluster_stats_pdf["cluster"] == cid]
            cnt = int(row_stat["sample_count"].iloc[0]) if len(row_stat) else 0
            sal = float(row_stat["avg_salary_usd"].iloc[0]) if len(row_stat) else 0.0
            cluster_profiles.append({
                "cluster_id": cid,
                "cluster_name_tr": name_tr,
                "cluster_short": name_short,
                "sample_count": cnt,
                "share_pct": round(cnt / total_clustered * 100.0, 2),
                "avg_salary_usd": sal,
                "top_skills": top_disp,
            })

        # PCA 2B Projeksiyonu (3,000 nokta ile Streamlit Scatter grafiği)
        pca = PCA(k=2, inputCol="sk_features", outputCol="pca_2d")
        pca_model = pca.fit(final_km_pred)
        pca_sample_pdf = (
            pca_model.transform(final_km_pred)
            .select("job_id", "title", "role_category", "cluster", "salary_usd", "pca_2d", "extracted_skills")
            .limit(3000)
            .toPandas()
        )
        pca_sample_pdf["pca_x"] = pca_sample_pdf["pca_2d"].apply(lambda v: float(v[0]))
        pca_sample_pdf["pca_y"] = pca_sample_pdf["pca_2d"].apply(lambda v: float(v[1]))
        pca_sample_pdf["cluster_name"] = pca_sample_pdf["cluster"].map(lambda c: cluster_name_map.get(int(c), f"Küme {c}"))
        pca_sample_pdf["skills_preview"] = pca_sample_pdf["extracted_skills"].apply(
            lambda arr: ", ".join(SKILL_DISPLAY_MAP.get(x, x) for x in list(arr)[:5])
        )
        pca_sample_pdf.drop(columns=["pca_2d", "extracted_skills"]).to_parquet(
            ML_DIR / "cluster_pca_sample.parquet", index=False
        )

        # 4) Web Arayüzünde Anında (<5ms) Canlı Tahmin için Model Ağırlıklarını JSON Olarak Dışa Aktar
        live_predictor = {
            "labels": labels,
            "labels_tr": [ROLE_CATEGORIES_TR.get(l, l) for l in labels],
            "vocab": vocab,
            "idf": [round(float(x), 6) for x in idf_values],
            "lr_coef_matrix": np.round(lr_model.coefficientMatrix.toArray(), 6).tolist(),
            "lr_intercepts": np.round(lr_model.interceptVector.toArray(), 6).tolist(),
            "skill_vocab": sk_vocab,
            "skill_idf": [round(float(x), 6) for x in sk_idf_vals],
            "cluster_centers": [np.round(c, 6).tolist() for c in centers],
            "cluster_names": [cluster_name_map[i] for i in range(len(centers))],
        }
        (ML_DIR / "live_predictor.json").write_text(
            json.dumps(live_predictor, ensure_ascii=False), encoding="utf-8"
        )

        elapsed = round(time.perf_counter() - t0, 2)
        ml_metrics = {
            "elapsed_sec": elapsed,
            "train_rows": int(train_cnt),
            "test_rows": int(test_cnt),
            "vocab_size": len(vocab),
            "num_classes": n_cls,
            "labels": labels,
            "labels_tr": [ROLE_CATEGORIES_TR.get(l, l) for l in labels],
            "models_comparison": [
                {
                    "model": "Logistic Regression (Multinomial)",
                    **lr_metrics,
                    "per_class_metrics": per_class_metrics,
                },
                {
                    "model": "Naive Bayes (Multinomial)",
                    **nb_metrics,
                    "per_class_metrics": nb_per_class_metrics,
                },
            ],
            "confusion_matrix": cm_matrix.tolist(),
            "per_class_metrics": per_class_metrics,
            "batch_inference_5m_sec": inf_5m_sec,
            "batch_inference_5m_throughput": round(5_000_000 / max(inf_5m_sec, 0.1), 0),
            "batch_inference_5m_dist": pred_5m_dist,
            "clustering_k_comparison": k_comparisons,
            "cluster_profiles": cluster_profiles,
        }
        (ML_DIR / "ml_metrics.json").write_text(
            json.dumps(ml_metrics, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"=== Aşama 4 Tamamlandı ({elapsed} sn) ===")
        return ml_metrics
    finally:
        spark.stop()


if __name__ == "__main__":
    run_stage4()

