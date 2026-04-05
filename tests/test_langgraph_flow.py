from app.chatbot import ParkingChatbotService
from app.guardrails import Guardrails
from app.knowledge_base import InMemoryRetriever, KnowledgeBaseService
from app.langgraph_flow import ParkingFlow
from app.reservation import ReservationService


def build_flow():
    kb = KnowledgeBaseService(
        InMemoryRetriever(["Parking location is Central Avenue", "Working hours 06:00 to 23:00"]),
        Guardrails(),
    )
    return ParkingFlow(ParkingChatbotService(kb, ReservationService()))


def test_flow_routes_information_requests():
    flow = build_flow()
    state = flow.invoke("Where is the parking?")
    assert state.intent == "info"


def test_flow_routes_reservation_requests():
    flow = build_flow()
    state = flow.invoke("I need a reservation")
    assert state.intent == "reservation"
