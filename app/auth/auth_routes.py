from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.schemas.user import RegisterSchema, LoginSchema
from app.database.models import User
from app.database.dependencies import get_db

from app.auth.hashing import (
    hash_password,
    verify_password
)

from app.auth.jwt_handler import create_access_token

router = APIRouter()

# ------------------
# Register API
# ------------------
@router.post("/register")
def register(
    user: RegisterSchema,
    db: Session = Depends(get_db)
):

    existing = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing:
        return {
            "message": "User already exists"
        }

    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(
            user.password
        )
    )

    db.add(new_user)
    db.commit()

    return {
        "message": "User created successfully"
    }


# ------------------
# Login API
# ------------------

@router.post("/login")
def login(
    user: LoginSchema,
    db: Session = Depends(get_db)
):

    db_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if not db_user:
        return {
            "message": "Invalid Email"
        }

    if not verify_password(
        user.password,
        db_user.password
    ):
        return {
            "message": "Wrong Password"
        }

    token = create_access_token(
        {
            "user_id": db_user.id
        }
    )

    return {
        "access_token": token
    }