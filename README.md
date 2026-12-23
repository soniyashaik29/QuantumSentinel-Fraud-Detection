# 🛡️ QuantumSentinel – AI-Powered Fraud Detection System

**An intelligent fraud detection platform that combines Machine Learning and Quantum-Assisted Machine Learning to identify suspicious financial transactions.**

<p align="center">
  <strong>Live Application:</strong>
  <a href="https://quantumsentinel-fraud-detection-frontend.onrender.com">QuantumSentinel</a>
</p>

---

## 🚀 Project Overview

QuantumSentinel is a web-based fraud detection and analysis platform designed to identify potentially fraudulent financial transactions using multiple machine learning models.

The system allows users to upload transaction datasets, analyze transactions using different models, view prediction results, monitor fraud statistics, and download analysis reports.

It combines traditional machine learning techniques with quantum-assisted machine learning to explore intelligent fraud detection approaches.

## ✨ Key Features

- **User Authentication:** Secure user registration and login.
- **Dataset Upload:** Upload transaction datasets for batch analysis.
- **Multiple ML Models:** Fraud detection using Random Forest and XGBoost.
- **Quantum-Assisted Detection:** Classical RBM and Quantum-Assisted RBM analysis.
- **Fraud Analytics Dashboard:** View transaction statistics and fraud detection results.
- **Transaction Management:** Search, filter, and review analyzed transactions.
- **Analysis History:** Maintain user-specific upload and analysis records.
- **Report Generation:** Download analysis reports in CSV and JSON formats.
- **Admin APIs:** Administrative dashboard and user-management endpoints.
- **Cloud Deployment:** Backend and frontend deployed using Render.

## 🧠 Machine Learning Models

| Model | Purpose |
|---|---|
| Random Forest | Traditional classification |
| XGBoost | Gradient boosting classification |
| Classical RBM | Restricted Boltzmann Machine |
| Quantum-Assisted RBM | Quantum-assisted machine learning |

The models analyze transaction features and generate predictions to help identify suspicious transactions.

## 🛠️ Technology Stack

### Frontend
- HTML5
- CSS3
- JavaScript
- Chart.js

### Backend
- Python
- FastAPI
- REST APIs
- Uvicorn

### Machine Learning & Quantum Computing
- NumPy
- Pandas
- Scikit-learn
- XGBoost
- PyTorch
- PennyLane
- Joblib

### Database & Authentication
- MongoDB Atlas
- PyMongo
- JWT Authentication
- Argon2 Password Hashing

### Deployment & Tools
- Git
- GitHub
- Render
- Swagger UI

## 🏗️ System Architecture

```text
              USER
                |
                v
       QUANTUMSENTINEL FRONTEND
          HTML / CSS / JS
                |
                v
          FASTAPI BACKEND
                |
       +--------+---------+
       |                  |
       v                  v
  AUTHENTICATION      DATA UPLOAD
       |                  |
       v                  v
  MONGODB ATLAS       DATA PROCESSING
                          |
                          v
                  FRAUD DETECTION
                          |
             +------------+------------+
             |            |            |
             v            v            v
         Random       XGBoost       RBM Models
         Forest                     Classical &
                                    Quantum-Assisted
             |            |            |
             +------------+------------+
                          |
                          v
                  PREDICTION RESULTS
                          |
                          v
                 ANALYTICS DASHBOARD
                          |
                          v
                  CSV / JSON REPORTS
```

## 📂 Project Structure

```text
QuantumSentinel-Fraud-Detection/
│
├── backend/
│   ├── app/
│   │   └── main.py
│   ├── auth/
│   ├── database/
│   ├── models/
│   ├── quantum/
│   ├── routes/
│   ├── services/
│   ├── requirements.txt
│   └── .python-version
│
├── frontend/
│   ├── index.html
│   ├── css/
│   └── js/
│       └── script.js
│
├── .gitignore
└── README.md
```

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

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file inside the backend folder.

```env
MONGO_URI=your_mongodb_connection_string
DATABASE_NAME=your_database_name
JWT_SECRET_KEY=your_secure_secret_key
```

Replace the placeholder values with your own configuration.

**Important:** Never upload your `.env` file or database credentials to GitHub.

### 6. Start the Backend

From the `backend` directory, run:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload
```

Backend URL:

```text
http://127.0.0.1:8002
```

### 7. Start the Frontend

Open another terminal:

```bash
cd frontend
python -m http.server 5500
```

Open:

```text
http://127.0.0.1:5500
```

## 🔗 API Documentation

FastAPI provides interactive API documentation through Swagger UI.

**Local API Documentation:**

http://127.0.0.1:8002/docs

**Live API Documentation:**

https://quantumsentinel-fraud-detection.onrender.com/docs

### Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend health check |
| POST | `/api/auth/register` | User registration |
| POST | `/api/auth/login` | User login |
| GET | `/api/users/me` | Get user profile |
| GET | `/api/users/dashboard` | User dashboard |
| GET | `/api/users/transactions` | User transactions |
| POST | `/api/uploads/validate` | Validate uploaded dataset |
| POST | `/api/uploads/analyze` | Analyze uploaded dataset |
| GET | `/api/admin/dashboard` | Admin dashboard |

Additional report endpoints provide CSV and JSON downloads.

## ☁️ Live Deployment

The application is deployed using Render.

| Component | Deployment |
|---|---|
| Frontend | [Open QuantumSentinel](https://quantumsentinel-fraud-detection-frontend.onrender.com) |
| Backend | [Open Backend](https://quantumsentinel-fraud-detection.onrender.com) |
| API Documentation | [Swagger UI](https://quantumsentinel-fraud-detection.onrender.com/docs) |
| Health Check | [Backend Health](https://quantumsentinel-fraud-detection.onrender.com/health) |

**Note:** Render free services may take some time to respond after periods of inactivity.

## 🎯 Project Objectives

- Develop an intelligent financial fraud detection platform.
- Compare traditional machine learning models with quantum-assisted approaches.
- Simplify large-scale transaction analysis through dataset uploads.
- Provide interactive fraud analytics and reporting.
- Explore the practical application of quantum computing concepts in financial security.

## 🔮 Future Enhancements

- Real-time transaction monitoring.
- Advanced anomaly detection.
- Improved model optimization and evaluation.
- Interactive fraud location visualization.
- Enhanced admin analytics.
- Scalable cloud infrastructure.

## 👩‍💻 Developed By

**Soniya Shaik**

B.Tech – Computer Science and Engineering (AI & ML)

Sri Venkateswara College of Engineering and Technology

GitHub: [soniyashaik29](https://github.com/soniyashaik29)

---

## 📜 License

This project is developed for educational and research purposes. Add an appropriate open-source license if you intend to distribute or reuse the source code.

---

<p align="center">
  <strong>QuantumSentinel – Making Financial Transactions Smarter and Safer with AI.</strong>
</p>
