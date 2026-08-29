from pydantic import BaseModel, EmailStr


class SignupRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone_number: str
    city: str
    state: str
    country: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str