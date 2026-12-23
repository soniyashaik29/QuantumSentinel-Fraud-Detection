
from datetime import datetime, timezone

from bson import ObjectId

from database.connection import (
    transactions_collection,
    uploads_collection,
    analysis_history_collection
)

from services.prediction_service import (
    predict_all_models,
    predict_all_models_batch
)


BATCH_SIZE = 500


def process_batch(user_id, upload_id, valid_transactions):

    results = []
    successful_count = 0
    failed_count = 0

    total_transactions = len(valid_transactions)

    # Process transactions in manageable chunks
    for start in range(0, total_transactions, BATCH_SIZE):

        chunk = valid_transactions[start:start + BATCH_SIZE]

        chunk_results = []

        # Try optimized batch prediction first
        try:

            predictions_list = predict_all_models_batch(chunk)

            if len(predictions_list) != len(chunk):
                raise ValueError(
                    "Batch prediction returned an incorrect result count."
                )

        except Exception:

            # Fallback: isolate failures using individual predictions
            predictions_list = []

            for transaction in chunk:

                try:
                    predictions_list.append(
                        predict_all_models(transaction)
                    )

                except Exception as error:
                    predictions_list.append({
                        "_prediction_error": str(error)
                    })

        transaction_records = []

        # Prepare MongoDB records
        for index, transaction in enumerate(chunk):

            row_number = start + index + 1
            predictions = predictions_list[index]

            if "_prediction_error" in predictions:

                results.append({
                    "row_number": row_number,
                    "status": "error",
                    "message": predictions["_prediction_error"]
                })

                failed_count += 1
                continue

            model_errors = [
                name
                for name, result in predictions.items()
                if isinstance(result, dict)
                and result.get("status") == "error"
            ]

            if model_errors:

                results.append({
                    "row_number": row_number,
                    "status": "error",
                    "message": (
                        "Prediction failed for models: "
                        + ", ".join(model_errors)
                    )
                })

                failed_count += 1
                continue

            record = {
                "user_id": str(user_id),
                "upload_id": str(upload_id),
                "row_number": row_number,
                "transaction_data": transaction,
                "prediction_result": predictions,
                "created_at": datetime.now(timezone.utc)
            }

            transaction_records.append(record)

            results.append({
                "row_number": row_number,
                "predictions": predictions
            })

            successful_count += 1

        # Save each chunk immediately
        if transaction_records:

            transactions_collection.insert_many(
                transaction_records
            )

        print(
            f"Processed {min(start + len(chunk), total_transactions)}"
            f"/{total_transactions} transactions"
        )

    # Save analysis summary
    analysis_record = {
        "user_id": str(user_id),
        "upload_id": str(upload_id),
        "total_transactions": total_transactions,
        "successful_predictions": successful_count,
        "failed_predictions": failed_count,
        "status": "completed",
        "created_at": datetime.now(timezone.utc)
    }

    analysis_result = analysis_history_collection.insert_one(
        analysis_record
    )

    # Update upload status
    uploads_collection.update_one(
        {
            "_id": ObjectId(upload_id),
            "user_id": str(user_id)
        },
        {
            "$set": {
                "status": "analysis_completed",
                "successful_predictions": successful_count,
                "failed_predictions": failed_count,
                "analysis_id": str(analysis_result.inserted_id)
            }
        }
    )

    return {
        "status": "success",
        "total_transactions": total_transactions,
        "successful_predictions": successful_count,
        "failed_predictions": failed_count,
        "analysis_id": str(analysis_result.inserted_id),
        "results": results
    }
