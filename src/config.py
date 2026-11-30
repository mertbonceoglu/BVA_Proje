"""Proje 12 merkezi yapılandırma, ekip kadrosu, veri şemaları ve beceri taksonomisi."""
from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = ROOT_DIR / "data" / "raw"
DATA_SCALED_DIR = ROOT_DIR / "data" / "scaled"
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
ANALYTICS_DIR = ARTIFACTS_DIR / "analytics"
ML_DIR = ARTIFACTS_DIR / "ml"
BENCHMARKS_DIR = ARTIFACTS_DIR / "benchmarks"
DOCS_DIR = ROOT_DIR / "Teslim_Belgeleri"
NOTEBOOKS_DIR = ROOT_DIR / "notebooks"
RUNTIME_DIR = ROOT_DIR / ".runtime"

# Ekip Üyeleri (Proje ile ilgili bilgiler/grup üyeleri.txt ile birebir)
TEAM_MEMBERS = [
    {
        "student_no": "233311006",
        "name": "Mert Bönceoğlu",
        "role_label": "Öğrenci 1",
        "module": "src/stage1_data_engineering.py",
        "tab": "1. Mimari & Veri Mühendisliği",
        "responsibility": "Açık iş ilanı veri setlerini toplama, meslek/alan taksonomi sınıflandırması ve 100K / 1M / 5M CSV & Parquet ölçekleme",
    },
    {
        "student_no": "233311026",
        "name": "Serdar Özen",
        "role_label": "Öğrenci 2",
        "module": "src/stage2_nlp_skill_extraction.py",
        "tab": "2. NLP & Beceri Çıkarımı",
        "responsibility": "Dağıtık metin temizleme (NLP ön-işleme) ve 75+ teknik beceri/teknoloji terimi çıkarım motoru",
    },
    {
        "student_no": "233311032",
        "name": "Taha Kazım Gölbaşı",
        "role_label": "Öğrenci 3",
        "module": "src/stage3_spark_analytics.py",
        "tab": "3. Zaman, Şehir & Sektör Analitiği",
        "responsibility": "Spark SQL, Broadcast Join, Window fonksiyonları ve beceri/şehir/sektör/zaman bazında çok boyutlu aggregation",
    },
    {
        "student_no": "233311103",
        "name": "Ele Hashash",
        "role_label": "Öğrenci 4",
        "module": "src/stage4_mllib_models.py",
        "tab": "4. MLlib Sınıflandırma & Kümeleme",
        "responsibility": "Spark MLlib ile TF-IDF + Logistic Regression / Naive Bayes meslek sınıflandırması ve K-Means / PCA kümeleme",
    },
    {
        "student_no": "233311127",
        "name": "Mulham Zrık",
        "role_label": "Öğrenci 5",
        "module": "src/stage5_benchmarks.py & app.py",
        "tab": "5. Büyük Veri Performans Deneyleri",
        "responsibility": "100K-1M-5M ölçek/format/paralellik benchmark deneyleri ve Streamlit + Plotly interaktif web dashboard",
    },
]

# Açık Kaynak Veri Setleri (HuggingFace / Gerçek İş İlanları)
DATA_SOURCES = [
    {
        "id": "linkedin_2023",
        "label": "LinkedIn Job Postings (2023)",
        "url": "https://huggingface.co/datasets/xanderios/linkedin-job-postings/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet",
        "filename": "linkedin_2023.parquet",
    },
    {
        "id": "linkedin_2024_part0",
        "label": "LinkedIn Job Listings 2024 (Parça 1)",
        "url": "https://huggingface.co/datasets/datastax/linkedin_job_listings/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet",
        "filename": "linkedin_2024_part0.parquet",
    },
    {
        "id": "linkedin_2024_part1",
        "label": "LinkedIn Job Listings 2024 (Parça 2)",
        "url": "https://huggingface.co/datasets/datastax/linkedin_job_listings/resolve/refs%2Fconvert%2Fparquet/default/train/0001.parquet",
        "filename": "linkedin_2024_part1.parquet",
    },
    {
        "id": "na_tech_2025_2026",
        "label": "NA Tech Jobs Enriched (2025-2026)",
        "url": "https://huggingface.co/datasets/arjun10g/na-tech-jobs/resolve/main/curated_enriched/jobs.parquet",
        "filename": "na_tech_2025_2026.parquet",
    },
    {
        "id": "na_tech_companies",
        "label": "NA Tech Companies Metadata (YAML)",
        "url": "https://huggingface.co/datasets/arjun10g/na-tech-jobs/resolve/main/companies/companies.yaml",
        "filename": "companies.yaml",
    },
]

