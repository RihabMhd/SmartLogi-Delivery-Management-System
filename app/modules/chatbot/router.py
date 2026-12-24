from fastapi import APIRouter, Depends

from app.modules.chatbot.dependencies import get_chatbot_service
from app.modules.chatbot.schemas import QuestionChatbot, ReponseChatbot
from app.modules.chatbot.service import ChatbotService


router = APIRouter(prefix="/chatbot", tags=["Chatbot"])

@router.post("/messages", response_model=ReponseChatbot)
def poser_question(
    question: QuestionChatbot,
    service: ChatbotService = Depends(get_chatbot_service),
):
    return service.poser(question)