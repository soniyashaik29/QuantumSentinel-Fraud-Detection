
from ml.model_loader import feature_names
from ml.predict import (
    predict_transaction,
    predict_transactions_batch
)

from quantum.classical_rbm_predict import (
    predict_classical_rbm,
    predict_classical_rbm_batch
)

from quantum.quantum_predict import (
    predict_quantum_rbm,
    predict_quantum_rbm_batch
)


def predict_all_models_batch(transactions):

    if not transactions:
        return []

    # Validate every transaction before batch prediction
    for transaction in transactions:

        if set(transaction.keys()) != set(feature_names):
            raise ValueError(
                "Transaction must contain exactly 30 required features."
            )

    # Prepare inputs for all four models
    classical_inputs = [
        [
            transaction[name]
            for name in feature_names
            if name != "Time"
        ]
        for transaction in transactions
    ]

    quantum_inputs = [
        [
            transaction[name]
            for name in feature_names
        ]
        for transaction in transactions
    ]

    # Random Forest and XGBoost
    classical_ml_results = predict_transactions_batch(transactions)

    # Classical RBM
    classical_rbm_results = predict_classical_rbm_batch(
        classical_inputs
    )

    # Quantum-Assisted RBM
    quantum_rbm_results = predict_quantum_rbm_batch(
        quantum_inputs
    )

    # Combine all four model predictions
    combined_results = []

    for index in range(len(transactions)):

        combined_results.append({
            **classical_ml_results[index],
            "classical_rbm": classical_rbm_results[index],
            "quantum_rbm": quantum_rbm_results[index]
        })

    return combined_results


def predict_all_models(transaction):

    if set(transaction.keys()) != set(feature_names):
        raise ValueError(
            "Transaction must contain all 30 required features."
        )

    result = predict_transaction(transaction)

    try:
        rbm_input = [
            transaction[name]
            for name in feature_names
            if name != "Time"
        ]

        result["classical_rbm"] = predict_classical_rbm(
            rbm_input
        )

    except Exception as error:
        result["classical_rbm"] = {
            "status": "error",
            "message": str(error)
        }

    try:
        quantum_input = [
            transaction[name]
            for name in feature_names
        ]

        result["quantum_rbm"] = predict_quantum_rbm(
            quantum_input
        )

    except Exception as error:
        result["quantum_rbm"] = {
            "status": "error",
            "message": str(error)
        }

    return result
