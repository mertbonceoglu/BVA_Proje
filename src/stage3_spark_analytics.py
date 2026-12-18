"""
Aşama 3 (Öğrenci 3 - 233311032 Taha Kazım Gölbaşı):
5 milyon iş ilanı üzerinde Spark SQL, Broadcast Join, çok boyutlu Aggregation
ve Window fonksiyonları (LAG, DENSE_RANK, 3-Çeyrek Hareketli Ortalama) ile
beceri, şehir, sektör ve zaman bazında trend analitiği.
"""
from __future__ import annotations

import json
import time

from pyspark.sql import Window
from pyspark.sql import functions as F

from src.config import ANALYTICS_DIR, DATA_SCALED_DIR
from src.spark_session import get_spark_session


def run_stage3() -> dict:
    t0 = time.perf_counter()
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)

    print("=== Aşama 3: Spark SQL, Broadcast Join & Window Trend Analitiği (5M Kayıt) ===")
    spark = get_spark_session("Proje12-Stage3-SparkAnalytics", driver_memory="12g", shuffle_partitions=32)

    try:
        jobs = spark.read.parquet(str(DATA_SCALED_DIR / "jobs_5m_enriched.parquet"))
        companies = spark.read.parquet(str(DATA_SCALED_DIR / "company_sectors.parquet"))
        taxonomy = spark.read.parquet(str(DATA_SCALED_DIR / "skills_taxonomy.parquet"))

        # 1) Şirket-Sektör Broadcast Join (5M x Boyut Tablosu)
        jobs_with_sector = jobs.join(F.broadcast(companies), on="company_name", how="left").fillna(
            {"sector": "Cloud & Enterprise SaaS", "company_tier": "Growth Tech", "hq_region": "North America"}
        ).cache()

        jobs_with_sector.createOrReplaceTempView("jobs_view")
        taxonomy.createOrReplaceTempView("skills_tax_view")

        # Çeyrek bazlı toplam ilan sayısı (payda / normalizasyon için)
        quarter_totals = (
            jobs_with_sector.groupBy("year", "quarter", "year_quarter")
            .agg(F.count("*").alias("quarter_total_jobs"))
        )

        # Becerileri satırlara aç ve taksonomi ile Broadcast Join yap
        exploded = (
            jobs_with_sector.select(
                "job_id",
                "year",
                "quarter",
                "year_quarter",
                "city",
                "country",
                "sector",
                "role_category",
                "work_type",
                "experience_level",
                "salary_usd",
                F.explode("extracted_skills").alias("skill"),
            )
            .join(F.broadcast(taxonomy), on="skill", how="inner")
            .cache()
        )
        exploded.createOrReplaceTempView("exploded_skills_view")

        # 2) Çeyreklik Beceri Talebi + Spark Window Fonksiyonları (LAG + Hareketli Ortalama)
        q_skill = (
            exploded.groupBy("year", "quarter", "year_quarter", "skill", "display_name", "skill_category")
            .agg(
                F.count("*").alias("postings_count"),
                F.round(F.avg("salary_usd"), 0).alias("avg_salary_usd"),
            )
            .join(F.broadcast(quarter_totals), on=["year", "quarter", "year_quarter"], how="inner")
            .withColumn(
                "demand_share_pct",
                F.round((F.col("postings_count") / F.col("quarter_total_jobs")) * 100.0, 3),
            )
        )

        w_skill_time = Window.partitionBy("skill").orderBy("year", "quarter")
        w_moving_3q = w_skill_time.rowsBetween(-2, 0)

        trends_df = (
            q_skill.withColumn("prev_share_pct", F.lag("demand_share_pct", 1).over(w_skill_time))
            .withColumn(
                "qoq_growth_pct",
                F.when(
                    F.col("prev_share_pct") > 0,
                    F.round(((F.col("demand_share_pct") - F.col("prev_share_pct")) / F.col("prev_share_pct")) * 100.0, 2),
                ).otherwise(F.lit(0.0)),
            )
            .withColumn("moving_avg_3q", F.round(F.avg("demand_share_pct").over(w_moving_3q), 3))
            .orderBy("skill", "year", "quarter")
        )
        trends_pdf = trends_df.toPandas()
        trends_pdf.to_parquet(ANALYTICS_DIR / "skill_trends_quarterly.parquet", index=False)

        # 3) Araştırma Sorusu Cevabı: Erken Dönem (2023) vs Güncel Dönem (2025-Q3 .. 2026-Q2) Büyüme Sıralaması
        growth_df = spark.sql(
            """
            WITH period_shares AS (
                SELECT
                    skill,
                    display_name,
                    skill_category,
                    AVG(CASE WHEN year = 2023 THEN demand_share_pct END) AS early_2023_share_pct,
                    AVG(CASE WHEN year_quarter IN ('2025-Q3','2025-Q4','2026-Q1','2026-Q2') THEN demand_share_pct END) AS recent_share_pct,
                    SUM(postings_count) AS total_5m_mentions,
                    ROUND(AVG(avg_salary_usd), 0) AS avg_salary_usd
                FROM (
                    SELECT
                        e.year,
                        e.quarter,
                        e.year_quarter,
                        e.skill,
                        e.display_name,
                        e.skill_category,
                        COUNT(*) AS postings_count,
                        AVG(e.salary_usd) AS avg_salary_usd,
                        (COUNT(*) / qt.quarter_total_jobs) * 100.0 AS demand_share_pct
                    FROM exploded_skills_view e
                    JOIN (
                        SELECT year_quarter, COUNT(*) AS quarter_total_jobs
                        FROM jobs_view
                        GROUP BY year_quarter
                    ) qt ON e.year_quarter = qt.year_quarter
                    GROUP BY e.year, e.quarter, e.year_quarter, e.skill, e.display_name, e.skill_category, qt.quarter_total_jobs
                ) t
                GROUP BY skill, display_name, skill_category
            )
            SELECT
                skill,
                display_name,
                skill_category,
                ROUND(early_2023_share_pct, 3) AS early_2023_share_pct,
                ROUND(recent_share_pct, 3) AS recent_share_pct,
                ROUND(recent_share_pct - early_2023_share_pct, 3) AS abs_share_delta_pct,
                ROUND(((recent_share_pct - early_2023_share_pct) / NULLIF(early_2023_share_pct, 0)) * 100.0, 2) AS overall_growth_pct,
                total_5m_mentions,
                avg_salary_usd
            FROM period_shares
            WHERE total_5m_mentions >= 15000 AND early_2023_share_pct > 0.05
            ORDER BY overall_growth_pct DESC
            """
        )
        growth_pdf = growth_df.toPandas()
        growth_pdf["trend_status"] = growth_pdf["overall_growth_pct"].apply(
            lambda g: "Yükselişte (Rising Star)" if g >= 12.0 else ("Durağan / Güçlü Çekirdek" if g >= -5.0 else "Pay Kaybeden")
        )
        growth_pdf.to_parquet(ANALYTICS_DIR / "skill_growth_ranking.parquet", index=False)

        # 4) Yıllık Sıralama Değişimi (Window DENSE_RANK)
        yearly_totals = jobs_with_sector.groupBy("year").agg(F.count("*").alias("year_total_jobs"))
        w_year_rank = Window.partitionBy("year").orderBy(F.desc("demand_share_pct"))
        yearly_ranks_pdf = (
            exploded.groupBy("year", "skill", "display_name", "skill_category")
            .agg(F.count("*").alias("postings_count"))
            .join(F.broadcast(yearly_totals), on="year", how="inner")
            .withColumn("demand_share_pct", F.round((F.col("postings_count") / F.col("year_total_jobs")) * 100.0, 2))
            .withColumn("yearly_rank", F.dense_rank().over(w_year_rank))
            .orderBy("year", "yearly_rank")
            .toPandas()
        )
        yearly_ranks_pdf.to_parquet(ANALYTICS_DIR / "skill_yearly_ranks.parquet", index=False)

        # 5) Sektör x Beceri Isı Haritası (Spark SQL + Join)
        sector_totals = jobs_with_sector.groupBy("sector").agg(F.count("*").alias("sector_total_jobs"))
        sector_matrix_pdf = (
            exploded.groupBy("sector", "skill", "display_name", "skill_category")
            .agg(
                F.count("*").alias("postings_count"),
                F.round(F.avg("salary_usd"), 0).alias("avg_salary_usd"),
            )
            .join(F.broadcast(sector_totals), on="sector", how="inner")
            .withColumn("sector_share_pct", F.round((F.col("postings_count") / F.col("sector_total_jobs")) * 100.0, 2))
            .orderBy("sector", F.desc("postings_count"))
            .toPandas()
        )
        sector_matrix_pdf.to_parquet(ANALYTICS_DIR / "sector_skill_matrix.parquet", index=False)

        # 6) Şehir Bazında İş İlanı, Maaş, Uzaktan Oran ve En Popüler Beceri
        top_cities_df = (
            jobs_with_sector.filter(
                ~F.col("city").isin(
                    "United States (Remote)",
                    "United States",
                    "Remote",
                    "USA",
                    "Canada",
                    "United Kingdom",
                    "Anywhere",
                    "North America",
                    "",
                )
            )
            .groupBy("city", "country")
            .agg(
                F.count("*").alias("total_jobs"),
                F.round(F.avg("salary_usd"), 0).alias("avg_salary_usd"),
                F.round(F.avg(F.when(F.col("work_type") == "Remote", 100.0).otherwise(0.0)), 1).alias("remote_pct"),
            )
            .orderBy(F.desc("total_jobs"))
            .limit(25)
        )
        top_city_names = [r["city"] for r in top_cities_df.select("city").collect()]
        w_city_skill = Window.partitionBy("city").orderBy(F.desc("skill_cnt"))
        city_top_skill = (
            exploded.filter(F.col("city").isin(top_city_names))
            .groupBy("city", "display_name")
            .agg(F.count("*").alias("skill_cnt"))
            .withColumn("rn", F.row_number().over(w_city_skill))
            .filter(F.col("rn") <= 3)
            .groupBy("city")
            .agg(F.concat_ws(", ", F.collect_list("display_name")).alias("top_3_skills"))
        )
        city_summary_pdf = (
            top_cities_df.join(city_top_skill, on="city", how="left")
            .orderBy(F.desc("total_jobs"))
            .toPandas()
        )
        city_summary_pdf.to_parquet(ANALYTICS_DIR / "city_skill_summary.parquet", index=False)

        # 7) Çalışma Tipi x Deneyim Seviyesi x Rol Dağılımı
        work_exp_pdf = spark.sql(
            """
            SELECT
                work_type,
                experience_level,
                role_category,
                COUNT(*) AS job_count,
                ROUND(AVG(salary_usd), 0) AS avg_salary_usd
            FROM jobs_view
            GROUP BY work_type, experience_level, role_category
            ORDER BY job_count DESC
            """
        ).toPandas()
        work_exp_pdf.to_parquet(ANALYTICS_DIR / "worktype_experience_summary.parquet", index=False)

        elapsed = round(time.perf_counter() - t0, 2)
        summary = {
            "elapsed_sec": elapsed,
            "rising_stars_top5": growth_pdf.head(5)[
                ["display_name", "early_2023_share_pct", "recent_share_pct", "overall_growth_pct"]
            ].to_dict(orient="records"),
            "declining_or_lagging_top3": growth_pdf.tail(3)[
                ["display_name", "early_2023_share_pct", "recent_share_pct", "overall_growth_pct"]
            ].to_dict(orient="records"),
            "top_city": city_summary_pdf.iloc[0].to_dict() if len(city_summary_pdf) else {},
        }
        (ANALYTICS_DIR / "stage3_summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"=== Aşama 3 Tamamlandı ({elapsed} sn) ===")
        return summary
    finally:
        spark.stop()


if __name__ == "__main__":
    run_stage3()
