
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db


router = APIRouter(
    prefix="/colis",
    tags=["Colis"]
)


@router.get("/")
def get_colis(db: Session = Depends(get_db)):
    return {
        "message": "Session PostgreSQL disponible"
    }
