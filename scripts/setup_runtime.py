"""Portable runtime installer for OpenJDK 17 and Windows Hadoop winutils."""
from __future__ import annotations

import shutil
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNTIME_DIR = ROOT / ".runtime"
JDK_DIR = RUNTIME_DIR / "jdk17"
HADOOP_BIN_DIR = RUNTIME_DIR / "hadoop" / "bin"

JDK_URL = "https://aka.ms/download-jdk/microsoft-jdk-17-windows-x64.zip"
WINUTILS_URL = "https://raw.githubusercontent.com/kontext-tech/winutils/master/hadoop-3.4.0-win10-x64/bin/winutils.exe"
HADOOP_DLL_URL = "https://raw.githubusercontent.com/kontext-tech/winutils/master/hadoop-3.4.0-win10-x64/bin/hadoop.dll"
HDFS_DLL_URL = "https://raw.githubusercontent.com/kontext-tech/winutils/master/hadoop-3.4.0-win10-x64/bin/hdfs.dll"


def download_file(url: str, dest: Path, label: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f"[SKIP] {label} already exists: {dest}")
        return
    tmp = dest.with_suffix(dest.suffix + ".part")
    print(f"[DOWNLOAD] {label} -> {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as resp, open(tmp, "wb") as out:
        shutil.copyfileobj(resp, out, length=1024 * 1024)
    tmp.replace(dest)
    print(f"[OK] Saved {label} ({dest.stat().st_size / (1024*1024):.2f} MB)")


def find_java_home() -> Path | None:
    if not JDK_DIR.exists():
        return None
    for java_exe in JDK_DIR.rglob("bin/java.exe"):
        return java_exe.parent.parent
    return None


def main() -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    HADOOP_BIN_DIR.mkdir(parents=True, exist_ok=True)

    java_home = find_java_home()
    if java_home is None:
        zip_path = RUNTIME_DIR / "microsoft-jdk-17-windows-x64.zip"
        download_file(JDK_URL, zip_path, "Microsoft OpenJDK 17 x64")
        JDK_DIR.mkdir(parents=True, exist_ok=True)
        print(f"[EXTRACT] Extracting OpenJDK 17 to {JDK_DIR} ...")
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(JDK_DIR)
        zip_path.unlink(missing_ok=True)
        java_home = find_java_home()
    if java_home is None:
        raise RuntimeError("OpenJDK 17 extraction failed: bin/java.exe not found.")
    print(f"[READY] JAVA_HOME = {java_home}")

    download_file(WINUTILS_URL, HADOOP_BIN_DIR / "winutils.exe", "winutils.exe")
    download_file(HADOOP_DLL_URL, HADOOP_BIN_DIR / "hadoop.dll", "hadoop.dll")
    download_file(HDFS_DLL_URL, HADOOP_BIN_DIR / "hdfs.dll", "hdfs.dll")
    print(f"[READY] HADOOP_HOME = {HADOOP_BIN_DIR.parent}")


if __name__ == "__main__":
    main()
