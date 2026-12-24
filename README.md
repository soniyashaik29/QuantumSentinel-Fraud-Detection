# QuantumSentinel – AI-Powered Fraud Detection System

**Detect. Analyze. Protect.**

## 🚀 Live Demo

**Try the deployed application:**

🔗 [QuantumSentinel – Live Demo](https://quantumsentinel-fraud-detection-frontend.onrender.com/)

**Backend API:**  
https://quantumsentinel-fraud-detection.onrender.com

**Swagger API Documentation:**  
https://quantumsentinel-fraud-detection.onrender.com/docs

**GitHub Repository:**  
https://github.com/soniyashaik29/QuantumSentinel-Fraud-Detection

---

## 📌 Project Overview

QuantumSentinel is an AI-powered fraud detection platform designed to identify potentially fraudulent financial transactions using multiple machine-learning and quantum-assisted models.

The platform combines traditional machine learning techniques with quantum-assisted learning approaches to provide intelligent transaction analysis.

It provides user authentication, administrator-controlled account approval, transaction dataset uploads, fraud analysis, historical records, and downloadable reports through an interactive dashboard.

Users can register, wait for administrator approval, log in, upload transaction datasets, analyze transactions, and view fraud detection results.

---

## ✨ Key Features

### 1. User Authentication

- User registration and login.
- Password confirmation during registration.
- JWT-based authentication.
- Secure password handling.
- User-specific dashboard access.
- Transaction history for individual users.
- Login restricted until administrator approval.

### 2. Admin Approval System

- New user registrations require administrator approval.
- Administrator receives an email notification for new registrations.
- Separate Approve and Reject links.
- Confirmation required before applying an approval decision.
- Secure, expiring, single-use approval tokens.
- Users receive email notifications about approval or rejection.
- Pending users cannot access the application.

### 3. Email Notification System

- Integrated Brevo Transactional Email API.
- Administrator registration notifications.
- User approval and rejection notifications.
- HTML-based email templates.
- Secure approval and rejection links.

### 4. Dataset Upload and Validation

- Upload transaction datasets for analysis.
- Validate uploaded transaction records.
- Display total rows, valid rows, and invalid rows.
- Preview invalid records.
- Maintain upload information.
- Store analysis history.

### 5. Multiple Fraud Detection Models

The platform incorporates four fraud detection approaches:

- Random Forest
- XGBoost
- Classical Restricted Boltzmann Machine (RBM)
- Quantum-Assisted Restricted Boltzmann Machine

The system compares predictions from multiple models to provide a combined fraud assessment.

### 6. Fraud Analysis Dashboard

- Interactive dashboard.
- Transaction statistics.
- Fraud and legitimate transaction classification.
- Model-wise prediction results.
- Fraud probability information.
- User-specific transaction history.
- Visual representation of fraud detection results.

### 7. Reports and Downloads

- Downloadable CSV reports.
- Downloadable JSON reports.
- Transaction-level prediction information.
- Model prediction details.
- Fraud probability information.

### 8. Admin Dashboard

- Administrator dashboard endpoints.
- User management endpoints.
- Recent activity endpoints.
- Administrator-only access restrictions.

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Dashboard Visualization | Chart.js |
| Backend | Python, FastAPI |
| Database | MongoDB Atlas |
| Authentication | JWT, Password Hashing |
| Machine Learning | Scikit-learn, XGBoost |
| Deep Learning | PyTorch |
| Quantum Computing | PennyLane |
| Data Processing | Pandas, NumPy |
| Email Service | Brevo Transactional API |
| API Testing | Swagger UI |
| Deployment | Render |
| Version Control | Git and GitHub |

---

## 🏗️ System Architecture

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
     RANDOM       XGBOOST    CLASSICAL
     FOREST                   RBM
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
         DASHBOARD         REPORTS
                          CSV / JSON

             BREVO EMAIL SERVICE
             Admin and User Emails
```

---

## 🤖 Machine Learning Models

QuantumSentinel uses multiple machine-learning approaches to analyze financial transaction patterns.

| Model | Purpose |
|---|---|
| Random Forest | Classification of fraudulent transactions |
| XGBoost | Gradient-boosted fraud classification |
| Classical RBM | Neural-network-based transaction analysis |
| Quantum-Assisted RBM | Quantum-assisted fraud classification |

The application combines model outcomes using a voting-based decision mechanism.

### Model Evaluation

The project includes model evaluation using classification metrics such as:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- PR-AUC

These metrics help evaluate the models' ability to identify fraudulent transactions, particularly when fraud cases are relatively rare.

---

## 📊 Dataset

The project uses a credit card transaction dataset containing the following features:

- `Time`
- `V1` to `V28`
- `Amount`
- `Class`

The dataset contains 30 input features and one target column.

### Target Classification

| Class | Meaning |
|---|---|
| 0 | Legitimate Transaction |
| 1 | Fraudulent Transaction |

Users can upload transaction datasets through the application for validation and analysis.

**Note:** Uploaded datasets must follow the expected feature structure supported by the backend.

---

## 🔌 Backend API Endpoints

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

**Note:** Some endpoints require JWT authentication and administrator privileges.

---

## 📁 Project Structure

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

*This represents the main project components. Additional model, configuration, and utility files may exist in the repository.*

---

## ⚙️ Installation and Setup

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

Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file inside the backend directory.

Add the following configuration:

```env
MONGO_URI=your_mongodb_connection_string
DATABASE_NAME=your_database_name
JWT_SECRET_KEY=your_secret_key

BREVO_API_KEY=your_brevo_api_key
SMTP_EMAIL=your_verified_sender_email
ADMIN_EMAIL=your_admin_email

EMAIL_APPROVAL_BASE_URL=https://quantumsentinel-fraud-detection.onrender.com
```

**Important Security Note:**

- Never upload `.env` files to GitHub.
- Never expose MongoDB credentials.
- Never share API keys or JWT secrets.
- Keep sensitive configuration in environment variables.

### 6. Start the Backend

From the backend directory, execute:

```bash
uvicorn app.main:app --reload --port 8001
```

Backend URL:

```text
http://127.0.0.1:8001
```

Swagger API Documentation:

```text
http://127.0.0.1:8001/docs
```

### 7. Run the Frontend

Open `frontend/index.html` in a browser or use a local development server to run the frontend.

---

## 🌐 Live Deployment

QuantumSentinel is deployed using Render.

| Component | Deployment URL |
|---|---|
| Frontend | https://quantumsentinel-fraud-detection-frontend.onrender.com/ |
| Backend | https://quantumsentinel-fraud-detection.onrender.com |
| Swagger Documentation | https://quantumsentinel-fraud-detection.onrender.com/docs |

**Live Application:**  
https://quantumsentinel-fraud-detection-frontend.onrender.com/

---

## 🧪 Testing and Validation

The following workflows have been implemented and tested during development:

- User registration and pending approval response.
- JWT-based authentication.
- Protected API access.
- Dataset validation using a 100-row test dataset.
- CSV report generation and download.
- JSON report generation and download.
- User dashboard data retrieval.
- Administrator-only endpoint access restrictions.
- Brevo email delivery integration into the registration workflow.

The complete administrator approval and user notification workflow should be verified end-to-end after deployment.

---

## 🔮 Future Enhancements

- Advanced fraud analytics and visualizations.
- Real-time transaction monitoring.
- Improved fraud detection accuracy.
- Additional quantum machine-learning experiments.
- Enhanced administrator controls.
- Detailed model performance comparison.
- Advanced fraud pattern identification.
- Additional reporting and export options.

---

## 🎯 Project Objective

The main objective of QuantumSentinel is to develop an intelligent, secure, and user-friendly fraud detection platform that combines classical machine learning and quantum-assisted learning to support financial transaction analysis.

By integrating multiple fraud detection models with a secure web application, QuantumSentinel aims to provide a comprehensive approach to identifying potentially fraudulent financial activities.

---

## 👩‍💻 Developer

**Soniya Shaik**  
B.Tech – Computer Science (AI & ML)

GitHub: [soniyashaik29](https://github.com/soniyashaik29)

Project Repository: [QuantumSentinel-Fraud-Detection](https://github.com/soniyashaik29/QuantumSentinel-Fraud-Detection)

---

**QuantumSentinel – Detect. Analyze. Protect.**
