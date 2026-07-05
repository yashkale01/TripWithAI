from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import logging

from app.config import settings
from app.routers import itinerary, hotels, food, tips, chat, vision

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="Travel AI Gateway", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://localhost:5173"],  # Django + Vite dev
    allow_methods=["*"],
    allow_headers=["*"],
)


def verify_internal_key(
    x_internal_key: Optional[str] = Header(default=None, alias="X-Internal-Key"),
    x_internal_key_alt: Optional[str] = Header(default=None, alias="x_internal_key"),
):
    expected_key = getattr(settings, "INTERNAL_API_KEY", None)
    provided_key = x_internal_key or x_internal_key_alt

    logger.error(f"DEBUG - Gateway sent: '{provided_key}' | App expects: '{expected_key}'")
    
    if expected_key and not provided_key:
        raise HTTPException(status_code=401, detail="Missing internal API key")

    if expected_key and provided_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid internal API key")


app.include_router(itinerary.router, dependencies=[Depends(verify_internal_key)])
app.include_router(hotels.router, dependencies=[Depends(verify_internal_key)])
app.include_router(food.router, dependencies=[Depends(verify_internal_key)])
app.include_router(tips.router, dependencies=[Depends(verify_internal_key)])
app.include_router(chat.router, dependencies=[Depends(verify_internal_key)])
app.include_router(vision.router, dependencies=[Depends(verify_internal_key)])


@app.get("/health")
def health():
    return {"status": "ok"}
