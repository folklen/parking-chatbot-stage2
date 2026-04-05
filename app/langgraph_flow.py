"""Minimal LangGraph-style workflow wiring for Stage 1.

This module is intentionally lightweight so it can be unit-tested without external APIs.
Replace the simple workflow with actual LangGraph StateGraph nodes in runtime code.
"""

from app.chatbot import ParkingChatbotService
from app.models import ReservationData


class ParkingFlow:
    def __init__(self, chatbot_service: ParkingChatbotService):
        self.chatbot_service = chatbot_service

    def invoke(self, message: str, reservation: ReservationData | None = None):
        intent = self.chatbot_service.detect_intent(message)
        if intent == "reservation":
            return self.chatbot_service.answer_reservation_request(message, reservation or ReservationData())
        return self.chatbot_service.answer_information_request(message)
