from pydantic import BaseModel, ConfigDict, Field


class QuestionChatbot(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(..., min_length=2, max_length=500)
    numero_suivi: str | None = None


class ReponseChatbot(BaseModel):
    reponse: str
