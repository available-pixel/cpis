import pandas as pd
import os
from datetime import datetime

DATA_PATH = "data/reports.csv"


# =========================
# 🏗 INITIALIZATION
# =========================
def initialize_storage():
    os.makedirs("data", exist_ok=True)

    if not os.path.exists(DATA_PATH):
        df = pd.DataFrame(columns=[
            "id",
            "timestamp",
            "category",
            "description",
            "severity",
            "status",
            "confidence",
            "keywords"
        ])
        df.to_csv(DATA_PATH, index=False)


# =========================
# 📥 LOAD DATA SAFELY
# =========================
def load_data():
    try:
        df = pd.read_csv(DATA_PATH)

        # ensure keywords is usable list format later
        if "keywords" in df.columns:
            df["keywords"] = df["keywords"].fillna("").apply(
                lambda x: x.split(", ") if isinstance(x, str) and x else []
            )

        return df

    except Exception:
        return pd.DataFrame(columns=[
            "id", "timestamp", "category", "description",
            "severity", "status", "confidence", "keywords"
        ])


# =========================
# 🆔 ID GENERATION
# =========================
def generate_id(df):
    if df.empty or "id" not in df.columns:
        return 1
    return int(df["id"].max()) + 1


# =========================
# 💾 SAVE REPORT (IMPROVED)
# =========================
def save_report(category, description, severity, analysis_result):
    df = load_data()

    # =========================
    # 🛑 INPUT VALIDATION
    # =========================
    if not description or len(description.strip()) < 3:
        return

    try:
        severity = int(severity)
    except:
        severity = 1

    # =========================
    # 🧠 SAFE KEYWORDS HANDLING
    # =========================
    keywords = analysis_result.get("keywords", [])

    if isinstance(keywords, str):
        keywords = [k.strip() for k in keywords.split(",") if k.strip()]

    # =========================
    # 📦 NEW ENTRY
    # =========================
    new_entry = {
        "id": generate_id(df),
        "timestamp": datetime.now().isoformat(),
        "category": category,
        "description": description.strip(),
        "severity": severity,
        "status": analysis_result.get("status", "normal"),
        "confidence": analysis_result.get("confidence", 0.0),
        "keywords": keywords
    }

    # =========================
    # 📊 APPEND + CLEAN
    # =========================
    df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)

    # ensure keywords stored consistently
    df["keywords"] = df["keywords"].apply(
        lambda x: ", ".join(x) if isinstance(x, list) else x
    )

    df.to_csv(DATA_PATH, index=False)


# =========================
# 📊 OPTIONAL: QUICK DATA CHECK
# =========================
def get_raw_data():
    return load_data()


# =========================
# 🔄 RESET DATA
# =========================
def reset_data():
    df = pd.DataFrame(columns=[
        "id",
        "timestamp",
        "category",
        "description",
        "severity",
        "status",
        "confidence",
        "keywords"
    ])
    df.to_csv(DATA_PATH, index=False)