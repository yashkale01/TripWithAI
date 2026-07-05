from fastapi import APIRouter
from app.schemas import VisionRequest, ChatResponse
# from app.services.bedrock_service import invoke_vision
from app.services.gemini_service import invoke_vision

router = APIRouter(prefix="/ai/vision", tags=["vision"])


@router.post("", response_model=ChatResponse)
def analyze_image(req: VisionRequest):
    reply = invoke_vision(req.image_base64, req.media_type, req.question)
    return {"reply": reply}
