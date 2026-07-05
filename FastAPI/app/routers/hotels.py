from fastapi import APIRouter
from app.schemas import HotelsRequest, GenericJSONResponse
# from app.services.bedrock_service import invoke_text, safe_json
from app.services.gemini_service import invoke_text, safe_json
from app.routers.itinerary import SYSTEM_TMPL

router = APIRouter(prefix="/ai/hotels", tags=["hotels"])


@router.post("", response_model=GenericJSONResponse)
def generate_hotels(req: HotelsRequest):
    p = req.prefs
    system = SYSTEM_TMPL.format(**p.model_dump())
    prompt = (
        f"Suggest 4 hotels in {p.destination} for {p.budget} budget, {p.travelers}. "
        f'Return JSON: {{"hotels":[{{"name":"...","stars":4,"price":"₹3,500/night",'
        f'"location":"...","highlights":"...","amenities":["WiFi","Parking"],'
        f'"tag":"Best for couples"}}]}}'
    )
    raw = invoke_text(system, [{"role": "user", "content": prompt}])
    try:
        data = safe_json(raw)
    except ValueError:
        data = {
            "hotels": [{
                "name": "Hotel recommendations",
                "stars": 3,
                "price": "Varies",
                "location": p.destination,
                "highlights": raw.strip()[:600] or f"Look for well-reviewed stays in {p.destination}.",
                "amenities": [],
                "tag": "AI summary",
            }]
        }
    data.setdefault("hotels", [])
    return {"data": data}
