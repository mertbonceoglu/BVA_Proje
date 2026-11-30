"""PySpark + OpenJDK 17 + Hadoop winutils kurulum doğrulama testi."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pyspark.ml.classification import LogisticRegression
from pyspark.ml.feature import CountVectorizer, RegexTokenizer, StringIndexer
from pyspark.sql import functions as F

from src.config import DATA_RAW_DIR
from src.spark_session import get_spark_session


def main() -> None:
    tmp_dir = DATA_RAW_DIR / "_smoke_test"
    shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    spark = get_spark_session("Proje12-SmokeTest", driver_memory="2g", shuffle_partitions=4)
    try:
        rows = [
            ("1", "Senior Data Engineer", "Python Apache Spark SQL AWS ETL"),
            ("2", "Frontend Developer", "React TypeScript JavaScript CSS"),
            ("3", "ML Engineer", "PyTorch Python LLM Machine Learning"),
            ("4", "DevOps Engineer", "Kubernetes Docker Terraform AWS CI/CD"),
        ]
        df = spark.createDataFrame(rows, ["id", "title", "description"])
        pq_path = tmp_dir / "test.parquet"
        csv_path = tmp_dir / "test.csv"
        df.write.mode("overwrite").parquet(str(pq_path))
        df.write.mode("overwrite").option("header", "true").csv(str(csv_path))

        df_pq = spark.read.parquet(str(pq_path))
        df_csv = spark.read.option("header", "true").csv(str(csv_path))
        assert df_pq.count() == 4
        assert df_csv.count() == 4

        df_rx = df_pq.withColumn(
            "skills",
            F.regexp_extract_all(F.lower(F.col("description")), F.lit(r"\b(python|spark|sql|react|kubernetes)\b"), 1),
        )
        assert df_rx.filter(F.size("skills") > 0).count() == 4

        idx = StringIndexer(inputCol="title", outputCol="label").fit(df_pq)
        tok = RegexTokenizer(inputCol="description", outputCol="tokens", pattern="\\W+")
        cv = CountVectorizer(inputCol="tokens", outputCol="features")
        feats = cv.fit(tok.transform(idx.transform(df_pq))).transform(tok.transform(idx.transform(df_pq)))
        lr = LogisticRegression(featuresCol="features", labelCol="label", maxIter=5).fit(feats)
        assert lr.transform(feats).count() == 4
        print("[SMOKE TEST OK] PySpark JVM + Parquet + CSV + Regex + MLlib sorunsuz çalıştı!")
    finally:
        spark.stop()
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
