import logging
import httpx
from abc import ABC, abstractmethod

from app.core.config import settings
from app.modules.chatbot.exceptions import ChatbotIndisponible

logger = logging.getLogger(__name__)
URL_GROQ = "https://api.groq.com/openai/v1/chat/completions"

class ClientIA(ABC):
    @abstractmethod
    def envoyer(self, messages: list[dict]) -> str: ...

class GroqClientIA(ClientIA):

    def envoyer(self, messages: list[dict]) -> str:
        if not settings.GROQ_API_KEY:
            logger.error("Chatbot : clé Groq absente")
            raise ChatbotIndisponible()
        try:
            reponse = httpx.post(
                URL_GROQ,
                headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
                json={"model": settings.GROQ_MODEL, "messages": messages},
                timeout=settings.GROQ_TIMEOUT_SECONDS,
            )
            reponse.raise_for_status()
            texte = reponse.json()["choices"][0]["message"]["content"]
        except httpx.TimeoutException:
            logger.error("Chatbot : délai Groq dépassé")
            raise ChatbotIndisponible()
        except httpx.HTTPStatusError as e:
            logger.error("Chatbot : Groq a répondu %s", e.response.status_code)
            raise ChatbotIndisponible()
        except httpx.HTTPError:
            logger.error("Chatbot : Groq injoignable")
            raise ChatbotIndisponible()
        except (KeyError, IndexError, TypeError, ValueError):
            logger.error("Chatbot : réponse Groq inattendue")
            raise ChatbotIndisponible()
        if not texte or not texte.strip():
            logger.error("Chatbot : réponse Groq vide")
            raise ChatbotIndisponible()
        return texte
        
