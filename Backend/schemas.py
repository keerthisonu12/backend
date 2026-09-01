from pydantic import BaseModel, EmailStr
from datetime import datetime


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


class TaskCreateRequest(BaseModel):

    title: str
    description: str
    assigned_user_id: int
    due_date: datetime
    priority: str = "Medium"


class TaskUpdateRequest(BaseModel):

    title: str
    description: str
    assigned_user_id: int
    due_date: datetime
    priority: str
    status: str
    progress: int


class CommentCreateRequest(BaseModel):

    task_id: int
    user_id: int
    comment: str