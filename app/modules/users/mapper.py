from app.modules.users.model import User
from app.modules.users.schema import UserResponse


def to_user_response(user: User) -> UserResponse:
    return UserResponse.model_validate(user)
