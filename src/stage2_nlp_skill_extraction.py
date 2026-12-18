"""
Aşama 2 (Öğrenci 2 - 233311026 Serdar Özen):
%100 Native PySpark JVM tokenize + array_intersect (O(N) sözlük kesişimi) ve
çok-kelimeli terim çıkarımı ile Python UDF ve regex backtracking darboğazı olmadan
dağıtık NLP metin temizleme ve 83 teknik beceri çıkarımı.
"""
from __future__ import annotations

import json
import time

import pandas as pd
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.config import (
    ANALYTICS_DIR,
    DATA_SCALED_DIR,
    SKILL_CATEGORY_MAP,
    SKILL_DISPLAY_MAP,
    SKILLS_TAXONOMY,
)
from src.spark_session import get_spark_session


# Tek-kelimeli ham tokenlar -> kanonik beceri tokenı (F.split + F.array_intersect ile O(1) eşleşme)
SINGLE_WORD_VARIANTS: dict[str, str] = {
    "cpp_lang": "cpp_lang",
    "csharp_lang": "csharp_lang",
    "dotnet_fw": "dotnet_fw",
    "cicd": "cicd",
    "python": "python",
    "sql": "sql",
    "java": "java",
    "javascript": "javascript",
    "typescript": "typescript",
    "golang": "golang_skill",
    "rust": "rust",
    "scala": "scala",
    "bash": "bash",
    "kotlin": "kotlin",
    "swift": "swift",
    "php": "php",
    "genai": "generative_ai",
    "llm": "llm",
    "llms": "llm",
    "rag": "rag",
    "nlp": "nlp",
    "pytorch": "pytorch",
    "tensorflow": "tensorflow",
    "sklearn": "scikit_learn",
    "scikit_learn": "scikit_learn",
    "langchain": "langchain",
    "huggingface": "huggingface",
    "mlops": "mlops",
    "openai": "openai",
    "gpt4": "openai",
    "chatgpt": "openai",
    "pyspark": "apache_spark",
    "spark": "apache_spark",
    "kafka": "kafka",
    "airflow": "airflow",
    "databricks": "databricks",
    "snowflake": "snowflake",
    "dbt": "dbt",
    "hadoop": "hadoop",
    "etl": "etl",
    "elt": "etl",
    "pandas": "pandas",
    "parquet": "parquet",
    "bigquery": "bigquery",
    "redshift": "redshift",
    "aws": "aws",
    "azure": "azure",
    "gcp": "gcp",
    "docker": "docker",
    "kubernetes": "kubernetes",
    "k8s": "kubernetes",
    "terraform": "terraform",
    "linux": "linux",
    "jenkins": "jenkins",
    "ansible": "ansible",
    "prometheus": "prometheus",
    "grafana": "grafana",
    "postgresql": "postgresql",
    "postgres": "postgresql",
    "mysql": "mysql",
    "mongodb": "mongodb",
    "redis": "redis",
    "elasticsearch": "elasticsearch",
    "oracle": "oracle_db",
    "dynamodb": "dynamodb",
    "cassandra": "cassandra",
    "reactjs": "react",
    "react": "react",
    "nodejs": "nodejs",
    "angular": "angular",
    "nextjs": "nextjs",
    "vuejs": "vuejs",
    "fastapi": "fastapi",
    "django": "django",
    "graphql": "graphql",
    "microservices": "microservices",
    "microservice": "microservices",
    "tableau": "tableau",
    "powerbi": "power_bi",
    "excel": "excel",
    "looker": "looker",
    "git": "git",
    "agile": "agile",
    "scrum": "agile",
    "cybersecurity": "cybersecurity",
    "infosec": "cybersecurity",
    "iam": "iam",
    "siem": "siem",
    "soc": "siem",
}

