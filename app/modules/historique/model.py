from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.colis.model import Colis


class Historique(Base):
    __tablename__ = "historiques"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    colis_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("colis.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    statut: Mapped[str] = mapped_column(String(30), nullable=False)
    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    commentaire: Mapped[str | None] = mapped_column(Text, nullable=True)

    colis: Mapped["Colis"] = relationship(
        "Colis",
        back_populates="historiques",
    )
