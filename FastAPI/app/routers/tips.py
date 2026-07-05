from fastapi import APIRouter
from app.schemas import TipsRequest, GenericJSONResponse
# from app.services.bedrock_service import invoke_text, safe_json
from app.services.gemini_service import invoke_text, safe_json
from app.routers.itinerary import SYSTEM_TMPL

router = APIRouter(prefix="/ai/tips", tags=["tips"])


@router.post("", response_model=GenericJSONResponse)
def generate_tips(req: TipsRequest):
    p = req.prefs
    system = SYSTEM_TMPL.format(**p.model_dump())
    prompt = (
        f"Give 6 essential travel tips for {p.destination} for {p.trip_type} travelers. "
        'Return JSON exactly like this: '
        '{"tips":[{"title":"Short title","body":"2-sentence practical tip"}]}'
    )
    raw = invoke_text(system, [{"role": "user", "content": prompt}])
    try:
        data = safe_json(raw)
    except ValueError:
        data = {
            "tips": [{
                "title": "Travel tip",
                "body": raw.strip()[:600] or f"Plan ahead and confirm local details before traveling in {p.destination}.",
            }]
        }
    data.setdefault("tips", [])
    return {"data": data}
