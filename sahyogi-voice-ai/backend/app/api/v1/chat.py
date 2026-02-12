from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime
from pathlib import Path

from app.services.supabase_service import (
    get_farmer_by_phone,
    get_soil_by_farmer_id
)
from app.core.advice_engine import generate_full_advice
from app.ai.gemini_chat import chat_with_context
from app.models.api_response import success_response, error_response

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parents[4]
MARKET_FILE = BASE_DIR / "data" / "market_prices" / "wheat_prices.csv"


class ChatRequest(BaseModel):
    phone: str
    question: str


@router.post("/")
def chat_with_farmer(request: ChatRequest):

    farmer = get_farmer_by_phone(request.phone)

    if not farmer:
        return error_response("Farmer not found", error="not_found", status_code=404)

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

    response_text = chat_with_context(
        structured_advice=structured_advice,
        question=request.question,
        language=farmer.get("language", "en")
    )

    return {
        "farmer": farmer["name"],
        "question": request.question,
        "response": response_text
    }
