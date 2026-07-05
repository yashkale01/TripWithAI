from fastapi import APIRouter
from app.schemas import ItineraryRequest, GenericJSONResponse
# from app.services.bedrock_service import invoke_text, safe_json
from app.services.gemini_service import invoke_text, safe_json

router = APIRouter(prefix="/ai/itinerary", tags=["itinerary"])

SYSTEM_TMPL = """You are an expert travel concierge specialising in {destination}.

USER PROFILE:
- Destination: {destination}
- Dates: {checkin} to {checkout} ({duration})
- Style: {trip_type}
- Budget: {budget}
- Travelers: {travelers}
- Interests: {interests}

Always respond ONLY with valid compact JSON matching the exact schema requested.
No preamble, no markdown fences, no extra keys. Pure JSON only."""


@router.post("", response_model=GenericJSONResponse)
def generate_itinerary(req: ItineraryRequest):
    p = req.prefs
    print("Itinerary request received:", p)
    system = SYSTEM_TMPL.format(**p.model_dump())
    prompt = (
        f"Generate a {p.duration} itinerary for {p.destination}. "
        f'Return JSON: {{"days":[{{"day":1,"date":"YYYY-MM-DD","title":"Day title",'
        f'"slots":[{{"time":"9:00 AM","activity":"Name","detail":"Short detail",'
        f'"category":"adventure|food|culture|leisure|travel"}}]}}]}} '
        f"Include 3-4 slots per day. Use ONLY real places in {p.destination}."
    )
    raw = invoke_text(system, [{"role": "user", "content": prompt}])
    print(f"DEBUG - Raw AI response: {raw}")
    try:
        data = safe_json(raw)
    except ValueError:
        data = {
            "days": [{
                "day": 1,
                "date": p.checkin,
                "title": f"Explore {p.destination}",
                "slots": [{
                    "time": "9:00 AM",
                    "activity": "Review AI itinerary notes",
                    "detail": raw.strip()[:600] or f"Start with popular places in {p.destination}.",
                    "category": "travel",
                }],
            }]
        }
    data.setdefault("days", [])
    return {"data": data}
