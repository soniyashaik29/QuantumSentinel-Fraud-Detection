
import numpy as np

from .model_loader import (
    random_forest_model,
    xgboost_model,
    scaler,
    feature_names
)


def prepare_transactions(transactions):

    values = []

    for transaction in transactions:

        if isinstance(transaction, dict):

            missing = [
                name for name in feature_names
                if name not in transaction
            ]

            if missing:
                raise ValueError(f"Missing features: {missing}")

            values.append([
                transaction[name] for name in feature_names
            ])

        else:
            values.append(list(transaction))

    input_array = np.asarray(values, dtype=np.float64)

    if input_array.ndim != 2 or input_array.shape[1] != 30:
        raise ValueError("Exactly 30 features are required")

    if not np.isfinite(input_array).all():
        raise ValueError("Invalid transaction values")

    return input_array


def predict_transactions_batch(transactions):

    if not transactions:
        return []

    input_array = prepare_transactions(transactions)

    scaled_data = scaler.transform(input_array)

    # Exclude Time for the 29-feature classifiers
    model_input = scaled_data[:, 1:]

    rf_predictions = random_forest_model.predict(model_input)
    rf_probabilities = random_forest_model.predict_proba(model_input)[:, 1]

    xgb_predictions = xgboost_model.predict(model_input)
    xgb_probabilities = xgboost_model.predict_proba(model_input)[:, 1]

    results = []

    for i in range(len(transactions)):

        rf_prediction = int(rf_predictions[i])
        xgb_prediction = int(xgb_predictions[i])

        results.append({
            "random_forest": {
                "prediction": rf_prediction,
                "result": "Fraud" if rf_prediction == 1 else "Legitimate",
                "fraud_probability": round(float(rf_probabilities[i]), 6)
            },
            "xgboost": {
                "prediction": xgb_prediction,
                "result": "Fraud" if xgb_prediction == 1 else "Legitimate",
                "fraud_probability": round(float(xgb_probabilities[i]), 6)
            }
        })

    return results


def predict_transaction(transaction_data):

    return predict_transactions_batch([transaction_data])[0]
