from fastapi import APIRouter
from app.schemas import ChatRequest, ChatResponse
# from app.services.bedrock_service import invoke_text
from app.services.gemini_service import invoke_text

router = APIRouter(prefix="/ai/chat", tags=["chat"])

SYSTEM_TMPL = """You are an expert travel concierge specialising in {destination}.

USER PROFILE:
- Destination: {destination}
- Dates: {checkin} to {checkout} ({duration})
- Style: {trip_type}
- Budget: {budget}
- Travelers: {travelers}
- Interests: {interests}

Respond conversationally in plain text. Be warm, specific, and practical.
Max 200 words. Use real place names in {destination}."""


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest):
    p = req.prefs
    system = SYSTEM_TMPL.format(**p.model_dump())
    messages = [{"role": m.role, "content": m.content} for m in req.history[-10:]]
    messages.append({"role": "user", "content": req.message})
    reply = invoke_text(system, messages)
    return {"reply": reply}