# Çok-kelimeli veya noktalı ifadeler -> kanonik token (küçük, hızlı \b...\b regex)
MULTI_WORD_VARIANTS: dict[str, str] = {
    "machine learning": "machine_learning",
    "deep learning": "deep_learning",
    "generative ai": "generative_ai",
    "gen ai": "generative_ai",
    "large language model": "llm",
    "large language models": "llm",
    "retrieval augmented generation": "rag",
    "natural language processing": "nlp",
    "computer vision": "computer_vision",
    "scikit learn": "scikit_learn",
    "hugging face": "huggingface",
    "lang chain": "langchain",
    "open ai": "openai",
    "apache spark": "apache_spark",
    "apache kafka": "kafka",
    "apache airflow": "airflow",
    "apache cassandra": "cassandra",
    "apache parquet": "parquet",
    "data warehouse": "data_warehouse",
    "data warehousing": "data_warehouse",
    "amazon web services": "aws",
    "microsoft azure": "azure",
    "google cloud": "gcp",
    "amazon redshift": "redshift",
    "big query": "bigquery",
    "github actions": "github_actions",
    "spring boot": "spring_boot",
    "fast api": "fastapi",
    "rest api": "rest_api",
    "restful api": "rest_api",
    "rest apis": "rest_api",
    "graph ql": "graphql",
    "power bi": "power_bi",
    "zero trust": "iam",
    "cyber security": "cybersecurity",
    "shell script": "bash",
    "shell scripting": "bash",
    "node js": "nodejs",
    "next js": "nextjs",
    "vue js": "vuejs",
    "react js": "react",
    "my sql": "mysql",
    "mongo db": "mongodb",
    "elastic search": "elasticsearch",
    "dynamo db": "dynamodb",
    "java script": "javascript",
    "type script": "typescript",
    "py torch": "pytorch",
    "tensor flow": "tensorflow",
    "ml ops": "mlops",
    "data bricks": "databricks",
    "snow flake": "snowflake",
}

SKILL_VARIANT_TO_CANONICAL: dict[str, str] = {**SINGLE_WORD_VARIANTS, **MULTI_WORD_VARIANTS}
_SINGLE_KEYS = list(SINGLE_WORD_VARIANTS.keys())
_MULTI_SORTED = sorted(MULTI_WORD_VARIANTS.keys(), key=len, reverse=True)
MULTI_PHRASE_REGEX = r"\b(" + "|".join(_MULTI_SORTED) + r")\b"


def add_cleaned_text_and_skills(df: DataFrame) -> DataFrame:
    """
    Spark DataFrame üzerine clean_text, extracted_skills ve skill_count sütunlarını
    hızlı array_intersect (O(N)) + küçük çok-kelimeli regex ile ekler.
    """
    raw_combined = F.concat_ws(
        " ",
        F.coalesce(F.col("title"), F.lit("")),
        F.coalesce(F.col("description"), F.lit("")),
    )

    s = F.lower(F.translate(raw_combined, "Iİı", "iii"))
    s = F.regexp_replace(s, r"\bno\s+sql\b", " nosql ")
    s = F.regexp_replace(s, r"c\+\+", " cpp_lang ")
    s = F.regexp_replace(s, r"c#", " csharp_lang ")
    s = F.regexp_replace(s, r"(?<![a-z0-9])\.net(?:\s+core)?\b", " dotnet_fw ")
    s = F.regexp_replace(s, r"ci\s*/\s*cd|ci-cd", " cicd ")
    # Tüm noktalama işaretlerini boşluğa çevir (node.js -> node js olarak yakalanır)
    clean_expr = F.trim(F.regexp_replace(F.regexp_replace(s, r"[^a-z0-9_\s]+", " "), r"\s{2,}", " "))

    # 1) Tek kelimeli beceriler: tokenize + array_intersect (regex backtracking yok!)
    tokens_col = F.split(clean_expr, " ")
    single_vocab_lit = F.array(*[F.lit(k) for k in _SINGLE_KEYS])
    single_hits = F.array_intersect(tokens_col, single_vocab_lit)

    # 2) Çok kelimeli ifadeler: basit \b(...)\b regex
    multi_hits = F.regexp_extract_all(clean_expr, F.lit(MULTI_PHRASE_REGEX), 1)

    # 3) Kanonik token sözlüğü ile normalize et
    kv_args = []
    for k, v in SKILL_VARIANT_TO_CANONICAL.items():
        kv_args.append(F.lit(k))
        kv_args.append(F.lit(v))
    variant_map = F.create_map(*kv_args)

    combined_hits = F.array_union(single_hits, multi_hits)
    mapped_skills = F.transform(combined_hits, lambda m: F.coalesce(variant_map[m], m))

    # 4) Bağlam kontrollü Go ve R dilleri (yalnızca ham metinde büyük Go/R varsa)
    has_go_ctx = raw_combined.rlike(r"\bGo\b") & F.arrays_overlap(
        tokens_col, F.array(*[F.lit(w) for w in ("developer", "engineer", "programming", "rust", "python", "java", "kubernetes", "backend", "microservices")])
    )
    has_r_ctx = raw_combined.rlike(r"\bR\b") & F.arrays_overlap(
        tokens_col, F.array(*[F.lit(w) for w in ("python", "sql", "sas", "matlab", "statistics", "statistical", "rstudio", "tableau", "analytics")])
    )

    with_ctx = F.array_union(
        mapped_skills,
        F.array_compact(
            F.array(
                F.when(has_go_ctx, F.lit("golang_skill")),
                F.when(has_r_ctx, F.lit("r_lang")),
            )
        ),
    )

    return (
        df.withColumn("clean_text", clean_expr)
        .withColumn("extracted_skills", F.array_distinct(with_ctx))
        .withColumn("skill_count", F.size(F.col("extracted_skills")))
    )


