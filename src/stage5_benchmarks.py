"""
Aşama 5 (Öğrenci 5 - 233311127 Mulham Zrık):
100K / 1M / 5M ölçekleri, CSV vs Parquet vs Partitioned Parquet formatları,
PySpark Thread Paralelliği (local[1,4,8,16]), Pandas vs PySpark karşılaştırması
ve BroadcastHashJoin vs SortMergeJoin performans deneyleri.
"""
from __future__ import annotations

import gc
import json
import os
import re
import time
from pathlib import Path

import pandas as pd
import psutil
from pyspark.sql import Window
from pyspark.sql import functions as F

from src.config import BENCHMARKS_DIR, DATA_SCALED_DIR
from src.spark_session import configure_spark_env, get_spark_session
from src.stage2_nlp_skill_extraction import add_cleaned_text_and_skills


def dir_size_mb(path: Path) -> float:
    """Klasördeki gerçek veri dosyalarının (.crc ve _SUCCESS hariç) boyutunu MB cinsinden ölçer."""
    total = 0
    if path.is_file():
        return round(path.stat().st_size / (1024 * 1024), 2)
    for f in path.rglob("*"):
        if f.is_file() and not f.name.endswith(".crc") and f.name != "_SUCCESS":
            total += f.stat().st_size
    return round(total / (1024 * 1024), 2)


def current_process_tree_rss_mb() -> float:
    """Python sürücüsü ve alt JVM (Spark) süreçlerinin toplam RSS belleğini (MB) ölçer."""
    proc = psutil.Process(os.getpid())
    total = proc.memory_info().rss
    for child in proc.children(recursive=True):
        try:
            total += child.memory_info().rss
        except psutil.NoSuchProcess:
            pass
    return round(total / (1024 * 1024), 1)


def run_spark_pipeline_workload(spark, parquet_path: Path, companies_path: Path) -> dict:
    """Ölçek deneyi: Okuma -> NLP Beceri Çıkarımı -> Join + Aggregation + Window."""
    mem_before = current_process_tree_rss_mb()
    t0 = time.perf_counter()

    df = spark.read.parquet(str(parquet_path))
    n_rows = df.count()
    t_read = time.perf_counter()

    enr = add_cleaned_text_and_skills(df)
    _ = enr.filter(F.col("skill_count") > 0).count()
    t_nlp = time.perf_counter()

    comp = spark.read.parquet(str(companies_path))
    w_rank = Window.partitionBy("year_quarter").orderBy(F.desc("cnt"))
    agg_df = (
        enr.join(F.broadcast(comp), on="company_name", how="left")
        .select("year_quarter", "sector", "salary_usd", F.explode("extracted_skills").alias("skill"))
        .groupBy("year_quarter", "skill")
        .agg(F.count("*").alias("cnt"), F.avg("salary_usd").alias("avg_sal"))
        .withColumn("q_rank", F.dense_rank().over(w_rank))
        .filter(F.col("q_rank") <= 10)
    )
    _ = agg_df.count()
    t_agg = time.perf_counter()

    mem_after = current_process_tree_rss_mb()
    total_sec = round(t_agg - t0, 3)
    return {
        "rows": int(n_rows),
        "read_sec": round(t_read - t0, 3),
        "nlp_sec": round(t_nlp - t_read, 3),
        "join_agg_window_sec": round(t_agg - t_nlp, 3),
        "total_sec": total_sec,
        "throughput_rows_per_sec": round(n_rows / max(total_sec, 0.001), 0),
        "peak_rss_mb": max(mem_before, mem_after),
    }


