from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ChatMessageRequest(BaseModel):
    question: str = Field(min_length=2, max_length=500)
    tracking_number: str | None = Field(
        default=None,
        max_length=50,
    )

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("The question cannot be empty.")
        return value

    @field_validator("tracking_number")
    @classmethod
    def validate_tracking_number(
        cls,
        value: str | None,
    ) -> str | None:
        if value is not None and not value.strip():
            return None
        return value


class ChatMessageResponse(BaseModel):
    answer: str
class ChatbotMessageHistoryResponse(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatbotConversationHistoryResponse(BaseModel):
    id: int
    user_id: int | None
    title: str | None
    created_at: datetime
    messages: list[ChatbotMessageHistoryResponse]

    model_config = ConfigDict(from_attributes=True)