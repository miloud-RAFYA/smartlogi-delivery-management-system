from fastapi import APIRouter, Depends, Request

from app.modules.chatbot.repositories.conversation_repository import (
    ConversationRepository,
)
from app.modules.chatbot.schema import (
    ChatbotConversationHistoryResponse,
)
from app.modules.users.dependencies import require_role
from app.modules.users.model import UserRole
from app.core.rate_limiter import limiter
from app.modules.chatbot.dependencies import ChatbotAIClient
from app.modules.chatbot.schema import (
    ChatMessageRequest,
    ChatMessageResponse,
)
from app.modules.chatbot.service import process_chat_message
from app.modules.packages.dependencies import (
    DatabaseSession,
    PackageRepository,
)

router = APIRouter(
    prefix="/chatbot",
    tags=["Chatbot"],
)


@router.post(
    "/messages",
    response_model=ChatMessageResponse,
)
@limiter.limit("10/minute")
async def send_chat_message(
    request: Request,
    message: ChatMessageRequest,
    db: DatabaseSession,
    package_repository: PackageRepository,
    ai_client: ChatbotAIClient,
) -> ChatMessageResponse:

    return await process_chat_message(
        db=db,
        request=message,
        package_repository=package_repository,
        ai_client=ai_client,
    )
@router.get(
    "/conversations",
    response_model=list[ChatbotConversationHistoryResponse],
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def get_chatbot_conversations(
    db: DatabaseSession,
) -> list[ChatbotConversationHistoryResponse]:
    repository = ConversationRepository()

    conversations = repository.get_all_conversations(db)

    return [
        ChatbotConversationHistoryResponse.model_validate(conversation)
        for conversation in conversations
    ]