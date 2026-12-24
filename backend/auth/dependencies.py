
from bson import ObjectId
from bson.errors import InvalidId

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

import jwt

from auth.security import SECRET_KEY, ALGORITHM
from database.connection import users_collection


security = HTTPBearer()


# --------------------------------------------------
# AUTHENTICATE CURRENT USER
# --------------------------------------------------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")
        email = payload.get("email")
        role = payload.get("role")

        if not user_id or not email or not role:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token."
            )

        try:
            object_id = ObjectId(user_id)
        except (InvalidId, TypeError):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid user information in token."
            )

        # Always verify the latest account information in MongoDB.
        user = users_collection.find_one({
            "_id": object_id
        })

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account not found."
            )

        # Verify that the token still matches the account.
        if (
            user.get("email", "").lower() != email.lower()
            or user.get("role", "user") != role
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication information is no longer valid. Please log in again."
            )

        # Check whether the account is active.
        if not user.get("is_active", True):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account is inactive. Please contact the administrator."
            )

        # Admin accounts do not require user approval.
        if role != "admin":

            approval_status = user.get(
                "approval_status",
                "approved"
            )

            if approval_status == "pending":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Your account is awaiting admin approval."
                )

            if approval_status != "approved":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Your account has not been approved. Please contact the administrator."
                )

        return {
            "user_id": str(user["_id"]),
            "email": user["email"],
            "role": user.get("role", "user"),
            "full_name": user.get("full_name", ""),
            "approval_status": user.get(
                "approval_status",
                "approved"
            )
        }

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your session has expired. Please log in again."
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token."
        )


# --------------------------------------------------
# AUTHENTICATE ADMIN
# --------------------------------------------------

def get_current_admin(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required."
        )

    return current_user
