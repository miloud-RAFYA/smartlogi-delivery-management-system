from datetime import datetime
from pydantic import BaseModel,ConfigDict,EmailStr,Field

class ClientCreate(BaseModel):
    nom:str=Field(min_length=2,max_length=100)
    prenom:str=Field(min_length=2,max_length=100)
    telephone:str=Field(min_length=8,max_length=20)
    email:EmailStr|None=None
    adresse:str |None=None

class ClientUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    telephone: str | None = Field(default=None, min_length=8, max_length=20)
    email: EmailStr | None = None
    adresse: str | None = None

class ClientResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    telephone: str
    email: EmailStr | None
    adresse: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
