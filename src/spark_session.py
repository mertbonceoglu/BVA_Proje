"""Windows uyumlu taşınabilir OpenJDK 17 / Hadoop winutils PySpark oturum yöneticisi."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from src.config import RUNTIME_DIR

if TYPE_CHECKING:
    from pyspark.sql import SparkSession


def configure_spark_env() -> tuple[str | None, str | None]:
    """PySpark JVM başlatılmadan önce JAVA_HOME, HADOOP_HOME ve PATH ayarlarını yapar."""
    jdk_root = RUNTIME_DIR / "jdk17"
    java_home = os.environ.get("JAVA_HOME")
    if jdk_root.exists():
        for java_exe in jdk_root.rglob("bin/java.exe"):
            java_home = str(java_exe.parent.parent)
            break

    if java_home and Path(java_home).exists():
        os.environ["JAVA_HOME"] = java_home
        java_bin = str(Path(java_home) / "bin")
        if java_bin not in os.environ.get("PATH", ""):
            os.environ["PATH"] = java_bin + os.pathsep + os.environ.get("PATH", "")

    hadoop_home_path = RUNTIME_DIR / "hadoop"
    hadoop_home: str | None = None
    if (hadoop_home_path / "bin" / "winutils.exe").exists():
        hadoop_home = str(hadoop_home_path)
        os.environ["HADOOP_HOME"] = hadoop_home
        hadoop_bin = str(hadoop_home_path / "bin")
        if hadoop_bin not in os.environ.get("PATH", ""):
            os.environ["PATH"] = hadoop_bin + os.pathsep + os.environ.get("PATH", "")

    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
    return java_home, hadoop_home


def get_spark_session(
    app_name: str = "Proje12-JobSkillAnalytics",
    master: str = "local[*]",
    driver_memory: str = "12g",
    shuffle_partitions: int = 32,
    auto_broadcast_bytes: int = 32 * 1024 * 1024,
) -> "SparkSession":
    """Yapılandırılmış PySpark SparkSession örneği döndürür."""
    configure_spark_env()
    from pyspark.sql import SparkSession

    builder = (
        SparkSession.builder.appName(app_name)
        .master(master)
        .config("spark.driver.memory", driver_memory)
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.sql.ansi.enabled", "false")
        .config("spark.sql.shuffle.partitions", str(shuffle_partitions))
        .config("spark.sql.autoBroadcastJoinThreshold", str(auto_broadcast_bytes))
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
        .config("spark.sql.parquet.compression.codec", "snappy")
        .config("spark.hadoop.mapreduce.fileoutputcommitter.algorithm.version", "2")
        .config("spark.ui.showConsoleProgress", "false")
    )

    java_opts = "-Duser.language=en -Duser.country=US"
    hadoop_bin = RUNTIME_DIR / "hadoop" / "bin"
    if hadoop_bin.exists():
        java_opts = f"{java_opts} -Djava.library.path={hadoop_bin.as_posix()}"

    builder = builder.config("spark.driver.extraJavaOptions", java_opts).config(
        "spark.executor.extraJavaOptions", java_opts
    )

    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    return spark
