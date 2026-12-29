
import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException, ServiceUnavailableException
from app.modules.chatbot.context import build_package_context
from app.modules.chatbot.interfaces import AIClient
from app.modules.chatbot.repositories.conversation_repository import (
    ConversationRepository,
)
from app.modules.chatbot.schema import ChatMessageRequest, ChatMessageResponse
from app.modules.packages.interfaces import PackageRepositoryInterface


PROMPT_PATH = Path(__file__).parent / "prompts" / "system_prompt.txt"


def load_system_prompt() -> str:
    try:
        return PROMPT_PATH.read_text(encoding="utf-8")
    except OSError as exc:
        raise ServiceUnavailableException(
            "The chatbot instructions could not be loaded."
        ) from exc


async def process_chat_message(
    db: Session,
    request: ChatMessageRequest,
    package_repository: PackageRepositoryInterface,
    ai_client: AIClient,
) -> ChatMessageResponse:
    package_context = None

    if request.tracking_number is not None:
        package = package_repository.get_by_tracking_number(
            db, request.tracking_number
        )

        if package is None:
            raise NotFoundException(
                "Package tracking number", request.tracking_number
            )

        package_context = build_package_context(package)

    system_prompt = load_system_prompt()

    user_message = {
        "question": request.question,
        "tracking_context": package_context,
    }

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": json.dumps(user_message, ensure_ascii=False),
        },
    ]

    repository = ConversationRepository()

    try:
        conversation = repository.create_conversation(
            db=db,
            title=request.question[:255],
        )

        repository.add_message(
            db=db,
            conversation_id=conversation.id,
            role="user",
            content=request.question,
        )

        answer = await ai_client.send_message(messages)

        repository.add_message(
            db=db,
            conversation_id=conversation.id,
            role="assistant",
            content=answer,
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    return ChatMessageResponse(answer=answer)
