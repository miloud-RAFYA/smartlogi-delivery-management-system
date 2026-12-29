
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.security import create_access_token
from app.modules.users.dependencies import (
    get_current_user,
    get_user_service,
    require_role,
)
from app.modules.users.model import User, UserRole
from app.modules.users.schema import (
    ClientRegistration,
    TokenResponse,
    UserCreate,
    UserResponse,
)
from app.modules.users.service import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    InvalidRoleLinkError,
    ProfileAlreadyLinkedError,
    UserRegistrationError,
    UserService,
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    user_data: ClientRegistration,
    service: UserService = Depends(get_user_service),  # noqa: B008
) -> UserResponse:
    try:
        user = service.register_client(
            email=user_data.email,
            password=user_data.password,
            last_name=user_data.last_name,
            first_name=user_data.first_name,
            phone=user_data.phone,
            address=user_data.address,
        )
        return UserResponse.model_validate(user)
    except EmailAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error
    except UserRegistrationError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The client account could not be created.",
        ) from error


@router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def create_user(
    user_data: UserCreate,
    service: UserService = Depends(get_user_service),  # noqa: B008
) -> UserResponse:
    try:
        user = service.create_user(
            email=user_data.email,
            password=user_data.password,
            role=user_data.role,
            client_id=user_data.client_id,
            delivery_id=user_data.delivery_id,
        )
        return UserResponse.model_validate(user)
    except EmailAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error
    except ProfileAlreadyLinkedError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error
    except InvalidRoleLinkError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),  # noqa: B008
    service: UserService = Depends(get_user_service),  # noqa: B008
) -> TokenResponse:

    try:
        user = service.authenticate(
            email=form_data.username,
            password=form_data.password,
        )

        access_token = create_access_token(
            user_id=user.id,
            role=user.role.value,
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
        )

    except InvalidCredentialsError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error


@router.get("/me", response_model=UserResponse)
def read_current_user(
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.get("/manager-only", response_model=UserResponse)
def manager_only(
    current_user: User = Depends(require_role(UserRole.MANAGER)),  # noqa: B008
) -> UserResponse:
    return UserResponse.model_validate(current_user)