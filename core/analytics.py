import pandas as pd


def get_basic_stats(df):
    """
    Return key statistics from the dataset.
    """
    if df.empty:
        return {
            "total_reports": 0,
            "avg_severity": 0,
            "most_common_category": None,
            "most_urgent_count": 0
        }

    return {
        "total_reports": len(df),
        "avg_severity": round(df["severity"].mean(), 2),
        "most_common_category": df["category"].mode()[0],
        "most_urgent_count": len(df[df["status"] == "urgent"])
    }


def category_distribution(df):
    """
    Count problems per category.
    """
    if df.empty:
        return {}

    return df["category"].value_counts().to_dict()


def status_distribution(df):
    """
    Count problems by status (urgent, negative, normal).
    """
    if df.empty:
        return {}

    return df["status"].value_counts().to_dict()


def top_critical_issues(df, top_n=5):
    """
    Return the most critical problems based on severity and urgency.
    """
    if df.empty:
        return pd.DataFrame()

    df_sorted = df.sort_values(
        by=["status", "severity"],
        ascending=[False, False]
    )

    return df_sorted.head(top_n)

# =========================
# 💥 CRISIS SCORE (0–100)
# =========================
def compute_crisis_score(df):
    if df.empty:
        return 0

    total = len(df)

    urgent = len(df[df["status"] == "urgent"])
    negative = len(df[df["status"] == "negative"])

    urgent_rate = urgent / total
    negative_rate = negative / total
    avg_severity = df["severity"].mean() if "severity" in df.columns else 3

    # =========================
    # 💥 NEW WEIGHTED MODEL
    # =========================
    score = (
        urgent_rate * 70 +          # 🔥 stronger weight
        negative_rate * 20 +
        (avg_severity / 5) * 10
    )

    # =========================
    # 🚨 CRITICAL BOOST
    # =========================
    if urgent_rate > 0.4:
        score += 10

    if urgent_rate > 0.6:
        score += 10

    return round(min(score, 100), 1)


# =========================
# 📄 EXECUTIVE SUMMARY
# =========================
def generate_executive_summary(df):
    if df.empty:
        return "No data available for analysis."

    total = len(df)
    urgent = len(df[df["status"] == "urgent"])
    top_category = df["category"].value_counts().idxmax()

    urgent_rate = (urgent / total) * 100

    summary = f"""
Community Report Overview:
- Total reports analyzed: {total}
- Urgent cases: {urgent} ({urgent_rate:.1f}%)
- Most affected sector: {top_category}

Conclusion:
The community shows a {'high' if urgent_rate > 30 else 'moderate' if urgent_rate > 15 else 'low'} level of risk exposure. 
Immediate attention is {'required' if urgent_rate > 30 else 'recommended' if urgent_rate > 15 else 'not critical at this stage'}.
"""

    return summary


def generate_insights(df):
    """
    Generate human-readable insights (VERY IMPORTANT for your CV).
    """

    if df.empty:
        return ["No data available yet."]

    insights = []

    total = len(df)

    # 📊 Category insight
    top_category = df["category"].mode()[0]
    insights.append(
        f"Most reported issues are in '{top_category}' category."
    )

    # 🚨 Urgency insight
    urgent_count = len(df[df["status"] == "urgent"])
    if urgent_count > 0:
        insights.append(
            f"{urgent_count} out of {total} reports are classified as urgent."
        )

    # ⚠️ Severity insight
    avg_severity = df["severity"].mean()
    if avg_severity >= 4:
        insights.append(
            "Overall severity is high. Immediate intervention may be required."
        )
    elif avg_severity >= 2:
        insights.append(
            "Moderate level of issues detected in the community."
        )

    # 🔍 Keyword insight
    all_keywords = ",".join(df["keywords"].dropna().astype(str))
    keywords_list = [k.strip() for k in all_keywords.split(",") if k.strip()]

    if keywords_list:
        top_keywords = pd.Series(keywords_list).value_counts().head(3).index.tolist()
        insights.append(
            f"Frequent keywords detected: {', '.join(top_keywords)}."
        )

    return insights