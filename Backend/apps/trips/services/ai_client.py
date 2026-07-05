"""
apps/trips/services/ai_client.py
Thin HTTP client Django uses to call the FastAPI AI gateway.
Keeps all Bedrock/LLM concerns out of Django entirely.
"""
import requests
from django.conf import settings


class AIGatewayUnavailable(RuntimeError):
    pass


def _headers():
    return {"X-Internal-Key": settings.AI_GATEWAY_INTERNAL_KEY, "Content-Type": "application/json"}


def _prefs_payload(trip):
    return {
        "destination": trip.destination,
        "checkin": str(trip.checkin),
        "checkout": str(trip.checkout),
        "duration": trip.duration,
        "trip_type": trip.trip_type,
        "budget": trip.budget,
        "travelers": trip.travelers,
        "interests": trip.interests,
    }


def _post(path, payload, timeout=60):
    url = f"{settings.AI_GATEWAY_URL}{path}"
    try:
        resp = requests.post(url, json=payload, headers=_headers(), timeout=timeout)
        print("AI Client POST request to:", resp)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError as exc:
        raise AIGatewayUnavailable(
            f"AI gateway is not running at {settings.AI_GATEWAY_URL}. "
            "Start it with: cd FastAPI; .\\venv\\Scripts\\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 9001"
        ) from exc
    except requests.exceptions.Timeout as exc:
        raise AIGatewayUnavailable(
            f"AI gateway timed out while calling {url}. Check the FastAPI service logs."
        ) from exc
    except requests.exceptions.HTTPError as exc:
        detail = resp.text[:500] if "resp" in locals() else str(exc)
        raise AIGatewayUnavailable(
            f"AI gateway returned HTTP {getattr(resp, 'status_code', 'unknown')} for {path}: {detail}"
        ) from exc


def generate_itinerary(trip):
    return _post("/ai/itinerary", {"prefs": _prefs_payload(trip)})["data"]


def generate_hotels(trip):
    return _post("/ai/hotels", {"prefs": _prefs_payload(trip)})["data"]


def generate_food(trip):
    return _post("/ai/food", {"prefs": _prefs_payload(trip)})["data"]


def generate_tips(trip):
    return _post("/ai/tips", {"prefs": _prefs_payload(trip)})["data"]


def chat(trip, history, message):
    payload = {"prefs": _prefs_payload(trip), "history": history, "message": message}
    return _post("/ai/chat", payload)["reply"]


def analyze_image(image_base64, media_type, question):
    payload = {"image_base64": image_base64, "media_type": media_type, "question": question}
    return _post("/ai/vision", payload, timeout=90)["reply"]
