from pathlib import Path

from app.modules.colis.schemas import SuiviRead

from app.modules.chatbot.client_ia import ClientIA
from app.modules.chatbot.schemas import QuestionChatbot, ReponseChatbot
from app.modules.colis.service import ColisService

def lire_prompt_systeme() -> str:
    return (Path(__file__).parent / "prompt_systeme.txt").read_text(encoding="utf-8")


def construire_contexte(suivi: SuiviRead) -> str:
    """Transforme le suivi public en petit texte pour le modèle.
    Aucune donnée personnelle : seulement le numéro, le statut, la priorité, la ville et les dates."""
    lignes = [
        "Informations du colis :",
        f"- Numéro de suivi : {suivi.numero_suivi}",
        f"- Statut actuel : {suivi.statut.value}",
        f"- Priorité : {suivi.priorite.value}",
        f"- Ville de destination : {suivi.ville_destination}",
        f"- Date de création : {suivi.date_creation:%Y-%m-%d}",
        "Étapes :",
    ]
    for etape in suivi.etapes:
        lignes.append(f"- {etape.statut.value} le {etape.date_changement:%Y-%m-%d %H:%M}")
    return "\n".join(lignes)

class ChatbotService:
    def __init__(self, client_ia: ClientIA, colis_service: ColisService):
        self.client_ia = client_ia
        self.colis_service = colis_service

    def poser(self, question: QuestionChatbot) -> ReponseChatbot:
        messages = [{"role": "system", "content": lire_prompt_systeme()}]

        if question.numero_suivi:
            suivi = self.colis_service.suivre(question.numero_suivi)
            messages.append({"role": "system", "content": construire_contexte(suivi)})

        messages.append({"role": "user", "content": question.question})
        texte = self.client_ia.envoyer(messages)
        return ReponseChatbot(reponse=texte)