def run_stage5() -> dict:
    BENCHMARKS_DIR.mkdir(parents=True, exist_ok=True)
    configure_spark_env()
    comp_pq = DATA_SCALED_DIR / "company_sectors.parquet"

    print("=== Aşama 5: Büyük Veri Performans Deneyleri (Benchmarks) ===")

    # ------------------------------------------------------------------
    # DENEY 1 & 2 & 3c: PySpark local[*] Ölçek, Format ve Join Stratejisi
    # ------------------------------------------------------------------
    spark = get_spark_session("Proje12-Stage5-Benchmarks", master="local[*]", driver_memory="12g", shuffle_partitions=32)
    scale_results = []
    format_results = []
    join_results = []

    try:
        # Warmup JVM & Catalyst
        spark.read.parquet(str(DATA_SCALED_DIR / "jobs_100k.parquet")).count()

        # 1) Ölçek Deneyi: 100K vs 1M vs 5M
        for tag, label in [("100k", "100 Bin"), ("1m", "1 Milyon"), ("5m", "5 Milyon")]:
            p_pq = DATA_SCALED_DIR / f"jobs_{tag}.parquet"
            res = run_spark_pipeline_workload(spark, p_pq, comp_pq)
            res["scale_tag"] = tag
            res["scale_label"] = label
            scale_results.append(res)
            print(f"[ÖLÇEK {label}] Toplam: {res['total_sec']} sn | {res['throughput_rows_per_sec']:,.0f} satır/sn | RSS: {res['peak_rss_mb']} MB")

        # 2) Depolama Formatı Deneyi: CSV vs Parquet (100K, 1M, 5M) + 5M Partitioned Parquet
        format_targets = [
            ("100k", "100 Bin", "CSV", DATA_SCALED_DIR / "jobs_100k.csv", "csv"),
            ("100k", "100 Bin", "Parquet (Snappy)", DATA_SCALED_DIR / "jobs_100k.parquet", "parquet"),
            ("1m", "1 Milyon", "CSV", DATA_SCALED_DIR / "jobs_1m.csv", "csv"),
            ("1m", "1 Milyon", "Parquet (Snappy)", DATA_SCALED_DIR / "jobs_1m.parquet", "parquet"),
            ("5m", "5 Milyon", "CSV", DATA_SCALED_DIR / "jobs_5m.csv", "csv"),
            ("5m", "5 Milyon", "Parquet (Snappy)", DATA_SCALED_DIR / "jobs_5m.parquet", "parquet"),
            ("5m", "5 Milyon", "Parquet (Year-Partitioned)", DATA_SCALED_DIR / "jobs_5m_partitioned.parquet", "parquet"),
        ]
        for tag, label, fmt_name, fpath, ftype in format_targets:
            disk_mb = dir_size_mb(fpath)

            def read_fmt():
                if ftype == "csv":
                    return (
                        spark.read.option("header", "true")
                        .option("inferSchema", "false")
                        .csv(str(fpath))
                        .withColumn("year", F.col("year").cast("int"))
                        .withColumn("salary_usd", F.col("salary_usd").cast("double"))
                    )
                return spark.read.parquet(str(fpath))

            # Tam Tarama Sorgusu (Full Scan Aggregation)
            t_s = time.perf_counter()
            _ = read_fmt().groupBy("role_category").agg(F.count("*").alias("cnt"), F.avg("salary_usd")).collect()
            full_scan_sec = round(time.perf_counter() - t_s, 3)

            # Seçici Sütun + Filtreli Sorgu (Column Pruning + Predicate Pushdown / Partition Pruning)
            t_f = time.perf_counter()
            _ = (
                read_fmt()
                .filter((F.col("year") >= 2025) & (F.col("role_category") == "Data Science, AI & Analytics"))
                .select("job_id", "year_quarter", "salary_usd")
                .groupBy("year_quarter")
                .agg(F.count("*").alias("cnt"), F.avg("salary_usd").alias("avg_sal"))
                .collect()
            )
            selective_sec = round(time.perf_counter() - t_f, 3)

            format_results.append({
                "scale_tag": tag,
                "scale_label": label,
                "format": fmt_name,
                "disk_mb": disk_mb,
                "full_scan_sec": full_scan_sec,
                "selective_query_sec": selective_sec,
            })
            print(f"[FORMAT {label} - {fmt_name}] Disk: {disk_mb} MB | Full: {full_scan_sec}s | Seçici: {selective_sec}s")

        # 3c) Join Stratejisi Karşılaştırması (5M satır x company_sectors)
        df_5m_j = spark.read.parquet(str(DATA_SCALED_DIR / "jobs_5m.parquet")).select("job_id", "company_name", "role_category", "salary_usd")
        comp_j = spark.read.parquet(str(comp_pq))

        # BroadcastHashJoin
        t_bj = time.perf_counter()
        _ = df_5m_j.join(F.broadcast(comp_j), on="company_name", how="left").groupBy("sector").agg(F.count("*"), F.avg("salary_usd")).collect()
        bj_sec = round(time.perf_counter() - t_bj, 3)

        # SortMergeJoin (Broadcast kapatılarak)
        prev_thresh = spark.conf.get("spark.sql.autoBroadcastJoinThreshold")
        spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
        t_sm = time.perf_counter()
        _ = df_5m_j.join(comp_j, on="company_name", how="left").groupBy("sector").agg(F.count("*"), F.avg("salary_usd")).collect()
        sm_sec = round(time.perf_counter() - t_sm, 3)
        spark.conf.set("spark.sql.autoBroadcastJoinThreshold", prev_thresh)

        join_results = [
            {"strategy": "BroadcastHashJoin", "rows": 5_000_000, "elapsed_sec": bj_sec, "speedup": round(sm_sec / max(bj_sec, 0.001), 2)},
            {"strategy": "SortMergeJoin (Shuffle)", "rows": 5_000_000, "elapsed_sec": sm_sec, "speedup": 1.0},
        ]
        print(f"[JOIN 5M] BroadcastHashJoin: {bj_sec}s vs SortMergeJoin: {sm_sec}s")
    finally:
        spark.stop()

    # ------------------------------------------------------------------
    # DENEY 3a: Spark Çekirdek/Thread Ölçeklenebilirliği (local[1, 4, 8, 16]) on 5M
    # ------------------------------------------------------------------
    thread_results = []
    t1_ref = None
    for n_threads in (1, 4, 8, 16):
        sp = get_spark_session(f"Proje12-Threads-{n_threads}", master=f"local[{n_threads}]", driver_memory="12g", shuffle_partitions=max(8, n_threads * 2))
        try:
            df_t = sp.read.parquet(str(DATA_SCALED_DIR / "jobs_5m_enriched.parquet")).select(
                "company_name", "year_quarter", "salary_usd", "extracted_skills"
            )
            comp_t = sp.read.parquet(str(comp_pq))
            w_t = Window.partitionBy("year_quarter").orderBy(F.desc("cnt"))
            t_start = time.perf_counter()
            _ = (
                df_t.join(F.broadcast(comp_t), on="company_name", how="left")
                .select("year_quarter", "sector", "salary_usd", F.explode("extracted_skills").alias("skill"))
                .groupBy("year_quarter", "sector", "skill")
                .agg(F.count("*").alias("cnt"), F.avg("salary_usd"))
                .withColumn("rk", F.dense_rank().over(w_t))
                .filter(F.col("rk") <= 10)
                .count()
            )
            el = round(time.perf_counter() - t_start, 3)
            if t1_ref is None:
                t1_ref = el
            thread_results.append({
                "threads": n_threads,
                "master": f"local[{n_threads}]",
                "elapsed_sec": el,
                "speedup": round(t1_ref / max(el, 0.001), 2),
                "ideal_linear_speedup": n_threads,
            })
            print(f"[PARALELLİK local[{n_threads}]] Süre: {el}s | Speedup: {thread_results[-1]['speedup']}x")
        finally:
            sp.stop()

    # ------------------------------------------------------------------
    # DENEY 3b: Pandas (Tek Çekirdek) vs PySpark (local[*]) Kesişim Deneyi (100K, 1M, 5M)
    # ------------------------------------------------------------------
    engine_results = []
    pandas_rx = re.compile(r"\b(python|sql|aws|docker|kubernetes|spark|pytorch|react)\b", re.IGNORECASE)

    # PySpark sürelerini karşılaştırılabilir aynı görev üzerinde ölç
    sp_eng = get_spark_session("Proje12-EngineCmp", master="local[*]", driver_memory="12g", shuffle_partitions=32)
    try:
        sp_eng.read.parquet(str(DATA_SCALED_DIR / "jobs_100k.parquet")).count()  # Warmup
        for tag, label in [("100k", "100 Bin"), ("1m", "1 Milyon"), ("5m", "5 Milyon")]:
            p_pq = DATA_SCALED_DIR / f"jobs_{tag}.parquet"

            # PySpark zamanı
            t_sp = time.perf_counter()
            _ = (
                sp_eng.read.parquet(str(p_pq))
                .select("role_category", "salary_usd", "description")
                .withColumn("has_python", F.lower(F.col("description")).rlike(r"\b(python|sql|aws|docker|kubernetes|spark|pytorch|react)\b"))
                .groupBy("role_category", "has_python")
                .agg(F.count("*").alias("cnt"), F.avg("salary_usd"))
                .collect()
            )
            sp_sec = round(time.perf_counter() - t_sp, 3)

            # Pandas zamanı (seçili 3 sütunu Parquet'ten okuyup regex + groupby)
            gc.collect()
            mem_pd_before = current_process_tree_rss_mb()
            t_pd = time.perf_counter()
            pdf = pd.read_parquet(p_pq, columns=["role_category", "salary_usd", "description"])
            pdf["has_python"] = pdf["description"].str.contains(pandas_rx, regex=True, na=False)
            _ = pdf.groupby(["role_category", "has_python"], observed=True).agg(cnt=("salary_usd", "count"), avg_sal=("salary_usd", "mean"))
            pd_sec = round(time.perf_counter() - t_pd, 3)
            mem_pd_after = current_process_tree_rss_mb()
            del pdf
            gc.collect()

            engine_results.append({"scale_tag": tag, "scale_label": label, "engine": "PySpark (local[*])", "elapsed_sec": sp_sec, "rss_mb": mem_pd_before})
            engine_results.append({"scale_tag": tag, "scale_label": label, "engine": "Pandas (Tek İşlem)", "elapsed_sec": pd_sec, "rss_mb": mem_pd_after})
            print(f"[MOTOR {label}] PySpark: {sp_sec}s vs Pandas: {pd_sec}s")
    finally:
        sp_eng.stop()

    results = {
        "scale_benchmarks": scale_results,
        "format_benchmarks": format_results,
        "thread_scaling_benchmarks": thread_results,
        "engine_comparison_benchmarks": engine_results,
        "join_strategy_benchmarks": join_results,
    }
    (BENCHMARKS_DIR / "benchmark_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    pd.DataFrame(format_results).to_csv(BENCHMARKS_DIR / "benchmark_summary.csv", index=False)
    print("=== Aşama 5 Tamamlandı ===")
    return results


if __name__ == "__main__":
    run_stage5()
