# =========================
# 1. IMPORTS
# =========================
import nltk
import streamlit as st
import os
import plotly.express as px

from core.classifier import analyze_sentiment
from core.processor import initialize_storage, save_report, load_data
from core.analytics import (
    get_basic_stats,
    category_distribution,
    status_distribution,
    compute_crisis_score,
    generate_executive_summary
)
from core.insights import generate_insights


# =========================
# 2. NLP SETUP
# =========================
try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt", quiet=True)


# =========================
# 3. APP CONFIG (ONLY ONCE)
# =========================
st.set_page_config(
    page_title="CPIS Command Center",
    layout="wide"
)

initialize_storage()

# =========================
# 🌸 ROSE THEME (LEVEL 4 UI)
# =========================
st.markdown(
    """
    <style>

    .stApp {
        background: linear-gradient(
            120deg,
            #fff1f4 0%,
            #ffe6eb 40%,
            #fff7f9 100%
        );
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    div[data-testid="metric-container"] {
        background: rgba(255,255,255,0.75);
        border: 1px solid #ffd1dc;
        padding: 16px;
        border-radius: 16px;
        box-shadow: 0 6px 18px rgba(255,105,135,0.15);
    }

    section[data-testid="stSidebar"] {
        background-color: #fff3f6;
        border-right: 1px solid #ffd1dc;
    }

    div.stButton > button {
        background: linear-gradient(90deg, #ff6f91, #ff4f7a);
        color: white;
        border-radius: 10px;
        border: none;
    }

    div.stButton > button:hover {
        transform: scale(1.02);
    }

    h1, h2, h3 {
        color: #b0124a;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================
# 🏷 TITLE (COMMAND CENTER STYLE)
# =========================
st.markdown(
    "<h1 style='text-align:center;'>🥇 Community Problem Intelligence System — Command Center</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;color:gray;'>AI-powered civic intelligence & crisis monitoring system</p>",
    unsafe_allow_html=True
)

st.markdown("---")


# =========================
# 📌 SIDEBAR NAVIGATION
# =========================
with st.sidebar:
    st.title("📌 CPIS Panel")

    menu = st.radio(
        "Navigation",
        ["🏠 Submit Report", "📊 Dashboard", "🧠 Insights", "⚙️ Admin"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.caption("Real-time Civic Intelligence System")


# =========================
# 📦 DATA LOADER
# =========================
def get_data():
    return load_data()


# =========================================================
# 🏠 SUBMIT REPORT
# =========================================================
if menu == "🏠 Submit Report":

    st.header("Submit a Community Problem")

    category = st.selectbox(
        "Category",
        ["Education", "Health", "Security", "Infrastructure"]
    )

    # =========================
    # 💡 SUGGESTED REPORTS
    # =========================
    st.markdown("### 💡 Need help? Try an example:")

    example_reports = {
        "🔥 Fire emergency": "There is a fire outbreak in the neighborhood and no emergency response is available.",
        "⚠️ Lack of water": "There is a lack of clean water and people do not have enough supply.",
        "💡 No electricity": "There is no electricity in the area for several days causing major disruption.",
        "🏫 Education issue": "Students do not have enough learning materials and lack proper support.",
        "🚨 Security issue": "There was an attack nearby and people are in danger with no help available.",
        "🏥 Health issue": "The clinic lacks basic medical equipment and patients are not receiving proper care."
    }

    selected_example = st.selectbox(
        "Choose an example (optional)",
        ["None"] + list(example_reports.keys())
    )

    # =========================
    # 🧠 INIT STATE
    # =========================
    if "description_input" not in st.session_state:
        st.session_state.description_input = ""

    if "last_example" not in st.session_state:
        st.session_state.last_example = "None"

    # =========================
    # ⚡ ONLY UPDATE WHEN CHANGE HAPPENS
    # =========================
    if selected_example != st.session_state.last_example:
        if selected_example != "None":
            st.session_state.description_input = example_reports[selected_example]
        else:
            st.session_state.description_input = ""

        st.session_state.last_example = selected_example

    # =========================
    # 📝 TEXT AREA
    # =========================
    description = st.text_area(
        "Describe the problem",
        key="description_input",
        placeholder="Example: There is no electricity in my area..."
    )

    # =========================
    # 🎚 Severity
    # =========================
    severity = st.slider("Severity", 1, 5)

    # =========================
    # 🚀 Submit
    # =========================
    if st.button("Submit Report"):

        if description.strip() == "":
            st.warning("Please enter a description.")
        else:
            result = analyze_sentiment(description)
            save_report(category, description, severity, result)

            st.success("Report submitted successfully!")

            # =========================
            # 🚨 STATUS (RESTORED OLD STYLE)
            # =========================
            if result["status"] == "urgent":
                st.error("🚨 URGENT CASE DETECTED")
            elif result["status"] == "negative":
                st.warning("⚠️ NEGATIVE ISSUE DETECTED")
            else:
                st.success("✅ NORMAL SITUATION")

            st.markdown("---")

            # =========================
            # 📊 ANALYSIS RESULT (RESTORED FULL BLOCK)
            # =========================
            st.markdown("## 📊 Analysis Result")

            st.markdown(f"**Status:** {result['status'].upper()}")
            st.markdown(f"**Confidence Score:** {result['confidence']}")

            st.markdown("**Detected Signals:**")

            if result["keywords"]:
                cleaned = [k.replace("*", "") for k in result["keywords"]]
                for kw in cleaned:
                    st.markdown(f"🔹 **{kw}**")
            else:
                st.markdown("_No significant signals detected_")

            st.markdown("---")

            # =========================
            # 🧠 AI EXPLANATION (RESTORED FULL)
            # =========================
            st.markdown("## 🧠 AI Explanation")

            for line in result["explanation"]:
                st.write("•", line)

# =========================================================
# 📊 DASHBOARD (COMMAND CENTER)
# =========================================================
elif menu == "📊 Dashboard":

    st.header("Community Command Dashboard")

    df = get_data()
    stats = get_basic_stats(df)

    # =========================
    # 🚨 LIVE ALERT BANNER
    # =========================
    if stats["most_urgent_count"] > 0:
        st.markdown(
            f"""
            <div style="
                padding:12px;
                border-radius:12px;
                background-color:#ffe6ea;
                border:2px solid #ff4f7a;
                color:#b3002d;
                font-weight:bold;
                text-align:center;">
                🚨 LIVE ALERT: {stats['most_urgent_count']} urgent cases detected
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("---")

    # =========================
    # 📊 METRICS
    # =========================
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("📄 Reports", stats["total_reports"])
    col2.metric("⚠️ Severity", stats["avg_severity"])
    col3.metric("🏷️ Sector", stats["most_common_category"])
    col4.metric("🚨 Urgent", stats["most_urgent_count"])

    st.markdown("---")

    # =========================
    # 🧠 CRISIS INDEX
    # =========================
    st.subheader("🧠 Community Crisis Index")

    crisis_score = compute_crisis_score(df)

    st.progress(min(crisis_score / 100, 1.0))
    st.metric("Crisis Score", f"{crisis_score} / 100")

    if crisis_score > 70:
        st.error("🔴 Critical risk level")
    elif crisis_score > 40:
        st.warning("🟠 Moderate risk level")
    else:
        st.success("🟢 Stable condition")

    st.markdown("---")

    # =========================
    # 📊 PLOTLY VISUALS
    # =========================

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Category Distribution")

        cat = category_distribution(df)
        fig1 = px.bar(
            x=list(cat.keys()),
            y=list(cat.values()),
            labels={"x": "Category", "y": "Count"},
            title="Categories"
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("Status Distribution")

        status = status_distribution(df)
        fig2 = px.pie(
            names=list(status.keys()),
            values=list(status.values()),
            title="Status Breakdown"
        )
        st.plotly_chart(fig2, use_container_width=True)


# =========================================================
# 🧠 INSIGHTS
# =========================================================
elif menu == "🧠 Insights":

    st.header("Community Intelligence Engine")

    df = get_data()
    insights = generate_insights(df)

    st.subheader("AI Insights")

    if insights:
        for i in insights:
            st.info("💡 " + i)
    else:
        st.info("No insights available yet.")

    st.markdown("---")

    st.subheader("Executive Summary")

    summary = generate_executive_summary(df)

    st.success(summary)


# =========================================================
# ⚙️ ADMIN PANEL
# =========================================================
elif menu == "⚙️ Admin":

    st.header("System Administration Panel")

    df = get_data()

    st.subheader("All Reports")

    st.dataframe(df, use_container_width=True)

    st.markdown("---")

    st.subheader("🧨 Danger Zone")

    if "confirm_reset" not in st.session_state:
        st.session_state.confirm_reset = False

    if not st.session_state.confirm_reset:
        if st.button("Reset System", type="primary"):
            st.session_state.confirm_reset = True

    if st.session_state.confirm_reset:

        st.error("⚠️ This action cannot be undone.")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Yes, Reset"):
                if os.path.exists("data/reports.csv"):
                    os.remove("data/reports.csv")

                initialize_storage()

                st.success("System reset successful.")
                st.session_state.confirm_reset = False
                st.rerun()

        with col2:
            if st.button("Cancel"):
                st.session_state.confirm_reset = False