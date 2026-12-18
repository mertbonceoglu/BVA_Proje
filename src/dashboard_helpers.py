"""Dashboard veri yükleme ve canlı MLlib tahmin motoru yardımcıları."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    ANALYTICS_DIR,
    BENCHMARKS_DIR,
    ML_DIR,
    SKILL_DISPLAY_MAP,
)
from src.stage2_nlp_skill_extraction import (
    MULTI_PHRASE_REGEX,
    SINGLE_WORD_VARIANTS,
    SKILL_VARIANT_TO_CANONICAL,
)

_LIVE_SINGLE_SET = set(SINGLE_WORD_VARIANTS.keys())
_LIVE_MULTI_RE = re.compile(MULTI_PHRASE_REGEX)
_LIVE_GO_RAW_RE = re.compile(r"\bGo\b")
_LIVE_GO_CTX_SET = {"developer", "engineer", "programming", "rust", "python", "java", "kubernetes", "backend", "microservices"}
_LIVE_R_RAW_RE = re.compile(r"\bR\b")
_LIVE_R_CTX_SET = {"python", "sql", "sas", "matlab", "statistics", "statistical", "rstudio", "tableau", "analytics"}
_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
    "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were",
    "will", "with", "you", "your", "our", "we", "this", "or", "all",
}


_ROLE_DEFAULT_CLUSTER = {
    "Data Science, AI & Analytics": 1,
    "Cloud, DevOps & Platform Engineering": 4,
    "Frontend, Mobile & Full-Stack": 0,
    "Backend & Software Engineering": 3,
    "Cybersecurity, Network & Systems": 3,
    "IT Management, QA & Enterprise Systems": 5,
}
_TR_I_MAP = str.maketrans("Iİı", "iii")


def extract_skills_live(title: str, description: str) -> tuple[str, list[str]]:
    raw_combined = f"{title} {description}"
    s = raw_combined.translate(_TR_I_MAP).lower()
    s = re.sub(r"\bno\s+sql\b", " nosql ", s)
    s = re.sub(r"c\+\+", " cpp_lang ", s)
    s = re.sub(r"c#", " csharp_lang ", s)
    s = re.sub(r"(?<![a-z0-9])\.net(?:\s+core)?\b", " dotnet_fw ", s)
    s = re.sub(r"ci\s*/\s*cd|ci-cd", " cicd ", s)
    norm = re.sub(r"\s{2,}", " ", re.sub(r"[^a-z0-9_\s]+", " ", s)).strip()

    tokens = norm.split(" ")
    token_set = set(tokens)
    seen = []
    for tok in tokens:
        if tok in _LIVE_SINGLE_SET:
            canon = SKILL_VARIANT_TO_CANONICAL[tok]
            if canon not in seen:
                seen.append(canon)
    for m in _LIVE_MULTI_RE.findall(norm):
        canon = SKILL_VARIANT_TO_CANONICAL.get(m, m)
        if canon not in seen:
            seen.append(canon)
    if _LIVE_GO_RAW_RE.search(raw_combined) and (token_set & _LIVE_GO_CTX_SET) and "golang_skill" not in seen:
        seen.append("golang_skill")
    if _LIVE_R_RAW_RE.search(raw_combined) and (token_set & _LIVE_R_CTX_SET) and "r_lang" not in seen:
        seen.append("r_lang")
    return norm, seen


def predict_live_job(title: str, description: str, predictor: dict) -> dict:
    """Spark MLlib tarafından dışa aktarılan TF-IDF + LogisticRegression + K-Means ağırlıklarıyla anında tahmin yapar."""
    norm_clean, skills = extract_skills_live(title, description)
    ml_text = f"{title.lower()} {title.lower()} {norm_clean} {' '.join(skills)}"
    tokens = [t for t in re.split(r"[^a-z0-9_]+", ml_text) if len(t) >= 2 and t not in _STOP_WORDS]

    vocab = predictor["vocab"]
    vocab_idx = {w: i for i, w in enumerate(vocab)}
    idf = np.asarray(predictor["idf"], dtype=np.float64)
    vec = np.zeros(len(vocab), dtype=np.float64)
    for tok in tokens:
        idx = vocab_idx.get(tok)
        if idx is not None:
            vec[idx] += 1.0
    vec *= idf
    norm_val = np.linalg.norm(vec)
    if norm_val > 0:
        vec /= norm_val

    coef = np.asarray(predictor["lr_coef_matrix"], dtype=np.float64)
    intercept = np.asarray(predictor["lr_intercepts"], dtype=np.float64)
    logits = coef @ vec + intercept
    logits -= np.max(logits)
    probs = np.exp(logits)
    probs /= np.sum(probs)

    best_idx = int(np.argmax(probs))
    prob_list = [
        {
            "role_category": predictor["labels"][i],
            "role_category_tr": predictor["labels_tr"][i],
            "probability": round(float(probs[i]) * 100.0, 2),
        }
        for i in np.argsort(probs)[::-1]
    ]

    # K-Means küme tahmini (Cosine Similarity; beceri çıkmazsa rol tabanlı varsayılan küme)
    sk_vocab = predictor["skill_vocab"]
    sk_idx = {w: i for i, w in enumerate(sk_vocab)}
    sk_idf = np.asarray(predictor["skill_idf"], dtype=np.float64)
    sk_vec = np.zeros(len(sk_vocab), dtype=np.float64)
    for sk in skills:
        i = sk_idx.get(sk)
        if i is not None:
            sk_vec[i] += 1.0
    sk_vec *= sk_idf
    sk_norm = np.linalg.norm(sk_vec)
    pred_role = predictor["labels"][best_idx]
    if sk_norm > 0:
        sk_vec /= sk_norm
        centers = np.asarray(predictor["cluster_centers"], dtype=np.float64)
        center_norms = np.linalg.norm(centers, axis=1, keepdims=True)
        centers_unit = centers / np.maximum(center_norms, 1e-12)
        cos_sims = centers_unit @ sk_vec
        best_cluster = int(np.argmax(cos_sims))
    else:
        best_cluster = _ROLE_DEFAULT_CLUSTER.get(pred_role, 3)

    return {
        "extracted_skills": [SKILL_DISPLAY_MAP.get(s, s) for s in skills],
        "predicted_role": pred_role,
        "predicted_role_tr": predictor["labels_tr"][best_idx],
        "confidence_pct": round(float(probs[best_idx]) * 100.0, 2),
        "probability_pct": round(float(probs[best_idx]) * 100.0, 2),
        "probabilities": prob_list,
        "cluster_name": predictor["cluster_names"][best_cluster],
        "clean_text_preview": norm_clean[:300],
    }


def load_json(path: Path) -> dict | list:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_parquet(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)


def load_all_artifacts() -> dict:
    return {
        "stage1": load_json(ANALYTICS_DIR / "stage1_summary.json"),
        "stage2": load_json(ANALYTICS_DIR / "stage2_summary.json"),
        "stage3": load_json(ANALYTICS_DIR / "stage3_summary.json"),
        "cleaning_examples": load_json(ANALYTICS_DIR / "stage2_cleaning_examples.json"),
        "sample_jobs": load_parquet(ANALYTICS_DIR / "sample_jobs.parquet"),
        "top_skills": load_parquet(ANALYTICS_DIR / "top_skills_5m.parquet"),
        "skill_categories": load_parquet(ANALYTICS_DIR / "skill_categories_5m.parquet"),
        "cooccurrence": load_parquet(ANALYTICS_DIR / "skill_cooccurrence_5m.parquet"),
        "trends_quarterly": load_parquet(ANALYTICS_DIR / "skill_trends_quarterly.parquet"),
        "growth_ranking": load_parquet(ANALYTICS_DIR / "skill_growth_ranking.parquet"),
        "yearly_ranks": load_parquet(ANALYTICS_DIR / "skill_yearly_ranks.parquet"),
        "sector_matrix": load_parquet(ANALYTICS_DIR / "sector_skill_matrix.parquet"),
        "city_summary": load_parquet(ANALYTICS_DIR / "city_skill_summary.parquet"),
        "work_exp": load_parquet(ANALYTICS_DIR / "worktype_experience_summary.parquet"),
        "ml_metrics": load_json(ML_DIR / "ml_metrics.json"),
        "pca_sample": load_parquet(ML_DIR / "cluster_pca_sample.parquet"),
        "live_predictor": load_json(ML_DIR / "live_predictor.json"),
        "benchmarks": load_json(BENCHMARKS_DIR / "benchmark_results.json"),
    }
