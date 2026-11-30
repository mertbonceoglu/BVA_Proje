"""Proje 12 uçtan uca Büyük Veri Analitiği boru hattı çalıştırıcısı."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.stage1_data_engineering import run_stage1
from src.stage2_nlp_skill_extraction import run_stage2
from src.stage3_spark_analytics import run_stage3
from src.stage4_mllib_models import run_stage4
from src.stage5_benchmarks import run_stage5


STAGES = {
    1: ("Aşama 1: Veri Çekme & 100K/1M/5M Ölçekleme", run_stage1),
    2: ("Aşama 2: Dağıtık NLP & 75+ Beceri Çıkarımı", run_stage2),
    3: ("Aşama 3: Spark SQL, Join & Window Analitiği", run_stage3),
    4: ("Aşama 4: Spark MLlib Sınıflandırma & Kümeleme", run_stage4),
    5: ("Aşama 5: Büyük Veri Performans Deneyleri", run_stage5),
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Proje 12 Uçtan Uca PySpark Pipeline")
    parser.add_argument("--from-stage", type=int, default=1, choices=[1, 2, 3, 4, 5])
    parser.add_argument("--only-stage", type=int, default=None, choices=[1, 2, 3, 4, 5])
    args = parser.parse_args()

    t_all = time.perf_counter()
    target_stages = [args.only_stage] if args.only_stage else [s for s in sorted(STAGES) if s >= args.from_stage]

    for s in target_stages:
        label, fn = STAGES[s]
        print(f"\n>>> BAŞLIYOR: {label}")
        fn()

    print(f"\n[TAMAMLANDI] Seçilen aşamalar toplam {time.perf_counter() - t_all:.1f} saniyede bitti.")


if __name__ == "__main__":
    main()
