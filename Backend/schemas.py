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


class ForgotPasswordRequest(BaseModel):

    email: EmailStr


class ResetPasswordRequest(BaseModel):

    token: str
    new_password: str