def build_skills_taxonomy_table() -> pd.DataFrame:
    return pd.DataFrame(
        [{"skill": tok, "display_name": disp, "skill_category": cat} for tok, disp, cat in SKILLS_TAXONOMY]
    )


def run_stage2() -> dict:
    t0 = time.perf_counter()
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
    DATA_SCALED_DIR.mkdir(parents=True, exist_ok=True)

    print("=== Aşama 2: Dağıtık NLP Metin Temizleme ve 83 Beceri Çıkarımı (5M Kayıt) ===")
    tax_df = build_skills_taxonomy_table()
    tax_path = DATA_SCALED_DIR / "skills_taxonomy.parquet"
    tax_df.to_parquet(tax_path, index=False)

    spark = get_spark_session("Proje12-Stage2-NLP-SkillExtraction", driver_memory="14g", shuffle_partitions=32)
    try:
        df_5m = spark.read.parquet(str(DATA_SCALED_DIR / "jobs_5m.parquet"))
        df_enriched = add_cleaned_text_and_skills(df_5m)

        enriched_path = DATA_SCALED_DIR / "jobs_5m_enriched.parquet"
        print("[WRITE] Zenginleştirilmiş 5M Parquet (clean_text + extracted_skills) yazılıyor...")
        df_enriched.write.mode("overwrite").parquet(str(enriched_path))
        print(f"[OK] 5M Parquet yazıldı ({time.perf_counter() - t0:.1f} sn)")

        # 1M zenginleştirilmiş sürüm
        enriched_1m_path = DATA_SCALED_DIR / "jobs_1m_enriched.parquet"
        add_cleaned_text_and_skills(
            spark.read.parquet(str(DATA_SCALED_DIR / "jobs_1m.parquet"))
        ).write.mode("overwrite").parquet(str(enriched_1m_path))

        # Özet istatistikler
        enr = spark.read.parquet(str(enriched_path)).select(
            "job_id", "title", "role_category", "description", "clean_text", "extracted_skills", "skill_count"
        )
        agg_stats = enr.agg(
            F.count("*").alias("total_jobs"),
            F.sum(F.when(F.col("skill_count") > 0, 1).otherwise(0)).alias("jobs_with_skills"),
            F.round(F.avg("skill_count"), 2).alias("avg_skills"),
        ).collect()[0]
        total_jobs = int(agg_stats["total_jobs"])
        jobs_with_skills = int(agg_stats["jobs_with_skills"])
        avg_skills = float(agg_stats["avg_skills"] or 0.0)

        # Örnek temizleme çıktıları (Dashboard Tab 2 için)
        sample_rows = (
            enr.filter(F.col("skill_count") >= 4)
            .select("job_id", "title", "role_category", "description", "clean_text", "extracted_skills", "skill_count")
            .limit(8)
            .toPandas()
        )
        examples = []
        for row in sample_rows.itertuples(index=False):
            skills_list = list(row.extracted_skills) if row.extracted_skills is not None else []
            examples.append({
                "job_id": row.job_id,
                "title": row.title,
                "role_category": row.role_category,
                "raw_description": row.description,
                "clean_text_preview": row.clean_text,
                "extracted_skills": [SKILL_DISPLAY_MAP.get(s, s) for s in skills_list],
                "skill_count": int(row.skill_count),
            })
        (ANALYTICS_DIR / "stage2_cleaning_examples.json").write_text(
            json.dumps(examples, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        # Top-60 Beceriler (5M geneli)
        exploded = enr.select("job_id", F.explode("extracted_skills").alias("skill"))
        top_skills_pdf = (
            exploded.groupBy("skill")
            .agg(F.count("*").alias("postings_count"))
            .withColumn("penetration_pct", F.round((F.col("postings_count") / F.lit(total_jobs)) * 100.0, 2))
            .orderBy(F.desc("postings_count"))
            .limit(60)
            .toPandas()
        )
        top_skills_pdf["display_name"] = top_skills_pdf["skill"].map(lambda s: SKILL_DISPLAY_MAP.get(s, s))
        top_skills_pdf["skill_category"] = top_skills_pdf["skill"].map(lambda s: SKILL_CATEGORY_MAP.get(s, "Diğer"))
        top_skills_pdf.to_parquet(ANALYTICS_DIR / "top_skills_5m.parquet", index=False)

        # Kategori özetleri
        cat_pdf = (
            top_skills_pdf.groupby("skill_category", as_index=False)["postings_count"]
            .sum()
            .sort_values("postings_count", ascending=False)
        )
        cat_pdf.to_parquet(ANALYTICS_DIR / "skill_categories_5m.parquet", index=False)

        # Birlikte Aranan Beceriler (Zero-shuffle LATERAL VIEW posexplode ile Top-20 beceri çiftleri)
        top20_tokens = top_skills_pdf["skill"].head(20).tolist()
        top20_arr = F.array(*[F.lit(t) for t in top20_tokens])
        enr.select(
            F.array_sort(F.array_intersect(F.col("extracted_skills"), top20_arr)).alias("top_skills_arr")
        ).filter(F.size("top_skills_arr") >= 2).createOrReplaceTempView("coocc_base")

        coocc_pdf = spark.sql(
            """
            SELECT
                skill_a,
                skill_b,
                COUNT(*) AS pair_count
            FROM coocc_base
            LATERAL VIEW posexplode(top_skills_arr) p1 AS i, skill_a
            LATERAL VIEW posexplode(top_skills_arr) p2 AS j, skill_b
            WHERE i < j
            GROUP BY skill_a, skill_b
            ORDER BY pair_count DESC
            LIMIT 60
            """
        ).toPandas()
        coocc_pdf["display_a"] = coocc_pdf["skill_a"].map(lambda s: SKILL_DISPLAY_MAP.get(s, s))
        coocc_pdf["display_b"] = coocc_pdf["skill_b"].map(lambda s: SKILL_DISPLAY_MAP.get(s, s))
        coocc_pdf.to_parquet(ANALYTICS_DIR / "skill_cooccurrence_5m.parquet", index=False)

        elapsed = round(time.perf_counter() - t0, 2)
        summary = {
            "elapsed_sec": elapsed,
            "total_jobs_processed": total_jobs,
            "jobs_with_at_least_1_skill": jobs_with_skills,
            "skill_coverage_pct": round((jobs_with_skills / total_jobs) * 100.0, 2),
            "avg_skills_per_job": avg_skills,
            "taxonomy_skill_count": len(SKILLS_TAXONOMY),
            "top_5_skills": top_skills_pdf.head(5)[["display_name", "postings_count", "penetration_pct"]].to_dict(orient="records"),
        }
        (ANALYTICS_DIR / "stage2_summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"=== Aşama 2 Tamamlandı ({elapsed} sn) | Kapsama: %{summary['skill_coverage_pct']} ===")
        return summary
    finally:
        spark.stop()


if __name__ == "__main__":
    run_stage2()
