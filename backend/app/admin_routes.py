
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from fastapi import APIRouter, Depends, HTTPException, status

from auth.dependencies import get_current_admin

from database.connection import (
    users_collection,
    uploads_collection,
    transactions_collection,
    analysis_history_collection,
    login_activity_collection
)

router = APIRouter()


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@router.get("/dashboard")
def get_admin_dashboard(
    admin: dict = Depends(get_current_admin)
):
    total_users = users_collection.count_documents({})

    active_users = users_collection.count_documents({
        "is_active": True
    })

    pending_users = users_collection.count_documents({
        "approval_status": "pending"
    })

    total_uploads = uploads_collection.count_documents({})
    total_transactions = transactions_collection.count_documents({})
    total_analyses = analysis_history_collection.count_documents({})

    total_logins = login_activity_collection.count_documents({
        "status": "success"
    })

    return {
        "status": "success",
        "admin": {
            "email": admin["email"],
            "role": admin["role"]
        },
        "statistics": {
            "total_users": total_users,
            "active_users": active_users,
            "pending_users": pending_users,
            "total_uploads": total_uploads,
            "total_transactions": total_transactions,
            "total_analyses": total_analyses,
            "total_successful_logins": total_logins
        }
    }


# --------------------------------------------------
# GET ALL USERS
# --------------------------------------------------

@router.get("/users")
def get_all_users(
    admin: dict = Depends(get_current_admin)
):
    users = list(
        users_collection.find(
            {},
            {
                "password_hash": 0
            }
        ).sort("_id", -1).limit(200)
    )

    for user in users:
        user["_id"] = str(user["_id"])

    return {
        "status": "success",
        "total_users": len(users),
        "users": users
    }


# --------------------------------------------------
# GET USERS WAITING FOR ADMIN APPROVAL
# --------------------------------------------------

@router.get("/pending-users")
def get_pending_users(
    admin: dict = Depends(get_current_admin)
):
    pending_users = list(
        users_collection.find(
            {
                "approval_status": "pending",
                "role": "user"
            },
            {
                "password_hash": 0
            }
        ).sort("_id", -1)
    )

    for user in pending_users:
        user["_id"] = str(user["_id"])

    return {
        "status": "success",
        "total_pending": len(pending_users),
        "pending_users": pending_users
    }


# --------------------------------------------------
# APPROVE USER REGISTRATION
# --------------------------------------------------

@router.patch("/users/{user_id}/approve")
def approve_user(
    user_id: str,
    admin: dict = Depends(get_current_admin)
):
    try:
        object_id = ObjectId(user_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID."
        )

    user = users_collection.find_one({
        "_id": object_id
    })

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )

    if user.get("role") == "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin accounts do not require approval."
        )

    if user.get("approval_status") != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This user is not waiting for approval."
        )

    users_collection.update_one(
        {"_id": object_id},
        {
            "$set": {
                "approval_status": "approved",
                "is_active": True,
                "approved_at": datetime.now(timezone.utc),
                "approved_by": admin["email"]
            }
        }
    )

    return {
        "status": "success",
        "message": "User registration approved successfully.",
        "user": {
            "user_id": user_id,
            "email": user["email"],
            "approval_status": "approved"
        }
    }


# --------------------------------------------------
# REJECT USER REGISTRATION
# --------------------------------------------------

@router.patch("/users/{user_id}/reject")
def reject_user(
    user_id: str,
    admin: dict = Depends(get_current_admin)
):
    try:
        object_id = ObjectId(user_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID."
        )

    user = users_collection.find_one({
        "_id": object_id
    })

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )

    if user.get("role") == "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin accounts cannot be rejected."
        )

    if user.get("approval_status") != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This user is not waiting for approval."
        )

    users_collection.update_one(
        {"_id": object_id},
        {
            "$set": {
                "approval_status": "rejected",
                "is_active": False,
                "rejected_at": datetime.now(timezone.utc),
                "rejected_by": admin["email"]
            }
        }
    )

    return {
        "status": "success",
        "message": "User registration rejected successfully.",
        "user": {
            "user_id": user_id,
            "email": user["email"],
            "approval_status": "rejected"
        }
    }


# --------------------------------------------------
# RECENT LOGIN ACTIVITY
# --------------------------------------------------

@router.get("/recent-activity")
def get_recent_activity(
    admin: dict = Depends(get_current_admin)
):
    recent_logins = list(
        login_activity_collection.find().sort(
            "_id", -1
        ).limit(20)
    )

    for login in recent_logins:
        login["_id"] = str(login["_id"])

    return {
        "status": "success",
        "recent_logins": recent_logins
    }
