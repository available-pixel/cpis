import pandas as pd

def generate_insights(df):
    insights = []

    # =========================
    # 🛑 EMPTY DATA CHECK
    # =========================
    if df is None or df.empty:
        return ["No data available for analysis."]

    # =========================
    # 🧹 DATA CLEANING SAFETY
    # =========================
    required_cols = ["status", "category", "keywords"]

    for col in required_cols:
        if col not in df.columns:
            return [f"Missing required data column: {col}"]

    # =========================
    # 📊 BASIC METRICS
    # =========================
    total = len(df)
    urgent = len(df[df["status"] == "urgent"])
    negative = len(df[df["status"] == "negative"])

    urgent_rate = urgent / total
    negative_rate = negative / total

    # =========================
    # 🚪 EARLY INSIGHT THRESHOLD
    # =========================
    if total < 5:
        return [
            "Not enough data for reliable community insights yet.",
            f"Current sample size: {total}/5 minimum required."
        ]

    # =========================
    # 🚨 GLOBAL RISK LEVEL
    # =========================
    if urgent_rate >= 0.4:
        insights.append("🔴 Critical alert: Community is experiencing high levels of urgent issues.")
    elif urgent_rate >= 0.25:
        insights.append("🟠 Warning: Increasing number of urgent cases detected.")
    else:
        insights.append("🟢 Community risk level is currently stable.")

    # =========================
    # 🏷 CATEGORY INTELLIGENCE
    # =========================
    category_counts = df["category"].value_counts()

    top_category = category_counts.idxmax()
    top_category_ratio = category_counts.max() / total

    if top_category_ratio > 0.7:
        insights.append(f"📌 Strong concentration in '{top_category}' indicates a systemic sector issue.")
    else:
        insights.append(f"📌 Most affected sector: {top_category}.")

    # =========================
    # 📈 REAL TREND ANALYSIS (IMPROVED)
    # =========================
    if "timestamp" in df.columns:
        df_sorted = df.sort_values("timestamp")

        mid = len(df_sorted) // 2
        first_half = df_sorted.iloc[:mid]
        second_half = df_sorted.iloc[mid:]

        first_urgent = len(first_half[first_half["status"] == "urgent"])
        second_urgent = len(second_half[second_half["status"] == "urgent"])

        if second_urgent > first_urgent:
            insights.append("📈 Urgency is increasing over time (upward trend detected).")
        elif second_urgent < first_urgent:
            insights.append("📉 Urgency is decreasing over time (improving conditions).")
        else:
            insights.append("📊 No significant change in urgency trend detected.")
    else:
        insights.append("⚠️ No timestamp data available for trend analysis.")

    # =========================
    # 🔑 KEYWORD INTELLIGENCE
    # =========================
    all_keywords = []

    for kws in df["keywords"]:
        if isinstance(kws, list):
            all_keywords.extend(kws)

    if all_keywords:
        keyword_series = pd.Series(all_keywords)

        top_keyword = keyword_series.value_counts().idxmax()
        top_keyword_count = keyword_series.value_counts().max()

        insights.append(
            f"🔎 Frequent issue pattern: '{top_keyword}' appears {top_keyword_count} times."
        )

        if top_keyword_count / len(all_keywords) > 0.4:
            insights.append("⚠️ Strong repetition of a single issue pattern detected.")

    # =========================
    # 📊 SYSTEM HEALTH INSIGHT
    # =========================
    if urgent_rate > 0.3 and negative_rate > 0.5:
        insights.append("🚨 System-wide instability detected: both urgent and negative cases are high.")

    # =========================
    # 📦 FINAL OUTPUT
    # =========================
    return insights