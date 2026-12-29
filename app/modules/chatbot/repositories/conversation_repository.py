
from sqlalchemy.orm import Session

from app.modules.chatbot.models import (
    ChatbotConversation,
    ChatbotMessage,
)


class ConversationRepository:
    """Handle chatbot conversation persistence."""

    def create_conversation(
        self,
        db: Session,
        title: str | None = None,
        user_id: int | None = None,
    ) -> ChatbotConversation:
        conversation = ChatbotConversation(
            title=title,
            user_id=user_id,
        )

        db.add(conversation)
        db.flush()

        return conversation

    def add_message(
        self,
        db: Session,
        conversation_id: int,
        role: str,
        content: str,
    ) -> ChatbotMessage:
        message = ChatbotMessage(
            conversation_id=conversation_id,
            role=role,
            content=content,
        )

        db.add(message)
        db.flush()

        return message

    def get_conversation(
        self,
        db: Session,
        conversation_id: int,
    ) -> ChatbotConversation | None:
        return (
            db.query(ChatbotConversation)
            .filter(ChatbotConversation.id == conversation_id)
            .first()
        )

    def get_all_conversations(
        self,
        db: Session,
    ) -> list[ChatbotConversation]:
        return (
            db.query(ChatbotConversation)
            .order_by(ChatbotConversation.created_at.desc())
            .all()
        )
