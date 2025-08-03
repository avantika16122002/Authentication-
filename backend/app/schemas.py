from pydantic import BaseModel, EmailStr
from typing import List, Optional

class FirmBase(BaseModel):
    name: str
    description: Optional[str] = None

class FirmCreate(FirmBase):
    pass

class FirmUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class Firm(FirmBase):
    id: int
    owner_id: int
    class Config:
        orm_mode = True

class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str]
    email: Optional[EmailStr]
    password: Optional[str]

class User(UserBase):
    id: int
    firms: List[Firm] = []
    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str = None