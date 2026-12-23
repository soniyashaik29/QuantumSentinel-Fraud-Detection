
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException

from auth.dependencies import get_current_user
from database.connection import (
    users_collection,
    transactions_collection,
    uploads_collection,
    analysis_history_collection
)

router = APIRouter()


@router.get("/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    user = users_collection.find_one({
        "_id": ObjectId(current_user["user_id"])
    })

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User account not found."
        )

    return {
        "status": "success",
        "user": {
            "user_id": str(user["_id"]),
            "full_name": user.get("full_name", ""),
            "email": user.get("email", ""),
            "role": user.get("role", "user"),
            "created_at": user.get("created_at")
        }
    }



@router.get("/dashboard")
def get_user_dashboard(
    current_user: dict = Depends(get_current_user)
):
    user_id = current_user["user_id"]

    total_transactions = transactions_collection.count_documents({
        "user_id": user_id
    })

    total_uploads = uploads_collection.count_documents({
        "user_id": user_id
    })

    total_analyses = analysis_history_collection.count_documents({
        "user_id": user_id
    })

    fraud_count = 0
    legitimate_count = 0
    needs_review_count = 0

    model_names = [
        "random_forest",
        "xgboost",
        "classical_rbm",
        "quantum_rbm"
    ]

    transactions = transactions_collection.find({
        "user_id": user_id
    })

    for transaction in transactions:
        predictions = transaction.get("prediction_result", {})
        outcomes = []

        for model_name in model_names:
            result = predictions.get(model_name)

            if not isinstance(result, dict):
                continue

            if result.get("status") == "error":
                continue

            prediction = result.get("prediction")

            if prediction is None:
                continue

            try:
                prediction = int(prediction)
            except (ValueError, TypeError):
                continue

            if prediction in (0, 1):
                outcomes.append(prediction)

        # All four models must provide valid predictions
        if len(outcomes) != 4:
            needs_review_count += 1
            continue

        fraud_votes = outcomes.count(1)
        legitimate_votes = outcomes.count(0)

        if fraud_votes >= 3:
            fraud_count += 1

        elif legitimate_votes >= 3:
            legitimate_count += 1

        else:
            needs_review_count += 1

    classified_count = fraud_count + legitimate_count

    fraud_rate = (
        (fraud_count / classified_count) * 100
        if classified_count else 0
    )

    return {
        "status": "success",
        "dashboard": {
            "total_transactions": total_transactions,
            "fraud_transactions": fraud_count,
            "legitimate_transactions": legitimate_count,
            "needs_review": needs_review_count,
            "fraud_rate": round(fraud_rate, 2),
            "total_uploads": total_uploads,
            "total_analyses": total_analyses
        }
    }




@router.get("/transactions")
def get_my_transactions(
    current_user: dict = Depends(get_current_user)
):
    transactions = list(
        transactions_collection.find({
            "user_id": current_user["user_id"]
        }).sort("_id", -1).limit(100)
    )

    for transaction in transactions:
        transaction["_id"] = str(transaction["_id"])

    return {
        "status": "success",
        "total_transactions": len(transactions),
        "transactions": transactions
    }
