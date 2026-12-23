
import csv
import io
import json
from datetime import datetime, timezone


def generate_csv_report(transactions):
    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Transaction ID",
        "Row Number",
        "Random Forest Prediction",
        "Random Forest Fraud Probability",
        "XGBoost Prediction",
        "XGBoost Fraud Probability",
        "Classical RBM Prediction",
        "Quantum RBM Prediction",
        "Analysis Date"
    ])

    for transaction in transactions:
        predictions = transaction.get("prediction_result", {})

        rf = predictions.get("random_forest", {})
        xgb = predictions.get("xgboost", {})
        classical = predictions.get("classical_rbm", {})
        quantum = predictions.get("quantum_rbm", {})

        writer.writerow([
            str(transaction.get("_id", "")),
            transaction.get("row_number", ""),
            rf.get("prediction", ""),
            rf.get("fraud_probability", ""),
            xgb.get("prediction", ""),
            xgb.get("fraud_probability", ""),
            classical.get("prediction", ""),
            quantum.get("prediction", ""),
            transaction.get("created_at", "")
        ])

    return output.getvalue()


def generate_json_report(transactions, summary=None):
    report = {
        "application": "QuantumSentinel-Fraud-Detection",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary or {},
        "total_transactions": len(transactions),
        "transactions": transactions
    }

    # Convert MongoDB ObjectId and datetime values
    return json.dumps(
        report,
        default=str,
        indent=4
    )
