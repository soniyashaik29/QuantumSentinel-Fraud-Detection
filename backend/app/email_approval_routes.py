
import os
import secrets
import hashlib
import html

from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import quote

from bson import ObjectId
from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv

from database.connection import (
    users_collection,
    email_approval_tokens_collection
)

from app.email_service import send_user_decision_email


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / "backend" / ".env")

EMAIL_APPROVAL_BASE_URL = os.getenv(
    "EMAIL_APPROVAL_BASE_URL"
)

router = APIRouter()


def hash_token(token):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def create_email_approval_links(
    user_id,
    full_name,
    user_email
):
    if not EMAIL_APPROVAL_BASE_URL:
        raise ValueError(
            "EMAIL_APPROVAL_BASE_URL is missing."
        )

    links = {}

    now = datetime.now(timezone.utc)

    for decision in ["approved", "rejected"]:

        token = secrets.token_urlsafe(32)

        email_approval_tokens_collection.insert_one({
            "token_hash": hash_token(token),
            "user_id": str(user_id),
            "decision": decision,
            "created_at": now,
            "expires_at": now + timedelta(hours=24),
            "used_at": None
        })

        links[decision] = (
            f"{EMAIL_APPROVAL_BASE_URL.rstrip('/')}"
            f"/api/email-approval/{quote(token)}"
        )

    return links


@router.get("/{token}", response_class=HTMLResponse)
def preview_email_decision(token: str):

    token_record = email_approval_tokens_collection.find_one({
        "token_hash": hash_token(token),
        "used_at": None,
        "expires_at": {
            "$gt": datetime.now(timezone.utc)
        }
    })

    if not token_record:
        raise HTTPException(
            status_code=400,
            detail="This approval link is invalid or expired."
        )

    user = users_collection.find_one({
        "_id": ObjectId(token_record["user_id"])
    })

    if not user or user.get("approval_status") != "pending":
        raise HTTPException(
            status_code=400,
            detail="This registration has already been processed."
        )

    decision = token_record["decision"]

    action = (
        "approve this registration"
        if decision == "approved"
        else "reject this registration"
    )

    safe_name = html.escape(
        user.get("full_name", "User")
    )

    safe_email = html.escape(
        user.get("email", "")
    )

    safe_token = html.escape(token, quote=True)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>QuantumSentinel Approval</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">

        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #101827;
                color: white;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
            }}

            .card {{
                background: #1d293b;
                padding: 35px;
                border-radius: 14px;
                max-width: 420px;
                width: 90%;
                text-align: center;
                box-sizing: border-box;
            }}

            button {{
                background: #2563eb;
                color: white;
                border: 0;
                padding: 13px 25px;
                border-radius: 7px;
                cursor: pointer;
                font-size: 16px;
            }}

            p {{
                line-height: 1.6;
            }}
        </style>
    </head>

    <body>
        <div class="card">

            <h2>QuantumSentinel</h2>

            <p>Registration request from:</p>

            <p><strong>{safe_name}</strong></p>

            <p>{safe_email}</p>

            <p>Are you sure you want to {action}?</p>

            <form method="post"
                  action="/api/email-approval/confirm">

                <input
                    type="hidden"
                    name="token"
                    value="{safe_token}"
                >

                <button type="submit">
                    Confirm Decision
                </button>

            </form>

        </div>
    </body>
    </html>
    """


@router.post("/confirm", response_class=HTMLResponse)
def confirm_email_decision(token: str = Form(...)):

    now = datetime.now(timezone.utc)

    token_record = email_approval_tokens_collection.find_one({
        "token_hash": hash_token(token),
        "used_at": None,
        "expires_at": {
            "$gt": now
        }
    })

    if not token_record:
        raise HTTPException(
            status_code=400,
            detail="This approval link is invalid, expired, or already used."
        )

    user_id = token_record["user_id"]
    decision = token_record["decision"]

    if decision not in ["approved", "rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid approval decision."
        )

    # Consume this token only once.
    consumed = email_approval_tokens_collection.update_one(
        {
            "_id": token_record["_id"],
            "used_at": None,
            "expires_at": {
                "$gt": now
            }
        },
        {
            "$set": {
                "used_at": now
            }
        }
    )

    if consumed.modified_count != 1:
        raise HTTPException(
            status_code=400,
            detail="This approval link has already been used."
        )

    update_values = {
        "approval_status": decision,
        "is_active": decision == "approved"
    }

    if decision == "approved":

        update_values["approved_at"] = now
        update_values["approved_by"] = "Gmail approval"

    else:

        update_values["rejected_at"] = now
        update_values["rejected_by"] = "Gmail approval"

    result = users_collection.update_one(
        {
            "_id": ObjectId(user_id),
            "role": "user",
            "approval_status": "pending"
        },
        {
            "$set": update_values
        }
    )

    if result.modified_count != 1:
        raise HTTPException(
            status_code=409,
            detail="This registration has already been processed."
        )

    # Invalidate the other decision link for this registration.
    email_approval_tokens_collection.update_many(
        {
            "user_id": user_id,
            "used_at": None
        },
        {
            "$set": {
                "used_at": now
            }
        }
    )

    user = users_collection.find_one({
        "_id": ObjectId(user_id)
    })

    # Send notification email to the registered user.
    email_status = "failed"

    try:

        print(
            f"Sending {decision} notification email to: "
            f"{user.get('email', 'Unknown')}"
        )

        email_sent = send_user_decision_email(
            user.get("full_name", "User"),
            user["email"],
            decision
        )

        if email_sent:

            email_status = "accepted"

            print(
                "User notification email accepted by Brevo."
            )

        else:

            print(
                "User notification email was not accepted "
                "by the email service."
            )

    except Exception as error:

        print(
            "User notification email failed:",
            str(error)
        )

        email_status = "failed"

    message = (
        "Account approved successfully."
        if decision == "approved"
        else "Registration decision recorded successfully."
    )

    safe_message = html.escape(message)

    safe_user_name = html.escape(
        user.get("full_name", "User")
    )

    return f"""
    <!DOCTYPE html>
    <html>

    <head>
        <title>QuantumSentinel</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
    </head>

    <body style="font-family:Arial;text-align:center;padding:50px;">

        <h2>QuantumSentinel</h2>

        <h3>{safe_message}</h3>

        <p>User: {safe_user_name}</p>

        <p>Notification email: {email_status}</p>

    </body>

    </html>
    """