
import torch
import numpy as np
import joblib
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_ROOT / "saved_models"


class RBM(torch.nn.Module):

    def __init__(self, n_visible, n_hidden):
        super().__init__()

        self.W = torch.nn.Parameter(
            torch.randn(n_visible, n_hidden) * 0.01
        )

        self.visible_bias = torch.nn.Parameter(
            torch.zeros(n_visible)
        )

        self.hidden_bias = torch.nn.Parameter(
            torch.zeros(n_hidden)
        )

    def hidden_probabilities(self, visible):
        return torch.sigmoid(
            torch.matmul(visible, self.W) + self.hidden_bias
        )


checkpoint = torch.load(
    MODEL_DIR / "classical_rbm.pth",
    map_location="cpu",
    weights_only=False
)

classical_rbm = RBM(
    checkpoint["n_visible"],
    checkpoint["n_hidden"]
)

classical_rbm.load_state_dict(
    checkpoint["model_state_dict"]
)

classical_rbm.eval()


classical_classifier = joblib.load(
    MODEL_DIR / "classical_rbm_classifier.pkl"
)


def predict_classical_rbm_batch(transactions):

    if not transactions:
        return []

    values = np.asarray(
        transactions,
        dtype=np.float32
    )

    if values.ndim != 2:
        raise ValueError("Expected a 2D transaction array")

    if values.shape[1] != checkpoint["n_visible"]:
        raise ValueError(
            f"Expected {checkpoint['n_visible']} features, "
            f"received {values.shape[1]}"
        )

    if not np.isfinite(values).all():
        raise ValueError("Invalid transaction values")

    with torch.no_grad():

        tensor_data = torch.tensor(
            values,
            dtype=torch.float32
        )

        hidden_features = (
            classical_rbm.hidden_probabilities(tensor_data)
        ).numpy()

    predictions = classical_classifier.predict(hidden_features)

    probabilities = (
        classical_classifier.predict_proba(hidden_features)[:, 1]
    )

    results = []

    for prediction, probability in zip(predictions, probabilities):

        prediction = int(prediction)

        results.append({
            "prediction": prediction,
            "result": "Fraud" if prediction == 1 else "Legitimate",
            "fraud_probability": round(float(probability), 6)
        })

    return results


def predict_classical_rbm(transaction_data):

    return predict_classical_rbm_batch([transaction_data])[0]
