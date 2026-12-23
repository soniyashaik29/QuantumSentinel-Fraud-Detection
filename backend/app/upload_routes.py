
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from auth.dependencies import get_current_user

from database.connection import uploads_collection

from services.upload_service import (
    read_uploaded_file,
    validate_transactions,
    MAX_FILE_SIZE
)

from services.batch_service import process_batch

router = APIRouter()


# ==========================================
# 1. VALIDATE UPLOADED FILE
# ==========================================

@router.post("/validate")
async def validate_uploaded_file(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    try:
        filename = Path(file.filename or "").name

        if not filename:
            raise HTTPException(
                status_code=400,
                detail="Please select a file."
            )

        file_content = await file.read(MAX_FILE_SIZE + 1)

        dataframe = read_uploaded_file(
            filename,
            file_content
        )

        validation = validate_transactions(dataframe)

        upload_record = {
            "user_id": current_user["user_id"],
            "filename": filename,
            "file_type": Path(filename).suffix.lower(),
            "total_rows": validation["total_rows"],
            "valid_count": validation["valid_count"],
            "invalid_count": validation["invalid_count"],
            "status": "validated",
            "uploaded_at": datetime.now(timezone.utc)
        }

        result = uploads_collection.insert_one(upload_record)

        return {
            "status": "success",
            "message": "File uploaded and validated successfully.",
            "upload_id": str(result.inserted_id),
            "filename": filename,
            "validation": {
                "total_rows": validation["total_rows"],
                "valid_count": validation["valid_count"],
                "invalid_count": validation["invalid_count"],
                "invalid_rows_preview": validation["invalid_rows"][:50]
            }
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="File upload or validation failed."
        )

    finally:
        await file.close()


# ==========================================
# 2. UPLOAD AND ANALYZE DATASET
# ==========================================

@router.post("/analyze")
async def analyze_uploaded_file(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    upload_id = None

    try:
        filename = Path(file.filename or "").name

        if not filename:
            raise HTTPException(
                status_code=400,
                detail="Please select a file."
            )

        # Read uploaded file
        file_content = await file.read(MAX_FILE_SIZE + 1)

        # Convert file into DataFrame
        dataframe = read_uploaded_file(
            filename,
            file_content
        )

        # Validate all 30 transaction features
        validation = validate_transactions(dataframe)

        # Save upload information
        upload_record = {
            "user_id": current_user["user_id"],
            "filename": filename,
            "file_type": Path(filename).suffix.lower(),
            "total_rows": validation["total_rows"],
            "valid_count": validation["valid_count"],
            "invalid_count": validation["invalid_count"],
            "status": "processing",
            "uploaded_at": datetime.now(timezone.utc)
        }

        upload_result = uploads_collection.insert_one(
            upload_record
        )

        upload_id = str(upload_result.inserted_id)

        # Run all four prediction models
        batch_result = process_batch(
            current_user["user_id"],
            upload_id,
            validation["valid_transactions"]
        )

        return {
            "status": "success",
            "message": "Dataset analysis completed successfully.",

            "upload": {
                "upload_id": upload_id,
                "filename": filename
            },

            "validation": {
                "total_rows": validation["total_rows"],
                "valid_count": validation["valid_count"],
                "invalid_count": validation["invalid_count"],
                "invalid_rows_preview": validation["invalid_rows"][:50]
            },

            "analysis": {
                "total_transactions": batch_result["total_transactions"],
                "successful_predictions": batch_result["successful_predictions"],
                "failed_predictions": batch_result["failed_predictions"],
                "analysis_id": batch_result["analysis_id"],
                "results_preview": batch_result["results"][:50]
            }
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        # Mark the upload as failed if analysis could not finish
        if upload_id:
            from bson import ObjectId

            uploads_collection.update_one(
                {
                    "_id": ObjectId(upload_id),
                    "user_id": current_user["user_id"]
                },
                {
                    "$set": {
                        "status": "failed",
                        "failed_at": datetime.now(timezone.utc)
                    }
                }
            )

        raise HTTPException(
            status_code=500,
            detail="Dataset analysis failed. Please try again."
        )

    finally:
        await file.close()
