
import os
import smtplib
import html

from email.message import EmailMessage
from dotenv import load_dotenv
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / "backend" / ".env")

SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")


def send_email(to_email, subject, body, html_body=None):

    if not SMTP_EMAIL or not SMTP_APP_PASSWORD:
        raise ValueError("Gmail SMTP credentials are missing.")

    if not to_email:
        raise ValueError("Recipient email address is missing.")

    message = EmailMessage()

    message["Subject"] = subject
    message["From"] = SMTP_EMAIL
    message["To"] = to_email

    message.set_content(body)

    if html_body:
        message.add_alternative(
            html_body,
            subtype="html"
        )

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_APP_PASSWORD)
        server.send_message(message)

    return True


# ==========================================
# ADMIN APPROVAL EMAIL
# ==========================================

def send_admin_approval_email(
    full_name,
    user_email,
    approve_url,
    reject_url
):

    subject = "New Account Registration – QuantumSentinel"

    safe_name = html.escape(full_name)
    safe_email = html.escape(user_email)
    safe_approve_url = html.escape(approve_url, quote=True)
    safe_reject_url = html.escape(reject_url, quote=True)

    body = f"""
Hello Administrator,

A new user has registered on QuantumSentinel
and is awaiting your approval.

USER DETAILS
------------------------------
Name: {full_name}
Email: {user_email}

APPROVE:
{approve_url}

REJECT:
{reject_url}

Opening either link only displays a confirmation page.
The decision is applied after you explicitly confirm it.

Best regards,
QuantumSentinel Account Management System
"""

    html_body = f"""
    <!DOCTYPE html>
    <html>
    <body style="
        margin:0;
        padding:30px 15px;
        background-color:#f1f5f9;
        font-family:Arial,sans-serif;
    ">

        <div style="
            max-width:550px;
            margin:auto;
            background:#ffffff;
            border-radius:12px;
            overflow:hidden;
            border:1px solid #e2e8f0;
        ">

            <div style="
                background:#101827;
                padding:25px;
                text-align:center;
            ">
                <h2 style="
                    color:#ffffff;
                    margin:0;
                ">
                    QuantumSentinel
                </h2>

                <p style="
                    color:#93c5fd;
                    margin:8px 0 0;
                ">
                    AI-Powered Fraud Intelligence
                </p>
            </div>

            <div style="padding:30px;">

                <h2 style="color:#1e293b;">
                    New Account Registration
                </h2>

                <p style="color:#475569;line-height:1.6;">
                    Hello Administrator,
                    <br><br>
                    A new user has registered on QuantumSentinel
                    and is awaiting your approval.
                </p>

                <div style="
                    background:#f8fafc;
                    border:1px solid #e2e8f0;
                    border-radius:8px;
                    padding:18px;
                    margin:22px 0;
                ">

                    <p style="margin:5px 0;color:#334155;">
                        <strong>User Name:</strong> {safe_name}
                    </p>

                    <p style="
                        margin:12px 0 5px;
                        color:#334155;
                        overflow-wrap:anywhere;
                    ">
                        <strong>Email:</strong> {safe_email}
                    </p>

                </div>

                <p style="
                    color:#475569;
                    text-align:center;
                    margin:25px 0 18px;
                ">
                    Review this registration:
                </p>

                <table
                    role="presentation"
                    width="100%"
                    cellspacing="0"
                    cellpadding="0"
                >
                    <tr>
                        <td width="50%" align="center"
                            style="padding-right:6px;">

                            <a href="{safe_approve_url}"
                               style="
                                   display:block;
                                   background-color:#15803d;
                                   color:#ffffff;
                                   text-decoration:none;
                                   padding:14px 8px;
                                   border-radius:7px;
                                   font-weight:bold;
                                   text-align:center;
                               ">
                                ✓ APPROVE
                            </a>

                        </td>

                        <td width="50%" align="center"
                            style="padding-left:6px;">

                            <a href="{safe_reject_url}"
                               style="
                                   display:block;
                                   background-color:#dc2626;
                                   color:#ffffff;
                                   text-decoration:none;
                                   padding:14px 8px;
                                   border-radius:7px;
                                   font-weight:bold;
                                   text-align:center;
                               ">
                                ✕ REJECT
                            </a>

                        </td>
                    </tr>
                </table>

                <div style="
                    background:#eff6ff;
                    padding:14px;
                    border-radius:7px;
                    margin-top:25px;
                ">
                    <p style="
                        color:#1e40af;
                        font-size:13px;
                        line-height:1.6;
                        margin:0;
                    ">
                        <strong>Security notice:</strong>
                        Opening either button only displays
                        a confirmation page. Your decision
                        will be recorded only after you
                        explicitly confirm it.
                    </p>
                </div>

                <p style="
                    color:#64748b;
                    font-size:13px;
                    margin-top:25px;
                    line-height:1.6;
                ">
                    Best regards,<br>
                    QuantumSentinel Account Management System
                </p>

            </div>
        </div>

    </body>
    </html>
    """

    return send_email(
        ADMIN_EMAIL,
        subject,
        body,
        html_body
    )


# ==========================================
# USER APPROVAL / REJECTION EMAIL
# ==========================================

def send_user_decision_email(
    full_name,
    user_email,
    decision
):

    if decision == "approved":

        subject = "Your QuantumSentinel Account Has Been Approved"

        body = f"""
Dear {full_name},

We are pleased to inform you that your
QuantumSentinel registration has been approved.

Your account is now active. You can sign in and
start using our fraud detection platform.

Thank you for choosing QuantumSentinel.

Best regards,
QuantumSentinel Administration Team
"""

    else:

        subject = "Update Regarding Your QuantumSentinel Registration"

        body = f"""
Dear {full_name},

Thank you for your interest in QuantumSentinel
and for your patience while we reviewed your
registration.

Unfortunately, we are unable to proceed with
your account activation at this time.

We appreciate your understanding and encourage
you to try again in the future.

Best regards,
QuantumSentinel Administration Team
"""

    return send_email(
        user_email,
        subject,
        body
    )
