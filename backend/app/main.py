
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import router
from app.auth_routes import router as auth_router
from app.user_routes import router as user_router
from app.admin_routes import router as admin_router
from app.upload_routes import router as upload_router
from app.report_routes import router as report_router
from app.email_approval_routes import router as email_approval_router


app = FastAPI(
    title="Quantum-Fraud-Detection API",
    description="AI-powered credit card fraud detection.",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    router,
    prefix="/api",
    tags=["Fraud Detection"]
)

app.include_router(
    auth_router,
    prefix="/api/auth",
    tags=["Authentication"]
)

app.include_router(
    user_router,
    prefix="/api/users",
    tags=["User Dashboard"]
)

app.include_router(
    admin_router,
    prefix="/api/admin",
    tags=["Admin Dashboard"]
)

app.include_router(
    upload_router,
    prefix="/api/uploads",
    tags=["File Uploads"]
)

app.include_router(
    report_router,
    prefix="/api/reports",
    tags=["Reports"]
)

# Gmail-based account approval
app.include_router(
    email_approval_router,
    prefix="/api/email-approval",
    tags=["Email Approval"]
)


@app.get("/")
def home():
    return {
        "message": "Quantum-Fraud-Detection API is running!",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Quantum-Fraud-Detection"
    }
