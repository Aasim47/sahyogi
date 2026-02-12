from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from pathlib import Path
from app.models.api_response import success_response, error_response
from app.core.market_projection import generate_market_projection



from app.services.supabase_service import (
    get_farmer_by_phone,
    get_soil_by_farmer_id
)
from app.core.advice_engine import generate_full_advice
from app.core.language import format_advice_response
from app.core.risk_engine import calculate_risk_and_sell_confidence
from app.core.market_projection import generate_market_projection
from app.ai.tts import generate_audio
from app.ai.gemini_explainer import enhance_advisory
from app.services.call_logger import log_call
from app.models.api_response import success_response, error_response

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parents[4]
MARKET_FILE = BASE_DIR / "data" / "market_prices" / "wheat_prices.csv"


class CallRequest(BaseModel):
    phone: str


@router.post("/")
def simulate_call(request: CallRequest):

    farmer = get_farmer_by_phone(request.phone)
    if not farmer:
        return error_response(
            message="Farmer not found",
            error="not_found",
            status_code=404
        )

    soil = get_soil_by_farmer_id(farmer["id"])

    soil_data = {
        "nitrogen": soil.get("nitrogen") if soil else None,
        "phosphorus": soil.get("phosphorus") if soil else None,
        "potassium": soil.get("potassium") if soil else None,
        "ph": soil.get("ph") if soil else None,
    }

    sowing_date = datetime.strptime(
        farmer["sowing_date"], "%Y-%m-%d"
    ).date()

    structured_advice = generate_full_advice(
        crop=farmer["crop"],
        sowing_date=sowing_date,
        soil_data=soil_data,
        market_file_path=str(MARKET_FILE)
    )

    market_projection = generate_market_projection(str(MARKET_FILE))
    # 🔥 Risk Analysis
    risk_analysis = calculate_risk_and_sell_confidence(
        structured_advice,
        market_projection
    )


    # 📊 Market Projection
    market_projection = generate_market_projection(str(MARKET_FILE))

    # 🌍 Language
    language = farmer.get("language", "en")

    # 📝 Base Narrative
    narrative = format_advice_response(
        structured_advice,
        language=language
    )

    # 🧠 Gemini Enhancement
    enhanced_text = enhance_advisory(structured_advice, language)
    if enhanced_text:
        narrative = enhanced_text

    # 🔊 Generate Audio
    audio_path = generate_audio(narrative, language)
    filename = Path(audio_path).name
    audio_url = f"/api/v1/audio/{filename}"

    # 📝 Log Call
    log_call(
        farmer_id=farmer["id"],
        phone=farmer["phone"],
        language=language,
        crop=farmer["crop"],
        crop_stage=structured_advice["crop_stage"],
        market_trend=structured_advice["market_trend"],
        audio_path=audio_url,
        advisory_snapshot=structured_advice
    )

    return success_response(
    data={
        "farmer": farmer["name"],
        "audio_file": audio_url,
        "enhanced_advisory": narrative,
        "summary": structured_advice,
        "risk_analysis": risk_analysis,
        "market_projection": market_projection
    },
    message="Call simulated successfully"
)

