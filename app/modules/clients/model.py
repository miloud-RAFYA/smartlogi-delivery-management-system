from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String , Integer, DateTime,Text , func
from sqlalchemy.orm import Mapped , mapped_column, relationship
from app.core.database import Base 

if TYPE_CHECKING:
    from app.modules.colis.model import Colis
    from app.modules.destinataires.model import Destinataire


class Client(Base):
    __tablename__ = "clients"
    id: Mapped[int]=mapped_column(
        Integer,
        primary_key=True,
        index=True
    )
    nom:Mapped[str]=mapped_column(
        String(100),
        nullable=False
    )
    prenom:Mapped[String]=mapped_column(
        String(100),
        nullable=False
    )
    telephone:Mapped[str]=mapped_column(
        String(20),
        nullable=False
    )
    email:Mapped[str|None]=mapped_column(
        String(100),
        nullable=True
    )
    adresse:Mapped[str|None]=mapped_column(
        Text,
        nullable=True
    )
    created_at:Mapped[datetime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    destinataires: Mapped[list["Destinataire"]] = relationship(
        "Destinataire",
        back_populates="client",
    )

    colis: Mapped[list["Colis"]] = relationship(
        "Colis",
        back_populates="client",
    )
    