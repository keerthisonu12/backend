from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from datetime import datetime, timedelta
import secrets

from database import get_db
from models import User, PasswordResetToken, Task, Comment
from schemas import (
    SignupRequest,
    LoginRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    TaskCreateRequest,
    TaskUpdateRequest,
    CommentCreateRequest
)


router = APIRouter()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/signup")
def signup(user: SignupRequest, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == user.email).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    hashed_password = pwd_context.hash(user.password)

    new_user = User(
        name=user.name,
        email=user.email,
        password=hashed_password,
        phone_number=user.phone_number,
        city=user.city,
        state=user.state,
        country=user.country
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user_id": new_user.id
    }


@router.post("/login")
def login(user: LoginRequest, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == user.email).first()

    if not existing_user:
        raise HTTPException(
            status_code=400,
            detail="Invalid email or password"
        )

    if not pwd_context.verify(user.password, existing_user.password):
        raise HTTPException(
            status_code=400,
            detail="Invalid email or password"
        )

    return {
        "message": "Login successful",
        "user_id": existing_user.id,
        "name": existing_user.name,
        "email": existing_user.email
    }


@router.post("/forgot-password")
def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(User.email == request.email).first()

    if not user:
        raise HTTPException(
            status_code=400,
            detail="Email not registered"
        )

    token = secrets.token_urlsafe(32)

    expires_at = datetime.utcnow() + timedelta(minutes=15)

    reset_token = PasswordResetToken(
        user_id=user.id,
        token=token,
        expires_at=expires_at
    )

    db.add(reset_token)
    db.commit()

    return {
        "message": "Password reset token generated",
        "token": token
    }


@router.post("/reset-password")
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):

    reset_token = db.query(PasswordResetToken).filter(
        PasswordResetToken.token == request.token
    ).first()

    if not reset_token:
        raise HTTPException(
            status_code=400,
            detail="Invalid reset token"
        )

    if reset_token.expires_at < datetime.utcnow():
        db.delete(reset_token)
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Reset token has expired"
        )

    user = db.query(User).filter(
        User.id == reset_token.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=400,
            detail="User not found"
        )

    user.password = pwd_context.hash(request.new_password)

    db.delete(reset_token)
    db.commit()

    return {
        "message": "Password reset successful"
    }


# ---------------- USER API ----------------

@router.get("/users")
def get_users(db: Session = Depends(get_db)):

    users = db.query(User).all()

    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
        for user in users
    ]


# ---------------- TASK APIs ----------------

@router.post("/tasks")
def create_task(
    task: TaskCreateRequest,
    db: Session = Depends(get_db)
):

    assigned_user = db.query(User).filter(
        User.id == task.assigned_user_id
    ).first()

    if not assigned_user:
        raise HTTPException(
            status_code=404,
            detail="Assigned user not found"
        )

    new_task = Task(
        title=task.title,
        description=task.description,
        assigned_user_id=task.assigned_user_id,
        created_by=task.assigned_user_id,
        due_date=task.due_date,
        priority=task.priority,
        status="To Do",
        progress=0
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return {
        "message": "Task created successfully",
        "task_id": new_task.id
    }


@router.get("/tasks")
def get_tasks(db: Session = Depends(get_db)):

    tasks = db.query(Task).all()

    return tasks


@router.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    task: TaskUpdateRequest,
    db: Session = Depends(get_db)
):

    existing_task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not existing_task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    existing_task.title = task.title
    existing_task.description = task.description
    existing_task.assigned_user_id = task.assigned_user_id
    existing_task.due_date = task.due_date
    existing_task.priority = task.priority
    existing_task.status = task.status
    existing_task.progress = task.progress

    db.commit()
    db.refresh(existing_task)

    return {
        "message": "Task updated successfully",
        "task_id": existing_task.id
    }


@router.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db)
):

    existing_task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not existing_task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    db.delete(existing_task)
    db.commit()

    return {
        "message": "Task deleted successfully"
    }


# ---------------- COMMENT APIs ----------------

@router.post("/comments")
def create_comment(
    comment: CommentCreateRequest,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(
        Task.id == comment.task_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    user = db.query(User).filter(
        User.id == comment.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    new_comment = Comment(
        task_id=comment.task_id,
        user_id=comment.user_id,
        comment=comment.comment,
        created_at=datetime.utcnow()
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return {
        "message": "Comment added successfully",
        "comment_id": new_comment.id
    }


@router.get("/comments/{task_id}")
def get_comments(
    task_id: int,
    db: Session = Depends(get_db)
):

    comments = db.query(Comment).filter(
        Comment.task_id == task_id
    ).all()

    return comments