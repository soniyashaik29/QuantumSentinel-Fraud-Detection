# QuantumSentinel – AI-Powered Fraud Detection System

**Detect. Analyze. Protect.**

🚀 Live Demo

Try the deployed application:

🔗 QuantumSentinel – Live Demo

Backend API:
https://quantumsentinel-fraud-detection.onrender.com

Swagger API Documentation:
https://quantumsentinel-fraud-detection.onrender.com/docs

GitHub Repository:
QuantumSentinel-Fraud-Detection

QuantumSentinel is an AI-powered fraud detection platform designed to identify potentially fraudulent financial transactions using multiple machine-learning and quantum-assisted models.

The platform provides user authentication, administrator-controlled account approval, transaction dataset uploads, fraud analysis, historical records, and downloadable reports through an interactive dashboard.


---

## Project Overview

QuantumSentinel aims to make financial fraud detection more accessible through an integrated platform that combines traditional machine learning with quantum-assisted machine-learning techniques.

Users can register, wait for administrator approval, log in, upload transaction datasets, analyze transactions, and view fraud detection results.

## Key Features

### 1. User Authentication
- User registration and login.
- Password confirmation during registration.
- Secure authentication using JWT.
- User-specific access to dashboard and transaction history.
- Accounts remain pending until administrator approval.

### 2. Admin Approval System
- New registrations require administrator approval.
- Admin receives an email notification for new registrations.
- Separate Approve and Reject links.
- Confirmation required before applying an approval decision.
- Approval links use secure, expiring, single-use tokens.
- Users receive email notifications about approval or rejection.
- Login is restricted until account approval.

### 3. Email Notification System
- Integrated Brevo Transactional Email API.
- Administrator registration notifications.
- User approval and rejection notifications.
- HTML-based email templates with approval actions.

### 4. Dataset Upload and Validation
- Upload transaction datasets for analysis.
- Validate uploaded transaction records.
- Display total rows, valid rows, and invalid rows.
- Preview invalid records.
- Maintain upload information and analysis history.

### 5. Multiple Fraud Detection Models

The project incorporates multiple approaches:

- Random Forest
- XGBoost
- Classical Restricted Boltzmann Machine (RBM)
- Quantum-Assisted Restricted Boltzmann Machine

The system compares model predictions to provide a combined fraud assessment.

### 6. Fraud Analysis Dashboard
- Interactive dashboard.
- Transaction and fraud statistics.
- Model-wise prediction results.
- Fraud and legitimate transaction classification.
- User-specific transaction history.

### 7. Reports
- Downloadable CSV reports.
- Downloadable JSON reports.
- Transaction-level prediction information.
- Fraud probability and model prediction details.

### 8. Admin Dashboard
- Administrator dashboard endpoints.
- User management endpoints.
- Recent activity endpoints.
- Administrator-only access restrictions.

---

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Dashboard Visualization | Chart.js |
| Backend | Python, FastAPI |
| Database | MongoDB Atlas |
| Authentication | JWT, password hashing |
| Machine Learning | Scikit-learn, XGBoost |
| Deep Learning | PyTorch |
| Quantum Computing | PennyLane |
| Data Processing | Pandas, NumPy |
| Email Service | Brevo Transactional API |
| API Testing | Swagger UI |
| Deployment | Render |
| Version Control | Git and GitHub |

---

## System Architecture

```text
                 USER
                  |
                  v
          QUANTUMSENTINEL
             FRONTEND
          HTML / CSS / JS
                  |
                  v
           FASTAPI BACKEND
                  |
       +----------+----------+
       |          |          |
       v          v          v
    AUTH       UPLOAD      ADMIN
   MODULE      MODULE      MODULE
       |          |          |
       +----------+----------+
                  |
                  v
          MONGODB ATLAS
                  |
                  v
          FRAUD DETECTION
              ENGINE
                  |
       +----------+----------+
       |          |          |
       v          v          v
      RF       XGBOOST      RBM
                             |
                             v
                     QUANTUM RBM
                  |
                  v
          ANALYSIS RESULTS
                  |
          +-------+-------+
          |               |
          v               v
       DASHBOARD       REPORTS
                       CSV / JSON

       BREVO EMAIL SERVICE
       Admin and User Emails
```

## Machine Learning Models

The system uses multiple models to analyze transaction patterns.

| Model | Purpose |
|---|---|
| Random Forest | Classification of fraudulent transactions |
| XGBoost | Gradient-boosted fraud classification |
| Classical RBM | Neural-network-based transaction analysis |
| Quantum-Assisted RBM | Quantum-assisted fraud classification |

The application combines model outcomes using a voting-based decision mechanism.

## Dataset

The project uses a credit card transaction dataset containing:

- `Time`
- `V1` to `V28`
- `Amount`
- `Class`

