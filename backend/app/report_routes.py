
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from io import BytesIO

from auth.dependencies import get_current_user
from database.connection import transactions_collection, uploads_collection

from services.report_service import (
    generate_csv_report,
    generate_json_report
)

router = APIRouter()


def get_user_transactions(user_id, upload_id):
    if not ObjectId.is_valid(upload_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid upload ID."
        )

    upload = uploads_collection.find_one({
        "_id": ObjectId(upload_id),
        "user_id": user_id
    })

    if not upload:
        raise HTTPException(
            status_code=404,
            detail="Upload not found."
        )

    transactions = list(
        transactions_collection.find({
            "user_id": user_id,
            "upload_id": upload_id
        }).sort("row_number", 1)
    )

    if not transactions:
        raise HTTPException(
            status_code=404,
            detail="No analyzed transactions found."
        )

    return upload, transactions


@router.get("/{upload_id}/csv")
def download_csv_report(
    upload_id: str,
    current_user: dict = Depends(get_current_user)
):
    upload, transactions = get_user_transactions(
        current_user["user_id"],
        upload_id
    )

    report = generate_csv_report(transactions)

    filename = f"QuantumSentinel_Report_{upload_id}.csv"

    return StreamingResponse(
        BytesIO(report.encode("utf-8")),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


@router.get("/{upload_id}/json")
def download_json_report(
    upload_id: str,
    current_user: dict = Depends(get_current_user)
):
    upload, transactions = get_user_transactions(
        current_user["user_id"],
        upload_id
    )

    summary = {
        "filename": upload.get("filename"),
        "total_rows": upload.get("total_rows"),
        "valid_rows": upload.get("valid_count"),
        "invalid_rows": upload.get("invalid_count")
    }

    report = generate_json_report(
        transactions,
        summary
    )

    filename = f"QuantumSentinel_Report_{upload_id}.json"

    return StreamingResponse(
        BytesIO(report.encode("utf-8")),
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
