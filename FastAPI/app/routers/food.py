from fastapi import APIRouter
from app.schemas import FoodRequest, GenericJSONResponse
# from app.services.bedrock_service import invoke_text, safe_json
from app.services.gemini_service import invoke_text, safe_json
from app.routers.itinerary import SYSTEM_TMPL

router = APIRouter(prefix="/ai/food", tags=["food"])


@router.post("", response_model=GenericJSONResponse)
def generate_food(req: FoodRequest):
    p = req.prefs
    system = SYSTEM_TMPL.format(**p.model_dump())
    prompt = (
        f"List 6 must-eat dishes or restaurants in {p.destination}. "
        'Return JSON exactly like this: '
        '{"items":[{"name":"Dish at Restaurant","type":"local cuisine type",'
        '"price":"price range","description":"short description"}]}'
    )
    raw = invoke_text(system, [{"role": "user", "content": prompt}])
    try:
        data = safe_json(raw)
    except ValueError:
        data = {
            "items": [{
                "name": "Food recommendations",
                "type": "local cuisine",
                "price": "Varies",
                "description": raw.strip()[:600] or f"Try local specialties in {p.destination}.",
            }]
        }
    data.setdefault("items", [])
    return {"data": data}
