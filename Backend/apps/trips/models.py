from django.conf import settings
from django.db import models


class Trip(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="trips")
    destination = models.CharField(max_length=255)
    checkin = models.DateField()
    checkout = models.DateField()
    duration = models.CharField(max_length=50)
    trip_type = models.CharField(max_length=100)
    budget = models.CharField(max_length=100)
    travelers = models.CharField(max_length=100)
    interests = models.CharField(max_length=255, blank=True, default="")

    itinerary_json = models.JSONField(null=True, blank=True)
    hotels_json = models.JSONField(null=True, blank=True)
    food_json = models.JSONField(null=True, blank=True)
    tips_json = models.JSONField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.destination} ({self.checkin} - {self.checkout})"


class ChatMessage(models.Model):
    ROLE_CHOICES = (("user", "user"), ("assistant", "assistant"))

    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="chat_messages")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
