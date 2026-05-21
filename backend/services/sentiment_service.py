FRUSTRATION_KEYWORDS = [
    "angry", "frustrated", "useless", "terrible", "worst", "hate",
    "refund", "cancel", "scam", "cheated", "lied", "broken", "never",
    "disgusting", "pathetic", "ridiculous", "unacceptable", "horrible",
    "not working", "doesn't work", "waste", "awful", "bad experience"
]

SATISFACTION_KEYWORDS = [
    "thank", "great", "excellent", "amazing", "love", "perfect",
    "helpful", "awesome", "happy", "satisfied", "good", "nice", "fast"
]

def quick_sentiment_score(text: str) -> float:
    text_lower = text.lower()
    frustration_hits = sum(1 for kw in FRUSTRATION_KEYWORDS if kw in text_lower)
    satisfaction_hits = sum(1 for kw in SATISFACTION_KEYWORDS if kw in text_lower)
    if frustration_hits == 0 and satisfaction_hits == 0:
        return 0.0
    total = frustration_hits + satisfaction_hits
    score = (satisfaction_hits - frustration_hits) / total
    return round(score, 2)

def compute_sentiment_trajectory(scores: list) -> dict:
    if not scores:
        return {"trend": "neutral", "alert": False, "escalate": False}
    avg = sum(scores) / len(scores)
    recent = scores[-3:] if len(scores) >= 3 else scores
    recent_avg = sum(recent) / len(recent)
    is_declining = len(scores) >= 2 and scores[-1] < scores[0]
    escalate = recent_avg < -0.4 or (is_declining and recent_avg < -0.25)
    if recent_avg > 0.2:
        trend = "positive"
    elif recent_avg < -0.4:
        trend = "very_negative"
    elif recent_avg < -0.15:
        trend = "negative"
    else:
        trend = "neutral"
    return {
        "trend": trend,
        "average_score": round(avg, 2),
        "recent_average": round(recent_avg, 2),
        "alert": trend in ["negative", "very_negative"],
        "escalate": escalate,
    }

def get_tone_instruction(trajectory: dict) -> str:
    trend = trajectory.get("trend", "neutral")
    if trend == "positive":
        return "The customer is in a positive mood. Be warm, enthusiastic, and match their energy."
    elif trend == "negative":
        return (
            "The customer is showing frustration. Shift your tone immediately: "
            "be more empathetic, apologetic where appropriate, and solution-focused. "
            "Acknowledge their frustration explicitly before offering solutions."
        )
    elif trend == "very_negative":
        return (
            "The customer is highly frustrated. Be extremely empathetic and calm. "
            "Do NOT be defensive. Apologize sincerely. Offer concrete solutions or compensation. "
            "If you cannot resolve this, prepare to escalate to a human agent."
        )
    else:
        return "Maintain a professional, helpful, and friendly tone."