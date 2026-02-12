from typing import Dict


def calculate_risk_and_sell_confidence(
    advice_data: Dict,
    market_projection: Dict
) -> Dict:

    score = 50  # neutral baseline
    factors = {}

    # --------------------------
    # MARKET TREND (Primary)
    # --------------------------
    trend = advice_data.get("market_trend")

    if trend == "rising":
        score += 30
        factors["market_trend"] = "+30 (Rising market)"
    elif trend == "stable":
        score += 5
        factors["market_trend"] = "+5 (Stable market)"
    elif trend == "falling":
        score -= 25
        factors["market_trend"] = "-25 (Falling market)"
    else:
        factors["market_trend"] = "0 (Unknown trend)"

    # --------------------------
    # CROP STAGE
    # --------------------------
    stage = advice_data.get("crop_stage")

    if stage in ["Maturity", "Harvest"]:
        score += 25
        factors["crop_stage"] = "+25 (Optimal selling stage)"
    elif stage == "Flowering":
        score += 10
        factors["crop_stage"] = "+10 (Approaching maturity)"
    elif stage in ["Tillering", "Germination", "Sowing"]:
        score -= 15
        factors["crop_stage"] = "-15 (Too early to sell)"
    else:
        factors["crop_stage"] = "0 (Unknown stage)"

    # --------------------------
    # SOIL CONDITION
    # --------------------------
    soil_advice = advice_data.get("soil_advice", [])

    if soil_advice:
        score -= 10
        factors["soil_health"] = "-10 (Soil issues detected)"
    else:
        score += 10
        factors["soil_health"] = "+10 (Healthy soil)"

    # --------------------------
    # PROJECTION INFLUENCE (Light Impact)
    # --------------------------
    percent_7 = market_projection.get("percent_change_7_days", 0)
    percent_14 = market_projection.get("percent_change_14_days", 0)
    volatility = market_projection.get("volatility", 0)

    projection_adjustment = 0

    if percent_7 > 3:
        score += 8
        projection_adjustment += 8
    if percent_14 > 5:
        score += 10
        projection_adjustment += 10

    if projection_adjustment > 0:
        factors["projection_boost"] = f"+{projection_adjustment} (Positive price projection)"
    else:
        factors["projection_boost"] = "0 (No significant projection impact)"

    # Volatility penalty (small)
    if volatility > 120:
        score -= 5
        factors["volatility"] = "-5 (High market volatility)"
    else:
        factors["volatility"] = "0 (Stable volatility)"

    # --------------------------
    # Clamp Score
    # --------------------------
    score = max(0, min(100, score))
    sell_confidence = score

    # --------------------------
    # Recommendation Logic
    # --------------------------
    if score >= 80:
        recommendation = "Strong Sell Opportunity"
    elif score >= 65:
        recommendation = "Moderate Sell Opportunity"
    elif score >= 45:
        recommendation = "Neutral / Monitor Market"
    else:
        recommendation = "High Risk - Avoid Selling"

    explanation = (
        f"Final score {score} calculated using weighted agronomy factors "
        f"with light statistical projection adjustment."
    )

    return {
        "risk_score": score,
        "sell_confidence": sell_confidence,
        "recommendation": recommendation,
        "risk_factors": factors,
        "explanation": explanation
    }
