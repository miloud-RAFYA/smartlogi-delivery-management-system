from fastapi import APIRouter, Depends, HTTPException, status

from app.modules.delivery_history import service
from app.modules.delivery_history.dependencies import (
    DatabaseSession,
    DeliveryHistoryRepository,
)
from app.modules.delivery_history.schema import (
    DeliveryHistoryCreate,
    DeliveryHistoryResponse,
    DeliveryHistoryUpdate,
)
from app.modules.packages import service as package_service
from app.modules.packages.dependencies import PackageRepository
from app.modules.users.dependencies import get_current_user, require_role
from app.modules.users.model import User, UserRole

router = APIRouter(prefix="/delivery-history", tags=["Delivery History"])


@router.post(
    "/",
    response_model=DeliveryHistoryResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def create_delivery_history(
    data: DeliveryHistoryCreate,
    db: DatabaseSession,
    delivery_history_repository: DeliveryHistoryRepository,
    package_repository: PackageRepository,
) -> DeliveryHistoryResponse:
    return service.create_delivery_history(
        db,
        data,
        delivery_history_repository,
        package_repository,
    )


@router.get("/", response_model=list[DeliveryHistoryResponse])
def get_delivery_history_records(
    db: DatabaseSession,
    delivery_history_repository: DeliveryHistoryRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> list[DeliveryHistoryResponse]:
    if current_user.role == UserRole.MANAGER:
        return service.get_delivery_history(db, delivery_history_repository)
    if current_user.role == UserRole.CLIENT and current_user.client_id is not None:
        return service.get_delivery_history_by_client(
            db,
            current_user.client_id,
            delivery_history_repository,
        )
    if current_user.role == UserRole.DELIVERY and current_user.delivery_id is not None:
        return service.get_delivery_history_by_delivery(
            db,
            current_user.delivery_id,
            delivery_history_repository,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access delivery history.",
    )


@router.get("/packages/{package_id}", response_model=list[DeliveryHistoryResponse])
def get_delivery_history_by_package(
    package_id: int,
    db: DatabaseSession,
    delivery_history_repository: DeliveryHistoryRepository,
    package_repository: PackageRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> list[DeliveryHistoryResponse]:
    package = package_service.get_package_by_id(db, package_id, package_repository)
    _authorize_package_history(current_user, package.client_id, package.delivery_id)

    return service.get_delivery_history_by_package(
        db,
        package_id,
        delivery_history_repository,
        package_repository,
    )


@router.get("/{delivery_history_id}", response_model=DeliveryHistoryResponse)
def get_delivery_history_by_id(
    delivery_history_id: int,
    db: DatabaseSession,
    delivery_history_repository: DeliveryHistoryRepository,
    package_repository: PackageRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> DeliveryHistoryResponse:
    history = service.get_delivery_history_by_id(
        db,
        delivery_history_id,
        delivery_history_repository,
    )
    package = package_service.get_package_by_id(
        db,
        history.package_id,
        package_repository,
    )
    _authorize_package_history(current_user, package.client_id, package.delivery_id)

    return history


@router.put(
    "/{delivery_history_id}",
    response_model=DeliveryHistoryResponse,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def update_delivery_history(
    delivery_history_id: int,
    data: DeliveryHistoryUpdate,
    db: DatabaseSession,
    delivery_history_repository: DeliveryHistoryRepository,
    package_repository: PackageRepository,
) -> DeliveryHistoryResponse:
    return service.update_delivery_history(
        db,
        delivery_history_id,
        data,
        delivery_history_repository,
        package_repository,
    )


@router.delete(
    "/{delivery_history_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def delete_delivery_history(
    delivery_history_id: int,
    db: DatabaseSession,
    delivery_history_repository: DeliveryHistoryRepository,
) -> None:
    service.delete_delivery_history(
        db, delivery_history_id, delivery_history_repository
    )


def _authorize_package_history(
    current_user: User,
    client_id: int,
    delivery_id: int | None,
) -> None:
    if current_user.role == UserRole.MANAGER:
        return
    if current_user.role == UserRole.CLIENT and current_user.client_id == client_id:
        return
    if (
        current_user.role == UserRole.DELIVERY
        and current_user.delivery_id is not None
        and current_user.delivery_id == delivery_id
    ):
        return

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this delivery history.",
    )
