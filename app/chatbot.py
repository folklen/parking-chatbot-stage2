from __future__ import annotations

from typing import TypedDict

from app.knowledge_base import KnowledgeBaseService
from app.models import ChatState, ReservationData
from app.reservation import ReservationService
from app.sqlite_store import ParkingSQLiteStore


class GraphState(TypedDict):
    user_message: str
    intent: str
    retrieved_context: list[str]
    answer: str
    safety_blocked: bool
    missing_fields: list[str]
    requires_human_confirmation: bool


class ParkingChatbotService:
    def __init__(
        self,
        knowledge_base: KnowledgeBaseService,
        reservation_service: ReservationService,
        sqlite_store: ParkingSQLiteStore | None = None,
    ):
        self.knowledge_base = knowledge_base
        self.reservation_service = reservation_service
        self.sqlite_store = sqlite_store

    def detect_intent(self, message: str) -> str:
        lowered = message.lower()
        if any(word in lowered for word in ["book", "reserve", "reservation"]):
            return "reservation"
        if any(word in lowered for word in ["available", "availability", "hours", "price", "location"]):
            return "info"
        return "info"

    def _dynamic_context(self, message: str) -> list[str]:
        if not self.sqlite_store:
            return []
        lowered = message.lower()
        context: list[str] = []
        if "hour" in lowered or "open" in lowered or "working" in lowered:
            value = self.sqlite_store.get_setting("working_hours")
            if value:
                context.append(f"Working hours: {value}")
        if "price" in lowered or "cost" in lowered:
            hourly = self.sqlite_store.get_setting("hourly_price")
            daily = self.sqlite_store.get_setting("daily_price")
            if hourly:
                context.append(f"Hourly price: {hourly}")
            if daily:
                context.append(f"Daily price: {daily}")
        if "where" in lowered or "location" in lowered or "address" in lowered:
            location = self.sqlite_store.get_setting("location")
            if location:
                context.append(f"Location: {location}")
        if "available" in lowered or "availability" in lowered or "space" in lowered:
            context.append(
                f"Currently available parking spaces: {self.sqlite_store.get_available_space_count()}"
            )
        return context

    def answer_information_request(self, message: str) -> ChatState:
        static_context = self.knowledge_base.retrieve_safe_context(message)
        dynamic_context = self._dynamic_context(message)
        context = dynamic_context + [item for item in static_context if item not in dynamic_context]
        answer = "\n".join(f"- {item}" for item in context)
        return ChatState(user_message=message, intent="info", retrieved_context=context, answer=answer)

    def answer_reservation_request(self, message: str, reservation: ReservationData) -> ChatState:
        missing = self.reservation_service.missing_fields(reservation)
        if missing:
            return ChatState(
                user_message=message,
                intent="reservation",
                missing_fields=missing,
                answer=self.reservation_service.next_question(reservation),
                reservation=reservation,
            )

        reservation_id = self.sqlite_store.save_reservation(reservation) if self.sqlite_store else None
        reservation_note = f" Reservation ID: {reservation_id}." if reservation_id else ""
        return ChatState(
            user_message=message,
            intent="reservation",
            reservation=reservation,
            requires_human_confirmation=True,
            answer=(
                "Your reservation request has been collected and sent to the human administrator "
                f"for confirmation.{reservation_note}"
            ),
        )
