from fastapi import APIRouter, Depends, HTTPException, status

from app.modules.deliveries import service
from app.modules.deliveries.dependencies import (
    DatabaseSession,
    DeliveryRepository,
)
from app.modules.deliveries.schema import (
    DeliveryCreate,
    DeliveryResponse,
    DeliveryUpdate,
)
from app.modules.users.dependencies import get_current_user, require_role
from app.modules.users.model import User, UserRole
from app.modules.zones.dependencies import ZoneRepository

router = APIRouter(prefix="/deliveries", tags=["Deliveries"])


@router.post(
    "/",
    response_model=DeliveryResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def create_delivery(
    data: DeliveryCreate,
    db: DatabaseSession,
    delivery_repository: DeliveryRepository,
    zone_repository: ZoneRepository,
) -> DeliveryResponse:
    return service.create_delivery(db, data, delivery_repository, zone_repository)


@router.get("/", response_model=list[DeliveryResponse])
def get_deliveries(
    db: DatabaseSession,
    delivery_repository: DeliveryRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> list[DeliveryResponse]:
    if current_user.role == UserRole.MANAGER:
        return service.get_deliveries(db, delivery_repository)
    if current_user.role == UserRole.CLIENT and current_user.client_id is not None:
        return service.get_deliveries_by_client(
            db,
            current_user.client_id,
            delivery_repository,
        )
    if current_user.role == UserRole.DELIVERY and current_user.delivery_id is not None:
        return [
            service.get_delivery_by_id(
                db,
                current_user.delivery_id,
                delivery_repository,
            )
        ]

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access these deliveries.",
    )


@router.get("/{delivery_id}", response_model=DeliveryResponse)
def get_delivery(
    delivery_id: int,
    db: DatabaseSession,
    delivery_repository: DeliveryRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> DeliveryResponse:
    delivery = service.get_delivery_by_id(db, delivery_id, delivery_repository)

    if current_user.role == UserRole.MANAGER:
        return delivery
    if (
        current_user.role == UserRole.DELIVERY
        and current_user.delivery_id == delivery_id
    ):
        return delivery
    if (
        current_user.role == UserRole.CLIENT
        and current_user.client_id is not None
        and service.delivery_is_assigned_to_client(
            db,
            delivery_id,
            current_user.client_id,
            delivery_repository,
        )
    ):
        return delivery

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this delivery.",
    )


@router.put(
    "/{delivery_id}",
    response_model=DeliveryResponse,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def update_delivery(
    delivery_id: int,
    data: DeliveryUpdate,
    db: DatabaseSession,
    delivery_repository: DeliveryRepository,
    zone_repository: ZoneRepository,
) -> DeliveryResponse:
    return service.update_delivery(
        db,
        delivery_id,
        data,
        delivery_repository,
        zone_repository,
    )


@router.delete(
    "/{delivery_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def delete_delivery(
    delivery_id: int,
    db: DatabaseSession,
    delivery_repository: DeliveryRepository,
) -> None:
    service.delete_delivery(db, delivery_id, delivery_repository)
