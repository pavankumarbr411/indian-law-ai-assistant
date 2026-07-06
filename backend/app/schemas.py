from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# Registration schema
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

# Login schema (email only)
class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True  # For Pydantic v2

# Response after login
class UserLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: Optional[str]
    email: str

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

class CaseCreate(BaseModel):
    title: str
    description: str

class CaseResponse(BaseModel):
    id: int
    title: str
    description: str
    date_created: datetime

    class Config:
        from_attributes = True
