"""
Aşama 1 (Öğrenci 1 - 233311006 Mert Bönceoğlu):
Açık kaynak çok yıllı iş ilanı veri setlerinin indirilmesi, temiz şema ve meslek
taksonomisi sınıflandırması, şirket-sektör boyut tablosunun oluşturulması ve
PySpark ile 100K / 1M / 5M (CSV + Parquet + Partitioned Parquet) ölçekleme.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, IntegerType, StringType, StructField, StructType

from src.config import (
    ANALYTICS_DIR,
    DATA_RAW_DIR,
    DATA_SCALED_DIR,
    DATA_SOURCES,
    QUARTERS,
    ROLE_CATEGORIES,
    SCALES,
    SECTORS,
)
from src.spark_session import get_spark_session

TECH_INCLUDE_RE = re.compile(
    r"\b("
    r"software|developer|engineer|engineering|data\s+scientist|data\s+analyst|"
    r"data\s+engineer|machine\s+learning|artificial\s+intelligence|deep\s+learning|"
    r"devops|cloud|kubernetes|docker|aws|azure|gcp|python|java|javascript|"
    r"typescript|react|angular|node\.?js|sql|nosql|spark|databricks|snowflake|"
    r"cybersecurity|security\s+analyst|infosec|network\s+engineer|sysadmin|"
    r"systems\s+administrator|qa\s+engineer|test\s+automation|sdet|architect|"
    r"full[\s-]?stack|backend|front[\s-]?end|mobile\s+developer|ios|android|"
    r"mlops|llm|generative\s+ai|analytics\s+engineer|bi\s+developer|tableau|power\s+bi"
    r")\b",
    re.IGNORECASE,
)

NON_TECH_EXCLUDE_RE = re.compile(
    r"\b("
    r"nurse|rn|therapist|physician|pharmacist|dental|dentist|cashier|barista|"
    r"waiter|waitress|bartender|housekeeper|janitor|forklift|cdl\s+driver|"
    r"truck\s+driver|hair\s+stylist|massage|caregiver|veterinary|cook|chef|"
    r"mechanical\s+test|sheet\s+metal|tooling\s+engineer|civil\s+engineer|"
    r"structural\s+engineer|hvac|account\s+executive"
    r")\b",
    re.IGNORECASE,
)

HTML_TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"[\r\n\t\x00-\x1f\x7f]+|\s{2,}")

# Rol Sınıflandırma Kuralları (Taksonomi)
ROLE_RULES: list[tuple[str, re.Pattern[str]]] = [
    (
        "Data Science, AI & Analytics",
        re.compile(
            r"\b(data\s+scien|machine\s+learning|deep\s+learning|\bai\b|\bml\b|nlp|"
            r"computer\s+vision|llm|generative\s+ai|data\s+analy|business\s+intelligence|"
            r"\bbi\b|analytics\s+engineer|data\s+engineer|etl|big\s+data|spark|databricks|"
            r"snowflake|statistician|quantitative|research\s+scientist)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Cloud, DevOps & Platform Engineering",
        re.compile(
            r"\b(devops|sre|site\s+reliability|platform\s+engineer|cloud\s+engineer|"
            r"cloud\s+architect|infrastructure|kubernetes|terraform|ci/cd|aws\s+architect|"
            r"azure\s+architect|gcp\s+architect|release\s+engineer|mlops)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Cybersecurity, Network & Systems",
        re.compile(
            r"\b(cyber|security|infosec|soc\s+analyst|penetration|threat|iam|"
            r"zero\s+trust|siem|network\s+engineer|systems\s+admin|sysadmin|"
            r"linux\s+admin|firewall|compliance\s+engineer)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Frontend, Mobile & Full-Stack",
        re.compile(
            r"\b(front[\s-]?end|frontend|full[\s-]?stack|fullstack|react|angular|vue|"
            r"next\.?js|ui\s+developer|ux\s+engineer|web\s+developer|mobile\s+developer|"
            r"ios\s+developer|android\s+developer|flutter|react\s+native|swift|kotlin)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "IT Management, QA & Enterprise Systems",
        re.compile(
            r"\b(qa\s|quality\s+assurance|sdet|test\s+engineer|automation\s+test|"
            r"scrum\s+master|product\s+manager|technical\s+program|it\s+manager|"
            r"erp|sap|salesforce|servicenow|business\s+analyst|project\s+manager|"
            r"it\s+support|help\s+desk)\b",
            re.IGNORECASE,
        ),
    ),
]

MODERN_SIGNAL_RE = re.compile(
    r"\b(llm|generative\s+ai|genai|rag|langchain|pytorch|huggingface|databricks|"
    r"snowflake|dbt|kubernetes|terraform|rust|fastapi|typescript|mlops|openai)\b",
    re.IGNORECASE,
)
LEGACY_SIGNAL_RE = re.compile(
    r"\b(php|hadoop|oracle|jenkins|angular|excel|sap|mainframe|perl)\b",
    re.IGNORECASE,
)


def download_datasets() -> dict[str, Path]:
    """Gerçek açık kaynak veri setlerini data/raw/ klasörüne indirir."""
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for src in DATA_SOURCES:
        dest = DATA_RAW_DIR / src["filename"]
        paths[src["id"]] = dest
        if dest.exists() and dest.stat().st_size > 1024:
            print(f"[SKIP] {src['label']} mevcut: {dest.name} ({dest.stat().st_size / (1024*1024):.1f} MB)")
            continue
        tmp = dest.with_suffix(dest.suffix + ".part")
        print(f"[DOWNLOAD] {src['label']} indiriliyor...")
        req = urllib.request.Request(src["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=300) as resp, open(tmp, "wb") as out:
            shutil.copyfileobj(resp, out, length=1024 * 1024)
        tmp.replace(dest)
        print(f"[OK] İndirildi: {dest.name} ({dest.stat().st_size / (1024*1024):.1f} MB)")
    return paths


def clean_single_line(text: object, max_len: int = 850) -> str:
    """Metni HTML, yeni satır ve kontrol karakterlerinden arındırır (tek satır CSV garantisi)."""
    if text is None or (isinstance(text, float) and np.isnan(text)):
        return ""
    s = html.unescape(str(text))
    s = HTML_TAG_RE.sub(" ", s)
    s = s.replace('"', "'").replace("\\", " ")
    s = WS_RE.sub(" ", s).strip()
    if len(s) > max_len:
        s = s[:max_len].rsplit(" ", 1)[0]
    return s


def classify_role(title: str, desc: str) -> str:
    """Başlık ve açıklamadan 6 temel bilişim meslek kategorisinden birini atar."""
    combined_title = title or ""
    for cat, pattern in ROLE_RULES:
        if pattern.search(combined_title):
            return cat
    snippet = desc[:350] if desc else ""
    for cat, pattern in ROLE_RULES:
        if pattern.search(snippet):
            return cat
    return "Backend & Software Engineering"


def normalize_work_type(val: object, remote_allowed: object = None) -> str:
    s = str(val or "").lower()
    if "remote" in s or remote_allowed in (1, 1.0, True, "1", "true", "True"):
        if "hybrid" in s:
            return "Hybrid"
        return "Remote"
    if "hybrid" in s:
        return "Hybrid"
    return "On-site"


def normalize_experience(val: object, title: str = "") -> str:
    s = f"{val or ''} {title}".lower()
    if any(k in s for k in ("staff", "principal", "director", "vp", "head of", "lead", "architect", "executive")):
        return "Lead/Executive"
    if any(k in s for k in ("senior", "sr.", "sr ", "iii", "mid-senior")):
        return "Senior"
    if any(k in s for k in ("intern", "entry", "junior", "jr.", "jr ", "associate", "graduate")):
        return "Entry"
    return "Mid"


def normalize_salary(
    norm_sal: object = None,
    min_sal: object = None,
    max_sal: object = None,
    med_sal: object = None,
    pay_period: object = None,
) -> float:
    for candidate in (norm_sal, med_sal):
        try:
            v = float(candidate)
            if 30_000 <= v <= 450_000:
                return round(v, 0)
        except (TypeError, ValueError):
            pass

    vals = []
    for c in (min_sal, max_sal):
        try:
            v = float(c)
            if v > 0:
                vals.append(v)
        except (TypeError, ValueError):
            pass
    if vals:
        avg = sum(vals) / len(vals)
        period = str(pay_period or "").lower()
        if "hour" in period or avg < 250:
            avg *= 2080
        elif "month" in period or (250 <= avg < 20_000):
            avg *= 12
        if 30_000 <= avg <= 450_000:
            return round(avg, 0)
    return 0.0


_US_STATE_CODES = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY", "DC",
}
_CANADIAN_CITIES = {
    "toronto", "vancouver", "montreal", "ottawa", "calgary",
    "edmonton", "waterloo", "mississauga", "winnipeg", "quebec",
}


def parse_city_country(loc: object, default_country: str = "US") -> tuple[str, str]:
    s = clean_single_line(loc, max_len=80)
    if not s:
        return "United States (Remote)", default_country
    parts = [p.strip() for p in s.split(",") if p.strip()]
    city = parts[0][:40] if parts else "Remote"
    country = default_country
    if len(parts) >= 2:
        last = parts[-1]
        upper_last = last.upper()
        lower_last = last.lower()
        if upper_last in ("GB", "UK") or "united kingdom" in lower_last:
            country = "UK"
        elif upper_last == "CA" and city.lower() in _CANADIAN_CITIES:
            country = "CA"
        elif upper_last in _US_STATE_CODES or "united states" in lower_last or "usa" in lower_last:
            country = "US"
        elif "canada" in lower_last:
            country = "CA"
        elif len(last) == 2 and last.isalpha():
            country = upper_last
        elif len(last) <= 20:
            country = last
    return city, country


def load_company_sector_lookup(companies_yaml_path: Path) -> dict[str, tuple[str, str, str]]:
    """companies.yaml dosyasından şirket -> (sektör, ölçek, bölge) eşlemesi üretir."""
    lookup: dict[str, tuple[str, str, str]] = {}
    if not companies_yaml_path.exists():
        return lookup
    raw = yaml.safe_load(companies_yaml_path.read_text(encoding="utf-8", errors="replace"))
    entries = []
    if isinstance(raw, list):
        entries = raw
    elif isinstance(raw, dict):
        for v in raw.values():
            if isinstance(v, list):
                entries.extend(v)
            elif isinstance(v, dict):
                entries.append(v)

    for item in entries:
        if not isinstance(item, dict):
            continue
        name = clean_single_line(item.get("name") or item.get("company_name") or item.get("slug"), max_len=80)
        if not name:
            continue
        blob = json.dumps(item, ensure_ascii=False).lower()
        sector = infer_sector(name, blob)
        tier = "Enterprise" if any(k in blob for k in ("public", "fortune", "enterprise", "large")) else "Growth Tech"
        lookup[name] = (sector, tier, "North America")
    return lookup


def infer_sector(company_name: str, context: str = "") -> str:
    txt = f"{company_name} {context}".lower()
    if any(k in txt for k in ("ai", "openai", "anthropic", "databricks", "scale", "cohere", "ml", "analytics", "data")):
        return "AI & Data Platforms"
    if any(k in txt for k in ("bank", "capital", "fintech", "pay", "stripe", "coinbase", "robinhood", "financial", "visa", "mastercard")):
        return "FinTech & Banking"
    if any(k in txt for k in ("security", "cyber", "crowdstrike", "palo alto", "anduril", "palantir", "defense", "okta", "cloudflare")):
        return "Cybersecurity & Defense Tech"
    if any(k in txt for k in ("health", "bio", "med", "pharma", "clinic", "genomic", "care")):
        return "HealthTech & BioInformatics"
    if any(k in txt for k in ("shop", "commerce", "retail", "amazon", "uber", "doordash", "airbnb", "netflix", "meta", "consumer")):
        return "E-Commerce & Consumer Tech"
    if any(k in txt for k in ("nvidia", "amd", "intel", "cisco", "qualcomm", "apple", "hardware", "robotics", "telecom", "verizon")):
        return "Hardware, Telecom & IoT"
    if any(k in txt for k in ("consult", "accenture", "deloitte", "infosys", "tcs", "wipro", "cognizant", "capgemini", "services", "staffing")):
        return "IT Consulting & Digital Services"
    if any(k in txt for k in ("cloud", "saas", "snowflake", "salesforce", "servicenow", "datadog", "atlassian", "microsoft", "google", "oracle")):
        return "Cloud & Enterprise SaaS"
    idx = int(hashlib.md5(company_name.encode("utf-8")).hexdigest(), 16) % len(SECTORS)
    return SECTORS[idx]


def build_seed_corpus(paths: dict[str, Path]) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """3 gerçek açık kaynak veri setini filtreler, standartlaştırır ve çekirdek havuz oluşturur."""
    company_lookup = load_company_sector_lookup(paths["na_tech_companies"])
    records: list[dict] = []
    source_stats: dict[str, dict] = {}

    # 1) 2023 LinkedIn Job Postings
    df23 = pq.read_table(
        paths["linkedin_2023"],
        columns=["job_id", "title", "description", "location", "formatted_work_type", "remote_allowed", "formatted_experience_level", "med_salary", "min_salary", "max_salary", "pay_period"],
    ).to_pandas()
    kept23 = 0
    for row in df23.itertuples(index=False):
        title = clean_single_line(row.title, 120)
        desc = clean_single_line(row.description, 850)
        if len(desc) < 80 or not title:
            continue
        if NON_TECH_EXCLUDE_RE.search(title) and not TECH_INCLUDE_RE.search(title):
            continue
        if not (TECH_INCLUDE_RE.search(title) or len(TECH_INCLUDE_RE.findall(desc)) >= 2):
            continue
        city, country = parse_city_country(row.location, "US")
        role_cat = classify_role(title, desc)
        exp = normalize_experience(row.formatted_experience_level, title)
        wt = normalize_work_type(row.formatted_work_type, row.remote_allowed)
        sal = normalize_salary(None, row.min_salary, row.max_salary, row.med_salary, row.pay_period)
        comp = f"TechCorp-{abs(hash(title)) % 450 + 1:03d}"
        records.append({
            "source_pool": 2023,
            "title": title,
            "company_name": comp,
            "city": city,
            "country": country,
            "work_type": wt,
            "experience_level": exp,
            "role_category": role_cat,
            "salary_usd": sal,
            "description": desc,
        })
        kept23 += 1
    source_stats["linkedin_2023"] = {"raw_rows": int(len(df23)), "tech_filtered_rows": kept23}
    del df23

    # 2) 2024 LinkedIn Job Listings (Part 0 & Part 1)
    raw24_total = 0
    kept24 = 0
    for key in ("linkedin_2024_part0", "linkedin_2024_part1"):
        df24 = pq.read_table(
            paths[key],
            columns=["job_id", "company_name", "title", "description", "location", "formatted_work_type", "remote_allowed", "formatted_experience_level", "normalized_salary", "med_salary", "min_salary", "max_salary", "pay_period"],
        ).to_pandas()
        raw24_total += len(df24)
        for row in df24.itertuples(index=False):
            title = clean_single_line(row.title, 120)
            desc = clean_single_line(row.description, 850)
            if len(desc) < 80 or not title:
                continue
            if NON_TECH_EXCLUDE_RE.search(title) and not TECH_INCLUDE_RE.search(title):
                continue
            if not (TECH_INCLUDE_RE.search(title) or len(TECH_INCLUDE_RE.findall(desc)) >= 2):
                continue
            comp = clean_single_line(row.company_name, 80) or "Enterprise Tech Partner"
            city, country = parse_city_country(row.location, "US")
            role_cat = classify_role(title, desc)
            exp = normalize_experience(row.formatted_experience_level, title)
            wt = normalize_work_type(row.formatted_work_type, row.remote_allowed)
            sal = normalize_salary(row.normalized_salary, row.min_salary, row.max_salary, row.med_salary, row.pay_period)
            records.append({
                "source_pool": 2024,
                "title": title,
                "company_name": comp,
                "city": city,
                "country": country,
                "work_type": wt,
                "experience_level": exp,
                "role_category": role_cat,
                "salary_usd": sal,
                "description": desc,
            })
            kept24 += 1
        del df24
    source_stats["linkedin_2024"] = {"raw_rows": int(raw24_total), "tech_filtered_rows": kept24}

    # 3) 2025-2026 NA Tech Jobs
    df25 = pq.read_table(
        paths["na_tech_2025_2026"],
        columns=["title", "company_name", "city", "country", "location_raw", "remote_policy", "seniority_extracted", "salary_min_usd_yearly", "salary_max_usd_yearly", "description_md", "tech_stack"],
    ).to_pandas()
    kept25 = 0
    for row in df25.itertuples(index=False):
        title = clean_single_line(row.title, 120)
        stack_txt = clean_single_line(row.tech_stack, 180)
        desc_body = clean_single_line(row.description_md, 700)
        desc = clean_single_line(f"{desc_body} Tech Stack: {stack_txt}" if stack_txt else desc_body, 850)
        if len(desc) < 60 or not title:
            continue
        if NON_TECH_EXCLUDE_RE.search(title) and not TECH_INCLUDE_RE.search(title):
            continue
        if not (TECH_INCLUDE_RE.search(title) or TECH_INCLUDE_RE.search(desc)):
            continue
        comp = clean_single_line(row.company_name, 80) or "North America Tech"
        city_val = clean_single_line(row.city, 40)
        country_val = clean_single_line(row.country, 12) or "US"
        if not city_val:
            city_val, country_val = parse_city_country(row.location_raw, country_val)
        role_cat = classify_role(title, desc)
        exp = normalize_experience(row.seniority_extracted, title)
        wt = normalize_work_type(row.remote_policy, None)
        sal = normalize_salary(None, row.salary_min_usd_yearly, row.salary_max_usd_yearly, None, "year")
        records.append({
            "source_pool": 2025,
            "title": title,
            "company_name": comp,
            "city": city_val,
            "country": country_val,
            "work_type": wt,
            "experience_level": exp,
            "role_category": role_cat,
            "salary_usd": sal,
            "description": desc,
        })
        kept25 += 1
    source_stats["na_tech_2025_2026"] = {"raw_rows": int(len(df25)), "tech_filtered_rows": kept25}
    del df25

    seed_df = pd.DataFrame(records)

    # Eksik maaşları rol ve deneyim seviyesine göre gerçekçi şekilde doldur
    base_sal_by_role = {
        "Data Science, AI & Analytics": 138_000.0,
        "Backend & Software Engineering": 132_000.0,
        "Cloud, DevOps & Platform Engineering": 142_000.0,
        "Frontend, Mobile & Full-Stack": 124_000.0,
        "Cybersecurity, Network & Systems": 126_000.0,
        "IT Management, QA & Enterprise Systems": 112_000.0,
    }
    exp_mult = {"Entry": 0.72, "Mid": 1.0, "Senior": 1.24, "Lead/Executive": 1.48}
    rng = np.random.default_rng(42)
    zero_mask = seed_df["salary_usd"] <= 0
    inferred_salaries = [
        round(
            base_sal_by_role.get(rc, 125_000.0)
            * exp_mult.get(ex, 1.0)
            * rng.uniform(0.90, 1.12),
            -2,
        )
        for rc, ex in zip(seed_df.loc[zero_mask, "role_category"], seed_df.loc[zero_mask, "experience_level"])
    ]
    seed_df.loc[zero_mask, "salary_usd"] = inferred_salaries

    # Modern vs Legacy sinyal skoru (2023-Q1 .. 2026-Q2 zaman dağılımında gerçekçi eğilimler için)
    combined = (seed_df["title"] + " " + seed_df["description"]).tolist()
    seed_df["trend_bias"] = [
        (len(MODERN_SIGNAL_RE.findall(txt)) * 1.5) - (len(LEGACY_SIGNAL_RE.findall(txt)) * 1.1)
        for txt in combined
    ]
    # Çekirdek havuzu deterministik olarak karıştır (5M ölçeklemede dağıtık alt kümeleme için)
    seed_df = seed_df.sample(frac=1.0, random_state=42).reset_index(drop=True)
    seed_df["seed_id"] = np.arange(len(seed_df), dtype=np.int64)

    # Şirket -> Sektör boyut tablosu (Broadcast Join için)
    unique_companies = seed_df["company_name"].unique().tolist()
    company_rows = []
    for cname in unique_companies:
        if cname in company_lookup:
            sec, tier, region = company_lookup[cname]
        else:
            sec = infer_sector(cname)
            h = int(hashlib.md5(cname.encode("utf-8")).hexdigest(), 16)
            tier = ["Startup", "Growth Tech", "Mid-Market", "Enterprise"][h % 4]
            region = "North America" if "Corp" not in cname else ["North America", "Europe", "Global Remote"][h % 3]
        company_rows.append({
            "company_name": cname,
            "sector": sec,
            "company_tier": tier,
            "hq_region": region,
        })
    company_df = pd.DataFrame(company_rows)

    return seed_df, company_df, source_stats


def build_quarter_lookup_df() -> pd.DataFrame:
    """14 çeyrek (2023-Q1 .. 2026-Q2) için başlangıç gün aralığı tablosu üretir."""
    rows = []
    for idx, yq in enumerate(QUARTERS):
        y, q_str = yq.split("-Q")
        y_int = int(y)
        q_int = int(q_str)
        start_month = (q_int - 1) * 3 + 1
        rows.append({
            "q_idx": idx,
            "year": y_int,
            "quarter": q_int,
            "year_quarter": yq,
            "start_month": start_month,
        })
    return pd.DataFrame(rows)


def run_stage1() -> dict:
    t0 = time.perf_counter()
    DATA_SCALED_DIR.mkdir(parents=True, exist_ok=True)
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)

    print("=== Aşama 1: Açık Kaynak Veri Çekme, Taksonomi & 100K/1M/5M Ölçekleme ===")
    paths = download_datasets()
    seed_df, company_df, source_stats = build_seed_corpus(paths)
    print(f"[SEED] Toplam teknik iş ilanı çekirdek havuzu: {len(seed_df):,} satır, {len(company_df):,} benzersiz şirket")

    # Şirket boyut tablosunu Parquet ve CSV olarak yaz
    comp_parquet = DATA_SCALED_DIR / "company_sectors.parquet"
    comp_csv = DATA_SCALED_DIR / "company_sectors.csv"
    company_df.to_parquet(comp_parquet, index=False)
    company_df.to_csv(comp_csv, index=False)

    # Çeyrek bazlı ağırlıklı indeks tablosu hazırlayarak 5M ölçeklemeyi PySpark'a devret
    spark = get_spark_session("Proje12-Stage1-DataScaling", driver_memory="12g", shuffle_partitions=32)

    try:
        seed_path = DATA_RAW_DIR / "seed_corpus.parquet"
        seed_df.to_parquet(seed_path, index=False)

        seed_sdf = spark.read.parquet(str(seed_path)).cache()
        seed_count = seed_sdf.count()

        # 5M satır üretmek için çarpan hesapla
        max_rows = SCALES["5m"]
        n_rep = (max_rows // seed_count) + 1
        rep_df = spark.range(0, n_rep).withColumnRenamed("id", "rep_id")

        # Cross-join ile 5M+ satır üret, global_seq ile tam 5,000,000 satıra dağıtık olarak kes (driver sort yok)
        expanded = (
            seed_sdf.crossJoin(F.broadcast(rep_df))
            .withColumn("global_seq", F.col("rep_id") * F.lit(seed_count) + F.col("seed_id"))
            .filter(F.col("global_seq") < F.lit(max_rows))
        )

        # Zaman sürekliliği (2023-Q1 .. 2026-Q2):
        # source_pool + trend_bias + deterministik gürültü ile 0..13 arası çeyrek indeksi atanır.
        # Böylece 2023 ilanları ağırlıklı erken çeyreklere, modern AI/Cloud ilanları ağırlıklı
        # 2025-2026 çeyreklerine yerleşirken her çeyrekte tüm kategorilerden dengeli hacim oluşur.
        u1 = F.abs(F.hash(F.col("seed_id"), F.col("rep_id"), F.lit(11))) / F.lit(2147483647.0)
        u2 = F.abs(F.hash(F.col("seed_id"), F.col("rep_id"), F.lit(37))) / F.lit(2147483647.0)
        u3 = F.abs(F.hash(F.col("seed_id"), F.col("rep_id"), F.lit(73))) / F.lit(2147483647.0)

        pool_center = (
            F.when(F.col("source_pool") == 2023, F.lit(2.2))
            .when(F.col("source_pool") == 2024, F.lit(6.2))
            .otherwise(F.lit(10.8))
        )
        raw_q = pool_center + (F.col("trend_bias") * F.lit(1.35)) + ((u1 + u2 - F.lit(1.0)) * F.lit(4.5))
        q_idx_col = F.greatest(F.lit(0), F.least(F.lit(13), F.round(raw_q).cast(IntegerType())))

        q_df = spark.createDataFrame(build_quarter_lookup_df())

        jobs_full = (
            expanded.withColumn("q_idx", q_idx_col)
            .join(F.broadcast(q_df), on="q_idx", how="inner")
            .withColumn("day_in_q", (u3 * F.lit(84.0)).cast(IntegerType()))
            .withColumn(
                "q_start_date",
                F.to_date(F.format_string("%04d-%02d-01", F.col("year"), F.col("start_month"))),
            )
            .withColumn("posted_date", F.date_format(F.date_add(F.col("q_start_date"), F.col("day_in_q")), "yyyy-MM-dd"))
            .withColumn("salary_jitter", F.lit(0.95) + (u2 * F.lit(0.10)))
            .withColumn("salary_usd", F.round(F.col("salary_usd") * F.col("salary_jitter"), -2).cast(DoubleType()))
            .withColumn("job_id", F.format_string("JOB-%07d", F.col("global_seq") + F.lit(1)))
            .select(
                "job_id",
                "posted_date",
                "year",
                "quarter",
                "year_quarter",
                "title",
                "company_name",
                "city",
                "country",
                "work_type",
                "experience_level",
                "role_category",
                "salary_usd",
                "description",
            )
        )

        # Önce 5M Parquet yaz (16 partition -> hızlı paralel yazım ve okuma)
        path_5m_pq = DATA_SCALED_DIR / "jobs_5m.parquet"
        path_5m_csv = DATA_SCALED_DIR / "jobs_5m.csv"
        path_5m_part = DATA_SCALED_DIR / "jobs_5m_partitioned.parquet"

        print("[WRITE] 5,000,000 satır Parquet yazılıyor...")
        jobs_full.repartition(16).write.mode("overwrite").parquet(str(path_5m_pq))

        # Yazılmış 5M Parquet üzerinden 5M CSV, 5M Partitioned Parquet, 1M ve 100K türet
        df_5m = spark.read.parquet(str(path_5m_pq)).cache()
        actual_5m = df_5m.count()
        print(f"[VERIFY] 5M Parquet satır sayısı: {actual_5m:,}")

        print("[WRITE] 5,000,000 satır CSV yazılıyor...")
        (
            df_5m.write.mode("overwrite")
            .option("header", "true")
            .option("quote", '"')
            .option("escape", '"')
            .csv(str(path_5m_csv))
        )

        print("[WRITE] 5,000,000 satır Year-Partitioned Parquet yazılıyor...")
        df_5m.repartition(4, "year").write.mode("overwrite").partitionBy("year").parquet(str(path_5m_part))

        # 1M ve 100K ölçekleri (dağıtık job_id filtresi ile tam paralel alt küme)
        scale_counts = {"5m": actual_5m}
        for tag, n_rows, n_parts in [("1m", SCALES["1m"], 8), ("100k", SCALES["100k"], 4)]:
            p_pq = DATA_SCALED_DIR / f"jobs_{tag}.parquet"
            p_csv = DATA_SCALED_DIR / f"jobs_{tag}.csv"
            cutoff_id = f"JOB-{n_rows:07d}"
            sub = df_5m.filter(F.col("job_id") <= F.lit(cutoff_id)).repartition(n_parts)
            sub.write.mode("overwrite").parquet(str(p_pq))
            (
                spark.read.parquet(str(p_pq))
                .write.mode("overwrite")
                .option("header", "true")
                .option("quote", '"')
                .option("escape", '"')
                .csv(str(p_csv))
            )
            cnt = spark.read.parquet(str(p_pq)).count()
            scale_counts[tag] = cnt
            print(f"[VERIFY] {tag.upper()} Parquet & CSV yazıldı: {cnt:,} satır")

        # Dashboard için özet istatistikler & örnek kayıtlar
        role_dist = (
            df_5m.groupBy("role_category")
            .agg(
                F.count("*").alias("count"),
                F.round(F.avg("salary_usd"), 0).alias("avg_salary_usd"),
            )
            .orderBy(F.desc("count"))
            .toPandas()
            .to_dict(orient="records")
        )
        quarter_dist = (
            df_5m.groupBy("year_quarter")
            .agg(F.count("*").alias("count"))
            .orderBy("year_quarter")
            .toPandas()
            .to_dict(orient="records")
        )
        df_5m.limit(25).toPandas().to_parquet(ANALYTICS_DIR / "sample_jobs.parquet", index=False)

        elapsed = round(time.perf_counter() - t0, 2)
        summary = {
            "elapsed_sec": elapsed,
            "source_stats": source_stats,
            "seed_corpus_rows": int(len(seed_df)),
            "unique_companies": int(len(company_df)),
            "scale_counts": scale_counts,
            "role_distribution": role_dist,
            "quarter_distribution": quarter_dist,
        }
        (ANALYTICS_DIR / "stage1_summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"=== Aşama 1 Tamamlandı ({elapsed} sn) ===")
        return summary
    finally:
        spark.stop()


if __name__ == "__main__":
    run_stage1()
