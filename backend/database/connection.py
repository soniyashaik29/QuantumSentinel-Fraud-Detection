
import os
from pymongo import MongoClient
from dotenv import load_dotenv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / "backend" / ".env")

MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME")

if not MONGO_URI:
    raise ValueError("MONGO_URI is missing in backend/.env")

if not DATABASE_NAME:
    raise ValueError("DATABASE_NAME is missing in backend/.env")

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

database = client[DATABASE_NAME]

transactions_collection = database["transactions"]
# QuantumSentinel collections
users_collection = database["users"]
uploads_collection = database["uploads"]
analysis_history_collection = database["analysis_history"]
login_activity_collection = database["login_activity"]
email_approval_tokens_collection = database["email_approval_tokens"]

def test_connection():
    try:
        client.admin.command("ping")
        print("MongoDB Atlas connected successfully!")
        return True

    except Exception as error:
        print("MongoDB connection failed:", error)
        return False
users_collection.create_index("email", unique=True)