from fastapi import APIRouter, Depends, HTTPException, status

from app.modules.clients.dependencies import ClientRepository
from app.modules.deliveries.dependencies import DeliveryRepository
from app.modules.packages import service
from app.modules.packages.dependencies import DatabaseSession, PackageRepository
from app.modules.packages.schema import PackageCreate, PackageResponse, PackageUpdate
from app.modules.recipients import service as recipient_service
from app.modules.recipients.dependencies import RecipientRepository
from app.modules.users.dependencies import get_current_user, require_role
from app.modules.users.model import User, UserRole
from app.modules.zones.dependencies import ZoneRepository

router = APIRouter(prefix="/packages", tags=["Packages"])


@router.post(
    "/",
    response_model=PackageResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_package(
    data: PackageCreate,
    db: DatabaseSession,
    package_repository: PackageRepository,
    client_repository: ClientRepository,
    recipient_repository: RecipientRepository,
    zone_repository: ZoneRepository,
    delivery_repository: DeliveryRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> PackageResponse:
    if current_user.role == UserRole.CLIENT:
        if current_user.client_id is None or data.client_id != current_user.client_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot create a package for another client.",
            )
        if data.delivery_id is not None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Clients cannot assign deliveries.",
            )
        if data.status != "pending" or data.delivery_proof is not None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Clients cannot set package status or delivery proof.",
            )
        recipient = recipient_service.get_recipient_by_id(
            db,
            data.recipient_id,
            recipient_repository,
        )
        if recipient is not None and recipient.client_id != current_user.client_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot use another client's recipient.",
            )
    elif current_user.role != UserRole.MANAGER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to create packages.",
        )

    return service.create_package(
        db,
        data,
        package_repository,
        client_repository,
        recipient_repository,
        zone_repository,
        delivery_repository,
    )


@router.get("/", response_model=list[PackageResponse])
def get_packages(
    db: DatabaseSession,
    package_repository: PackageRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> list[PackageResponse]:
    if current_user.role == UserRole.MANAGER:
        return service.get_packages(db, package_repository)
    if current_user.role == UserRole.CLIENT and current_user.client_id is not None:
        return service.get_packages_by_client(
            db,
            current_user.client_id,
            package_repository,
        )
    if current_user.role == UserRole.DELIVERY and current_user.delivery_id is not None:
        return service.get_packages_by_delivery(
            db,
            current_user.delivery_id,
            package_repository,
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access these packages.",
    )


@router.get("/{package_id}", response_model=PackageResponse)
def get_package_by_id(
    package_id: int,
    db: DatabaseSession,
    package_repository: PackageRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> PackageResponse:
    package = service.get_package_by_id(db, package_id, package_repository)

    if current_user.role == UserRole.MANAGER:
        return package
    if (
        current_user.role == UserRole.CLIENT
        and current_user.client_id == package.client_id
    ):
        return package
    if (
        current_user.role == UserRole.DELIVERY
        and current_user.delivery_id == package.delivery_id
    ):
        return package

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this package.",
    )


@router.put("/{package_id}", response_model=PackageResponse)
def update_package(
    package_id: int,
    data: PackageUpdate,
    db: DatabaseSession,
    package_repository: PackageRepository,
    client_repository: ClientRepository,
    recipient_repository: RecipientRepository,
    zone_repository: ZoneRepository,
    delivery_repository: DeliveryRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> PackageResponse:
    package = service.get_package_by_id(db, package_id, package_repository)

    if current_user.role == UserRole.CLIENT:
        if current_user.client_id != package.client_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot modify another client's package.",
            )
        forbidden_fields = {
            "delivery_id",
            "status",
            "delivery_proof",
        }
        if forbidden_fields.intersection(data.model_fields_set):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Clients cannot assign deliveries or change package status or proof.",
            )
        if (
            "client_id" in data.model_fields_set
            and data.client_id != current_user.client_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot transfer a package to another client.",
            )
        if "recipient_id" in data.model_fields_set and data.recipient_id is not None:
            recipient = recipient_service.get_recipient_by_id(
                db,
                data.recipient_id,
                recipient_repository,
            )
            if recipient is not None and recipient.client_id != current_user.client_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You cannot assign another client's recipient.",
                )
    elif current_user.role != UserRole.MANAGER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify packages.",
        )

    return service.update_package(
        db,
        package_id,
        data,
        package_repository,
        client_repository,
        recipient_repository,
        zone_repository,
        delivery_repository,
    )


@router.delete(
    "/{package_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def delete_package(
    package_id: int,
    db: DatabaseSession,
    package_repository: PackageRepository,
) -> None:
    service.delete_package(db, package_id, package_repository)