ROLE_CATEGORIES = [
    "Data Science, AI & Analytics",
    "Backend & Software Engineering",
    "Cloud, DevOps & Platform Engineering",
    "Frontend, Mobile & Full-Stack",
    "Cybersecurity, Network & Systems",
    "IT Management, QA & Enterprise Systems",
]

ROLE_CATEGORIES_TR = {
    "Data Science, AI & Analytics": "Veri Bilimi, Yapay Zeka & Analitik",
    "Backend & Software Engineering": "Backend & Yazılım Mühendisliği",
    "Cloud, DevOps & Platform Engineering": "Bulut, DevOps & Platform Mühendisliği",
    "Frontend, Mobile & Full-Stack": "Frontend, Mobil & Full-Stack",
    "Cybersecurity, Network & Systems": "Siber Güvenlik, Ağ & Sistem",
    "IT Management, QA & Enterprise Systems": "BT Yönetimi, QA & Kurumsal Sistemler",
}

SECTORS = [
    "AI & Data Platforms",
    "Cloud & Enterprise SaaS",
    "FinTech & Banking",
    "E-Commerce & Consumer Tech",
    "Cybersecurity & Defense Tech",
    "HealthTech & BioInformatics",
    "IT Consulting & Digital Services",
    "Hardware, Telecom & IoT",
]

QUARTERS = [
    "2023-Q1", "2023-Q2", "2023-Q3", "2023-Q4",
    "2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4",
    "2025-Q1", "2025-Q2", "2025-Q3", "2025-Q4",
    "2026-Q1", "2026-Q2",
]

SCALES = {
    "100k": 100_000,
    "1m": 1_000_000,
    "5m": 5_000_000,
}

