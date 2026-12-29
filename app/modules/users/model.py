from datetime import UTC, datetime
from enum import Enum

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class UserRole(str, Enum):
    MANAGER = "MANAGER"
    DELIVERY = "DELIVERY"
    CLIENT = "CLIENT"


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            """
            (
                role = 'MANAGER'
                AND client_id IS NULL
                AND delivery_id IS NULL
            )
            OR
            (
                role = 'CLIENT'
                AND client_id IS NOT NULL
                AND delivery_id IS NULL
            )
            OR
            (
                role = 'DELIVERY'
                AND delivery_id IS NOT NULL
                AND client_id IS NULL
            )
            """,
            name="ck_user_role_link",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    role: Mapped[UserRole] = mapped_column(
        SQLAlchemyEnum(
            UserRole,
            name="user_role",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    client_id: Mapped[int | None] = mapped_column(
        ForeignKey("clients.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )

    delivery_id: Mapped[int | None] = mapped_column(
        ForeignKey("deliveries.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )
