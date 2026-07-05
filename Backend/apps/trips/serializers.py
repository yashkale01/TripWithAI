from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import Trip, ChatMessage


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "password_confirm"]

    def validate(self, data):
        if data["password"] != data["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        if User.objects.filter(username=data["username"]).exists():
            raise serializers.ValidationError({"username": "Username already taken."})
        if data.get("email") and User.objects.filter(email=data["email"]).exists():
            raise serializers.ValidationError({"email": "Email already registered."})
        return data

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class TripSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trip
        fields = [
            "id", "destination", "checkin", "checkout", "duration", "trip_type",
            "budget", "travelers", "interests",
            "itinerary_json", "hotels_json", "food_json", "tips_json",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ["id", "role", "content", "created_at"]


class TripCreateSerializer(serializers.ModelSerializer):
    checkout = serializers.DateField(required=False)

    class Meta:
        model = Trip
        fields = ["id","destination", "checkin", "checkout", "duration", "trip_type", "budget", "travelers", "interests"]


class ChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField()


class VisionRequestSerializer(serializers.Serializer):
    image_base64 = serializers.CharField()
    media_type = serializers.CharField(default="image/jpeg")
    question = serializers.CharField()
