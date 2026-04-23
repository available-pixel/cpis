import re
from textblob import TextBlob
from core.rules import URGENT_PHRASES, NEGATIVE_PHRASES


# =========================
# 🧠 EXPLANATION ENGINE
# =========================
def generate_explanation(result):
    status = result["status"]
    keywords = result["keywords"]
    score = result["score"]

    explanation = []

    if status == "urgent":
        explanation.append("System detected high-priority risk pattern based on multiple critical signals.")

    elif status == "negative":
        explanation.append("System identified moderate-level community issue indicators.")

    else:
        explanation.append("System did not detect significant risk indicators in the input.")

    if keywords:
        explanation.append("Key signals influencing decision: " + ", ".join(keywords))

    explanation.append(f"Final computed risk score: {score}")

    return explanation


# =========================
# 🧹 CLEAN TEXT
# =========================
def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    return text


# =========================
# 🔍 KEYWORD ENGINE
# =========================
def keyword_score(text):

    urgent_hits = 0
    negative_hits = 0

    urgent_matches = []
    negative_matches = []

    # 🔴 URGENT PHRASES
    for phrase in URGENT_PHRASES:
        if phrase in text:
            urgent_hits += 2
            urgent_matches.append(phrase)

    # 🟡 NEGATIVE PHRASES
    for phrase in NEGATIVE_PHRASES:
        if phrase in text:
            negative_hits += 1.5
            negative_matches.append(phrase)

    words = text.split()

    critical_urgent_words = ["fire", "attack", "danger", "emergency", "accident"]

    for w in words:
        if w in critical_urgent_words:
            urgent_hits += 2
            urgent_matches.append(w)

        if w.startswith("lack"):
            negative_hits += 1
            negative_matches.append("lack")

        if "enough" in w:
            negative_hits += 1
            negative_matches.append("enough")

        if "shortage" in w:
            negative_hits += 1.5
            negative_matches.append("shortage")

    return {
        "urgent_hits": urgent_hits,
        "negative_hits": negative_hits,
        "urgent_matches": list(set(urgent_matches)),
        "negative_matches": list(set(negative_matches))
    }


# =========================
# 🧠 MAIN CLASSIFIER
# =========================
def analyze_sentiment(text):

    if not text or len(text.strip()) < 3:
        return {
            "status": "normal",
            "confidence": 0.0,
            "keywords": [],
            "score": 0,
            "polarity": 0.0
        }

    text = clean_text(text)

    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    result = keyword_score(text)

    urgent_hits = result["urgent_hits"]
    negative_hits = result["negative_hits"]

    # =========================
    # ⚖️ SCORING
    # =========================
    sentiment_score = 0

    if polarity <= -0.5:
        sentiment_score += 2
    elif polarity <= -0.1:
        sentiment_score += 1

    rule_score = (urgent_hits * 2) + (negative_hits * 1)

    score = sentiment_score + rule_score

    # =========================
    # 🧭 DECISION ENGINE (FIXED)
    # =========================
    if urgent_hits >= 2 and score >= 4:
        status = "urgent"
    elif score >= 3:
        status = "negative"
    else:
        status = "normal"

    # =========================
    # 📊 CONFIDENCE
    # =========================
    confidence = (
        (abs(polarity) * 0.25) +
        (min(urgent_hits, 5) * 0.12) +
        (min(negative_hits, 5) * 0.08) +
        (min(score / 10, 1.0) * 0.25)
    )

    confidence = round(min(confidence, 0.92), 2)

    # =========================
    # 🧠 KEYWORDS
    # =========================
    detected_keywords = list(set(
        result["urgent_matches"] + result["negative_matches"]
    ))

    cleaned_keywords = []

    for k in detected_keywords:
        if k == "danger" and "in danger" in detected_keywords:
            continue
        if k == "enough" and "not enough" in detected_keywords:
            continue
        cleaned_keywords.append(k)

    detected_keywords = cleaned_keywords

    # =========================
    # 📦 OUTPUT
    # =========================
    return {
        "status": status,
        "confidence": confidence,
        "keywords": detected_keywords,
        "score": score,
        "polarity": round(polarity, 3),
        "explanation": generate_explanation({
            "status": status,
            "keywords": detected_keywords,
            "score": score
        })
    }