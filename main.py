from pathlib import Path

from app.chatbot import ParkingChatbotService
from app.config import Settings
from app.guardrails import Guardrails
from app.knowledge_base import FAISSRetriever, InMemoryRetriever, KnowledgeBaseService, chunk_markdown_file
from app.langgraph_flow import ParkingFlow
from app.reservation import ReservationService
from app.sqlite_store import ParkingSQLiteStore


def build_demo_flow() -> ParkingFlow:
    settings = Settings()
    store = ParkingSQLiteStore(settings.sqlite_path)
    documents = chunk_markdown_file(settings.static_data_path)

    try:
        retriever = FAISSRetriever(documents, index_path=settings.static_index_path)
    except Exception:
        retriever = InMemoryRetriever(documents)

    kb = KnowledgeBaseService(retriever, Guardrails())
    chatbot = ParkingChatbotService(kb, ReservationService(), sqlite_store=store)
    return ParkingFlow(chatbot)


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    flow = build_demo_flow()
    result = flow.invoke("What are your working hours and current availability?")
    print(result.answer)
