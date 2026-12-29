from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.clients.model import Client
    from app.modules.deliveries.model import Delivery
    from app.modules.delivery_history.model import DeliveryHistory
    from app.modules.recipients.model import Recipient
    from app.modules.zones.model import Zone


class Package(Base):
    __tablename__ = "packages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    tracking_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    weight: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(
        String(30),
        default="pending",
        server_default="pending",
        nullable=False,
    )
    priority: Mapped[str] = mapped_column(
        String(20),
        default="normal",
        server_default="normal",
        nullable=False,
    )
    destination_city: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    delivery_proof: Mapped[str | None] = mapped_column(Text, nullable=True)
    client_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("clients.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    recipient_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("recipients.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    zone_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("zones.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    delivery_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("deliveries.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )

    client: Mapped["Client"] = relationship(
        "Client",
        back_populates="packages",
    )
    recipient: Mapped["Recipient"] = relationship(
        "Recipient",
        back_populates="packages",
    )
    zone: Mapped["Zone"] = relationship(
        "Zone",
        back_populates="packages",
    )
    delivery: Mapped["Delivery | None"] = relationship(
        "Delivery",
        back_populates="packages",
    )
    delivery_history: Mapped[list["DeliveryHistory"]] = relationship(
        "DeliveryHistory",
        back_populates="package",
    )
