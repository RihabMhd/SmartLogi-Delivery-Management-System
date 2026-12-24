from fastapi import Depends

from app.modules.chatbot.client_ia import ClientIA, GroqClientIA
from app.modules.chatbot.service import ChatbotService
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.service import ColisService


def get_client_ia() -> ClientIA:
    return GroqClientIA()


def get_chatbot_service(
    client_ia: ClientIA = Depends(get_client_ia),
    colis_service: ColisService = Depends(get_colis_service),
) -> ChatbotService:
    return ChatbotService(client_ia, colis_service)