The dataset contains 30 input features and one target column.

The `Class` column represents the transaction label:
- `0` – Legitimate transaction
- `1` – Fraudulent transaction

Users can upload their transaction datasets through the application for validation and analysis.

**Note:** Uploaded datasets must follow the expected feature structure supported by the backend.

---

## Backend API Endpoints

The backend exposes REST API endpoints through FastAPI.

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Check backend health |
| `/api/auth/register` | POST | Register a new user |
| `/api/auth/login` | POST | Authenticate a user |
| `/api/users/me` | GET | Retrieve logged-in user details |
| `/api/users/dashboard` | GET | User dashboard information |
| `/api/users/transactions` | GET | User transaction history |
| `/api/predict` | POST | Predict transaction fraud |
| `/api/transactions` | GET | Retrieve transaction records |
| `/api/uploads/validate` | POST | Validate uploaded datasets |
| `/api/uploads/analyze` | POST | Analyze uploaded datasets |
| `/api/reports/{upload_id}/csv` | GET | Download CSV report |
| `/api/reports/{upload_id}/json` | GET | Download JSON report |
| `/api/admin/dashboard` | GET | Admin dashboard |
| `/api/admin/users` | GET | Admin user management |
| `/api/admin/recent-activity` | GET | Recent system activity |
| `/api/email-approval/{token}` | GET | Open account approval confirmation |
| `/api/email-approval/confirm` | POST | Confirm approval or rejection |

Some endpoints require JWT authentication and administrator privileges.

## Project Structure

```text
QuantumSentinel_Fraud_Detection/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── auth_routes.py
│   │   ├── user_routes.py
│   │   ├── admin_routes.py
│   │   ├── upload_routes.py
│   │   ├── report_routes.py
│   │   ├── email_approval_routes.py
│   │   └── email_service.py
│   │
│   ├── database/
│   │   └── connection.py
│   │
│   ├── .env
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── dataset/
│   └── test_transactions.csv
│
├── models/
│
├── README.md
└── .gitignore
```

*The structure above represents the main project components; additional model, configuration, and utility files may exist in the repository.*

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/soniyashaik29/QuantumSentinel-Fraud-Detection.git
```

### 2. Navigate to the Project

```bash
cd QuantumSentinel-Fraud-Detection
```

### 3. Create a Virtual Environment

```bash
cd backend
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file inside the backend directory.

```env
MONGO_URI=your_mongodb_connection_string
DATABASE_NAME=your_database_name
JWT_SECRET_KEY=your_secret_key

BREVO_API_KEY=your_brevo_api_key
SMTP_EMAIL=your_verified_sender_email
ADMIN_EMAIL=your_admin_email

EMAIL_APPROVAL_BASE_URL=https://quantumsentinel-fraud-detection.onrender.com
```

**Important:** Never upload `.env`, database credentials, API keys, or secret tokens to GitHub.

### 6. Start the Backend

From the backend directory:

```bash
uvicorn app.main:app --reload --port 8001
```

Backend:

```text
http://127.0.0.1:8001
```

Swagger API documentation:

```text
http://127.0.0.1:8001/docs
```

### 7. Run the Frontend

Open `frontend/index.html` in a browser or serve the frontend using a local development server.

---

## Live Deployment

**Frontend:**  
https://quantumsentinel-fraud-detection-frontend.onrender.com

**Backend:**  
https://quantumsentinel-fraud-detection.onrender.com

**API Documentation:**  
https://quantumsentinel-fraud-detection.onrender.com/docs

The application is deployed using Render, with MongoDB Atlas for database storage and Brevo for transactional email delivery.

---

## Testing and Validation

The following workflows have been implemented and tested during development:

- User registration and pending approval response.
- JWT-based authentication.
- Protected API access.
- Dataset validation using a 100-row test dataset.
- CSV report generation and download.
- JSON report generation and download.
- User dashboard data retrieval.
- Admin-only endpoint access restrictions.
- Integration of Brevo email delivery into the registration workflow.

The complete administrator email approval and user notification workflow should be verified end-to-end after deployment.

---

## Future Enhancements

- Advanced fraud analytics and visualizations.
- Improved fraud detection accuracy.
- Real-time transaction monitoring.
- More quantum machine-learning experiments.
- Enhanced administrator controls.
- Detailed model performance comparison.
- Additional reporting and export options.

---

## Project Objective

The main objective of QuantumSentinel is to develop an intelligent, secure, and user-friendly fraud detection platform that combines classical machine learning and quantum-assisted learning to support financial transaction analysis.

## Developer

**Soniya Shaik**  
B.Tech – Computer Science (AI & ML)

GitHub: https://github.com/soniyashaik29

---

**QuantumSentinel – Detect. Analyze. Protect.**
