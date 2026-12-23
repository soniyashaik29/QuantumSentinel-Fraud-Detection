
from fastapi import APIRouter, Depends

from auth.dependencies import get_current_admin

from database.connection import (
    users_collection,
    uploads_collection,
    transactions_collection,
    analysis_history_collection,
    login_activity_collection
)

router = APIRouter()


@router.get("/dashboard")
def get_admin_dashboard(
    admin: dict = Depends(get_current_admin)
):
    total_users = users_collection.count_documents({})
    active_users = users_collection.count_documents({
        "is_active": True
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
            "total_uploads": total_uploads,
            "total_transactions": total_transactions,
            "total_analyses": total_analyses,
            "total_successful_logins": total_logins
        }
    }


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
