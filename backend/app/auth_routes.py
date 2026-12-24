
from datetime import datetime, timezone
import re

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field

from database.connection import (
    users_collection,
    login_activity_collection,
    email_approval_tokens_collection
)

from auth.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.email_approval_routes import create_email_approval_links
from app.email_service import send_admin_approval_email


router = APIRouter()


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


# ==========================================
# USER REGISTRATION
# ==========================================

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(request: RegisterRequest):

    full_name = request.full_name.strip()
    email = request.email.strip().lower()

    if not full_name:
        raise HTTPException(
            status_code=400,
            detail="Full name is required."
        )

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address."
        )

    if request.password != request.confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match."
        )

    existing_user = users_collection.find_one({
        "email": email
    })

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists."
        )

    user_data = {
        "full_name": full_name,
        "email": email,
        "password_hash": hash_password(request.password),
        "role": "user",
        "is_active": False,
        "approval_status": "pending",
        "created_at": datetime.now(timezone.utc)
    }

    result = users_collection.insert_one(user_data)

    user_id = str(result.inserted_id)

    try:

        # Generate secure Gmail approval links
        links = create_email_approval_links(
            user_id,
            full_name,
            email
        )

        # Send approval request to administrator
        send_admin_approval_email(
            full_name,
            email,
            links["approved"],
            links["rejected"]
        )

    except Exception as error:

        print(
            "Admin approval email failed:",
            error
        )

        # Remove generated approval tokens
        email_approval_tokens_collection.delete_many({
            "user_id": user_id
        })

        # Remove incomplete registration
        users_collection.delete_one({
            "_id": result.inserted_id
        })

        raise HTTPException(
            status_code=503,
            detail=(
                "Registration could not be completed because "
                "the admin notification email failed. "
                "Please try again later."
            )
        )

    return {
        "status": "success",
        "message": (
            "Registration submitted successfully. "
            "Your account is awaiting admin approval. "
            "Please wait for an email notification."
        ),
        "user": {
            "user_id": user_id,
            "full_name": full_name,
            "email": email,
            "role": "user",
            "approval_status": "pending"
        }
    }


# ==========================================
# USER LOGIN
# ==========================================

@router.post("/login")
def login_user(
    request: LoginRequest,
    http_request: Request
):

    email = request.email.strip().lower()

    user = users_collection.find_one({
        "email": email
    })

    if (
        not user
        or not verify_password(
            request.password,
            user["password_hash"]
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    if not user.get("is_active", True):
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive."
        )

    user_id = str(user["_id"])
    role = user.get("role", "user")

    if (
        role != "admin"
        and user.get("approval_status", "approved") != "approved"
    ):
        raise HTTPException(
            status_code=403,
            detail="Your account is awaiting admin approval."
        )

    token = create_access_token({
        "sub": user_id,
        "email": email,
        "role": role
    })

    login_activity_collection.insert_one({
        "user_id": user_id,
        "email": email,
        "ip_address": (
            http_request.client.host
            if http_request.client
            else None
        ),
        "login_at": datetime.now(timezone.utc),
        "status": "success"
    })

    return {
        "status": "success",
        "message": "Login successful.",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "user_id": user_id,
            "full_name": user.get("full_name", ""),
            "email": email,
            "role": role
        }
    }
