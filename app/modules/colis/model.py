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
    from app.modules.destinataires.model import Destinataire
    from app.modules.historique.model import Historique
    from app.modules.livreurs.model import Livreur
    from app.modules.zones.model import Zone


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    numero: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    statut: Mapped[str] = mapped_column(
        String(30),
        default="en_attente",
        server_default="en_attente",
        nullable=False,
    )
    priorite: Mapped[str] = mapped_column(
        String(20),
        default="normale",
        server_default="normale",
        nullable=False,
    )
    ville_destination: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    preuve_livraison: Mapped[str | None] = mapped_column(Text, nullable=True)
    client_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("clients.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    destinataire_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("destinataires.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    zone_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("zones.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    livreur_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("livreurs.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )

    client: Mapped["Client"] = relationship(
        "Client",
        back_populates="colis",
    )
    destinataire: Mapped["Destinataire"] = relationship(
        "Destinataire",
        back_populates="colis",
    )
    zone: Mapped["Zone"] = relationship(
        "Zone",
        back_populates="colis",
    )
    livreur: Mapped["Livreur | None"] = relationship(
        "Livreur",
        back_populates="colis",
    )
    historiques: Mapped[list["Historique"]] = relationship(
        "Historique",
        back_populates="colis",
    )
