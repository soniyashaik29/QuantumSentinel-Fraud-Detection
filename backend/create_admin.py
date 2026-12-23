
from datetime import datetime, timezone
from getpass import getpass
import re

from database.connection import users_collection
from auth.security import hash_password


def create_admin():
    print("\n===== QuantumSentinel Admin Setup =====")

    full_name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()
    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not full_name or len(full_name) < 2:
        print("Error: Please enter a valid name.")
        return

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        print("Error: Invalid email address.")
        return

    if len(password) < 8:
        print("Error: Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    if users_collection.find_one({"email": email}):
        print("Error: An account with this email already exists.")
        return

    admin_data = {
        "full_name": full_name,
        "email": email,
        "password_hash": hash_password(password),
        "role": "admin",
        "is_active": True,
        "created_at": datetime.now(timezone.utc)
    }

    users_collection.insert_one(admin_data)

    print("\nAdmin account created successfully!")
    print("Admin email:", email)
    print("Role: admin")


if __name__ == "__main__":
    create_admin()
