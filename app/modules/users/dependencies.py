import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from collections.abc import Callable
from app.modules.users.model import UserRole

from app.core.database import get_db
from app.core.security import decode_access_token
from app.modules.users.model import User
from app.modules.users.service import UserService


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login",
)


def get_user_service(
    session: Session = Depends(get_db),  # noqa: B008
) -> UserService:
    return UserService(session)


def get_current_user(
    token: str = Depends(oauth2_scheme),  # noqa: B008
    service: UserService = Depends(get_user_service),  # noqa: B008
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise credentials_exception from None

    user = service.get_user_by_id(user_id)

    if user is None:
        raise credentials_exception

    return user

def require_role(*allowed_roles: UserRole) -> Callable:
    def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource.",
            )

        return current_user

    return role_checker