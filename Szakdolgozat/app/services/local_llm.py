
from app.services.model_loader import generate_reply


def call_local_llm(message: str) -> str:
    return generate_reply(message)
