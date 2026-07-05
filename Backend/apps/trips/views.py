from datetime import timedelta
import re

from rest_framework import generics, viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import Trip, ChatMessage
from .serializers import (
    RegisterSerializer, TripSerializer, TripCreateSerializer, ChatMessageSerializer,
    ChatRequestSerializer, VisionRequestSerializer,
)
from .services import ai_client


def _nights_from_duration(duration: str) -> int:
    match = re.search(r"\d+", duration or "")
    return int(match.group()) if match else 7


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class TripViewSet(viewsets.ModelViewSet):
    """
    /api/trips/                GET (list), POST (create)
    /api/trips/{id}/           GET, PATCH, DELETE
    /api/trips/{id}/generate_plan/   POST -> itinerary+hotels+food+tips
    /api/trips/{id}/chat/             POST -> {message} -> assistant reply
    /api/trips/{id}/chat_history/     GET
    /api/trips/vision_analyze/        POST -> {image_base64, question} (no trip needed)
    """
    permission_classes = [IsAuthenticated]
    serializer_class = TripSerializer

    def get_queryset(self):
        return Trip.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == "create":
            return TripCreateSerializer
        return TripSerializer

    def perform_create(self, serializer):
        checkin = serializer.validated_data.get("checkin")
        checkout = serializer.validated_data.get("checkout")
        if not checkout and checkin:
            nights = _nights_from_duration(serializer.validated_data.get("duration", ""))
            checkout = checkin + timedelta(days=nights)
        serializer.save(user=self.request.user, checkout=checkout)

    @action(detail=True, methods=["post"])
    def generate_plan(self, request, pk=None):
        trip = self.get_object()
        try:
            trip.itinerary_json = ai_client.generate_itinerary(trip)
            trip.hotels_json = ai_client.generate_hotels(trip)
            trip.food_json = ai_client.generate_food(trip)
            trip.tips_json = ai_client.generate_tips(trip)
            trip.save()
        except Exception as exc:
            return Response({"error": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        return Response(TripSerializer(trip).data)

    @action(detail=True, methods=["post"])
    def chat(self, request, pk=None):
        trip = self.get_object()
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = serializer.validated_data["message"]

        ChatMessage.objects.create(trip=trip, role="user", content=message)
        history = [
            {"role": m.role, "content": m.content}
            for m in trip.chat_messages.order_by("-created_at")[:10][::-1]
        ]
        try:
            reply = ai_client.chat(trip, history, message)
        except Exception as exc:
            return Response({"error": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

        ChatMessage.objects.create(trip=trip, role="assistant", content=reply)
        return Response({"reply": reply})

    @action(detail=True, methods=["get"])
    def chat_history(self, request, pk=None):
        trip = self.get_object()
        messages = trip.chat_messages.order_by("created_at")
        return Response(ChatMessageSerializer(messages, many=True).data)

    @action(detail=False, methods=["post"])
    def vision_analyze(self, request):
        serializer = VisionRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            reply = ai_client.analyze_image(data["image_base64"], data["media_type"], data["question"])
        except Exception as exc:
            return Response({"error": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        return Response({"reply": reply})