# (canonical_token, display_name, skill_category)
# Canonical tokens are matched via native PySpark JVM regex after Stage-2 normalization.
SKILLS_TAXONOMY = [
    # Programlama Dilleri
    ("python", "Python", "Programlama Dilleri"),
    ("sql", "SQL", "Programlama Dilleri"),
    ("java", "Java", "Programlama Dilleri"),
    ("javascript", "JavaScript", "Programlama Dilleri"),
    ("typescript", "TypeScript", "Programlama Dilleri"),
    ("cpp_lang", "C++", "Programlama Dilleri"),
    ("csharp_lang", "C#", "Programlama Dilleri"),
    ("golang_skill", "Go (Golang)", "Programlama Dilleri"),
    ("rust", "Rust", "Programlama Dilleri"),
    ("scala", "Scala", "Programlama Dilleri"),
    ("r_lang", "R", "Programlama Dilleri"),
    ("bash", "Bash / Shell", "Programlama Dilleri"),
    ("kotlin", "Kotlin", "Programlama Dilleri"),
    ("swift", "Swift", "Programlama Dilleri"),
    ("php", "PHP", "Programlama Dilleri"),

    # Yapay Zeka, ML & LLM
    ("machine_learning", "Machine Learning", "Yapay Zeka, ML & LLM"),
    ("deep_learning", "Deep Learning", "Yapay Zeka, ML & LLM"),
    ("generative_ai", "Generative AI", "Yapay Zeka, ML & LLM"),
    ("llm", "LLM", "Yapay Zeka, ML & LLM"),
    ("rag", "RAG", "Yapay Zeka, ML & LLM"),
    ("nlp", "NLP", "Yapay Zeka, ML & LLM"),
    ("pytorch", "PyTorch", "Yapay Zeka, ML & LLM"),
    ("tensorflow", "TensorFlow", "Yapay Zeka, ML & LLM"),
    ("scikit_learn", "Scikit-learn", "Yapay Zeka, ML & LLM"),
    ("langchain", "LangChain", "Yapay Zeka, ML & LLM"),
    ("huggingface", "Hugging Face", "Yapay Zeka, ML & LLM"),
    ("computer_vision", "Computer Vision", "Yapay Zeka, ML & LLM"),
    ("mlops", "MLOps", "Yapay Zeka, ML & LLM"),
    ("openai", "OpenAI / GPT API", "Yapay Zeka, ML & LLM"),

    # Büyük Veri & Veri Mühendisliği
    ("apache_spark", "Apache Spark", "Büyük Veri & Veri Mühendisliği"),
    ("kafka", "Apache Kafka", "Büyük Veri & Veri Mühendisliği"),
    ("airflow", "Apache Airflow", "Büyük Veri & Veri Mühendisliği"),
    ("databricks", "Databricks", "Büyük Veri & Veri Mühendisliği"),
    ("snowflake", "Snowflake", "Büyük Veri & Veri Mühendisliği"),
    ("dbt", "dbt", "Büyük Veri & Veri Mühendisliği"),
    ("hadoop", "Hadoop", "Büyük Veri & Veri Mühendisliği"),
    ("etl", "ETL / ELT", "Büyük Veri & Veri Mühendisliği"),
    ("data_warehouse", "Data Warehouse", "Büyük Veri & Veri Mühendisliği"),
    ("pandas", "Pandas", "Büyük Veri & Veri Mühendisliği"),
    ("parquet", "Apache Parquet", "Büyük Veri & Veri Mühendisliği"),
    ("bigquery", "BigQuery", "Büyük Veri & Veri Mühendisliği"),
    ("redshift", "Amazon Redshift", "Büyük Veri & Veri Mühendisliği"),

    # Bulut & DevOps
    ("aws", "AWS", "Bulut & DevOps"),
    ("azure", "Microsoft Azure", "Bulut & DevOps"),
    ("gcp", "Google Cloud (GCP)", "Bulut & DevOps"),
    ("docker", "Docker", "Bulut & DevOps"),
    ("kubernetes", "Kubernetes", "Bulut & DevOps"),
    ("terraform", "Terraform", "Bulut & DevOps"),
    ("cicd", "CI/CD", "Bulut & DevOps"),
    ("linux", "Linux", "Bulut & DevOps"),
    ("jenkins", "Jenkins", "Bulut & DevOps"),
    ("github_actions", "GitHub Actions", "Bulut & DevOps"),
    ("ansible", "Ansible", "Bulut & DevOps"),
    ("prometheus", "Prometheus", "Bulut & DevOps"),
    ("grafana", "Grafana", "Bulut & DevOps"),

    # Veritabanları & Depolama
    ("postgresql", "PostgreSQL", "Veritabanları & Depolama"),
    ("mysql", "MySQL", "Veritabanları & Depolama"),
    ("mongodb", "MongoDB", "Veritabanları & Depolama"),
    ("redis", "Redis", "Veritabanları & Depolama"),
    ("elasticsearch", "Elasticsearch", "Veritabanları & Depolama"),
    ("oracle_db", "Oracle DB", "Veritabanları & Depolama"),
    ("dynamodb", "DynamoDB", "Veritabanları & Depolama"),
    ("cassandra", "Apache Cassandra", "Veritabanları & Depolama"),

    # Web, Backend & API Framework
    ("react", "React", "Web & Backend Framework"),
    ("nodejs", "Node.js", "Web & Backend Framework"),
    ("angular", "Angular", "Web & Backend Framework"),
    ("nextjs", "Next.js", "Web & Backend Framework"),
    ("dotnet_fw", ".NET", "Web & Backend Framework"),
    ("spring_boot", "Spring Boot", "Web & Backend Framework"),
    ("fastapi", "FastAPI", "Web & Backend Framework"),
    ("django", "Django", "Web & Backend Framework"),
    ("graphql", "GraphQL", "Web & Backend Framework"),
    ("rest_api", "REST API", "Web & Backend Framework"),
    ("microservices", "Microservices", "Web & Backend Framework"),

    # BI & Veri Görselleştirme
    ("tableau", "Tableau", "BI & Veri Görselleştirme"),
    ("power_bi", "Power BI", "BI & Veri Görselleştirme"),
    ("excel", "Excel", "BI & Veri Görselleştirme"),
    ("looker", "Looker", "BI & Veri Görselleştirme"),

    # Siber Güvenlik & Mühendislik Pratikleri
    ("git", "Git", "Siber Güvenlik & Pratikler"),
    ("agile", "Agile / Scrum", "Siber Güvenlik & Pratikler"),
    ("cybersecurity", "Cybersecurity", "Siber Güvenlik & Pratikler"),
    ("iam", "IAM / Zero Trust", "Siber Güvenlik & Pratikler"),
    ("siem", "SIEM / SOC", "Siber Güvenlik & Pratikler"),
]

SKILL_DISPLAY_MAP = {tok: disp for tok, disp, _ in SKILLS_TAXONOMY}
SKILL_CATEGORY_MAP = {tok: cat for tok, _, cat in SKILLS_TAXONOMY}
SKILL_TOKENS = [tok for tok, _, _ in SKILLS_TAXONOMY]
