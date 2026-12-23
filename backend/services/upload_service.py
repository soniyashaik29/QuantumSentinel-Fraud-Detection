
import io
import json
from pathlib import Path

import pandas as pd

from ml.model_loader import feature_names


ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".json"}
MAX_FILE_SIZE = 150 * 1024 * 1024   # 150 MB


def read_uploaded_file(filename: str, file_content: bytes):
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Unsupported file format. Upload CSV, XLSX, XLS or JSON."
        )

    if not file_content:
        raise ValueError("The uploaded file is empty.")

    if len(file_content) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds the 150 MB limit.")

    try:
        if extension == ".csv":
            dataframe = pd.read_csv(io.BytesIO(file_content))

        elif extension in {".xlsx", ".xls"}:
            dataframe = pd.read_excel(io.BytesIO(file_content))

        else:
            json_data = json.loads(file_content.decode("utf-8"))

            if isinstance(json_data, list):
                dataframe = pd.DataFrame(json_data)
            elif isinstance(json_data, dict):
                dataframe = pd.DataFrame([json_data])
            else:
                raise ValueError("JSON must contain an object or a list of objects.")

    except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError("Unable to read the file. Please check its contents.")
    except Exception:
        raise ValueError("File reading failed. Please check the file format.")

    if dataframe.empty:
        raise ValueError("The uploaded file contains no transaction records.")

    dataframe.columns = [
        str(column).strip()
        for column in dataframe.columns
    ]

    if dataframe.columns.duplicated().any():
        raise ValueError("The file contains duplicate column names.")

    missing_columns = [
        name for name in feature_names
        if name not in dataframe.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing_columns)
        )

    return dataframe


def validate_transactions(dataframe: pd.DataFrame):
    valid_rows = []
    invalid_rows = []

    for index, row in dataframe.iterrows():
        transaction = {}
        errors = []

        for feature in feature_names:
            value = pd.to_numeric(row[feature], errors="coerce")

            if pd.isna(value):
                errors.append(f"{feature} must be a valid number.")
                continue

            if not float("-inf") < float(value) < float("inf"):
                errors.append(f"{feature} must be finite.")
                continue

            transaction[feature] = float(value)

        if errors:
            invalid_rows.append({
                "row_number": int(index) + 2,
                "errors": errors
            })
        else:
            valid_rows.append(transaction)

    return {
        "valid_transactions": valid_rows,
        "invalid_rows": invalid_rows,
        "total_rows": len(dataframe),
        "valid_count": len(valid_rows),
        "invalid_count": len(invalid_rows)
    }
