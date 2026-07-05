from pydantic import BaseModel
from typing import Optional, List


class TripPrefs(BaseModel):
    destination: str
    checkin: str
    checkout: str
    duration: str
    trip_type: str
    budget: str
    travelers: str
    interests: str = ""


class ItineraryRequest(BaseModel):
    prefs: TripPrefs


class HotelsRequest(BaseModel):
    prefs: TripPrefs


class FoodRequest(BaseModel):
    prefs: TripPrefs


class TipsRequest(BaseModel):
    prefs: TripPrefs


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    prefs: TripPrefs
    history: List[ChatMessage] = []
    message: str


class ChatResponse(BaseModel):
    reply: str


class VisionRequest(BaseModel):
    image_base64: str
    media_type: str = "image/jpeg"
    question: str


class GenericJSONResponse(BaseModel):
    data: dict
