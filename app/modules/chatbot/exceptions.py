from app.core.exceptions import ServiceIndisponibleException

class ChatbotIndisponible(ServiceIndisponibleException):
    def __init__(self):
        super().__init__("Le chatbot est momentanément indisponible")