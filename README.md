# 🛡️ AI-Powered Synthetic Identity Fraud Detection System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3.0-green.svg)](https://flask.palletsprojects.com/)
[![React](https://img.shields.io/badge/React-19.2.0-61DAFB.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An enterprise-grade AI-driven system for detecting synthetic identity fraud using machine learning-based anomaly detection, integrated with a tamper-resistant blockchain identity registry for secure and immutable identity verification.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Workflow](#-workflow)
- [Screenshots](#-screenshots)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Testing](#-testing)
- [Project Structure](#-project-structure)

---

## 🎯 Overview

Synthetic identity fraud is one of the fastest-growing financial crimes, costing billions annually. This system combines cutting-edge machine learning algorithms with blockchain technology to provide:

- **Real-time fraud detection** using ensemble ML models
- **Immutable identity registry** powered by blockchain
- **Explainable AI** with SHAP values for transparency
- **Behavioral pattern analysis** for anomaly detection
- **Secure API** with rate limiting and validation

**Use Cases:**
- Financial institutions for KYC verification
- E-commerce platforms for user authentication
- Government agencies for identity validation
- Insurance companies for claim verification

---

## ✨ Key Features

### 🤖 AI/ML Capabilities
- **Random Forest Classifier**: 100 estimators with balanced class weights
- **Multi-Layer Scoring System**: ML fraud detection + Identity profiling + Network propagation analysis
- **Feature Engineering**: Balance error detection, transaction ratio analysis, and behavioral patterns
- **Identity Profiling**: User behavior analysis based on transaction frequency, amount patterns, and velocity
- **Network Propagation**: Detects fraud risk through transaction network connections
- **Real-time Scoring**: Instant risk assessment (0-100 scale) with weighted ensemble

### 🔗 Blockchain Integration
- **Tamper-Resistant Registry**: Immutable identity records with linked blocks
- **SHA-256 Hashing**: Cryptographic security for data integrity
- **Chain Validation**: Automatic verification of blockchain integrity via `/validate-chain` endpoint
- **SQLite-Backed Blockchain**: Persistent storage with indexed queries for fast lookups
- **Audit Trail**: Complete history with timestamps and previous hash linking

### 🔒 Security Features
- **Input Validation**: Regex-based validation for email, phone, PAN, IP, device ID, and name
- **Input Sanitization**: HTML escaping, null byte removal, and length limiting
- **Data Hashing**: SHA-256 hashing for identity verification
- **SQL Injection Prevention**: Parameterized queries with SQLite
- **CORS Protection**: Configured for secure cross-origin requests
- **Duplicate Detection**: Identity hash checking to prevent duplicate registrations

### 📊 Analytics Dashboard
- **Real-time Monitoring**: Live fraud detection statistics
- **Risk Visualization**: Interactive charts and graphs
- **Blockchain Explorer**: View and verify blockchain records
- **Historical Analysis**: Trend analysis and reporting

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  Dashboard   │  │  Registration│  │  BlockChain  │         │
│  │   (React)    │  │    Form      │  │   Validation    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────────────┬────────────────────────────────────┘
                             │ REST API (JSON)
┌────────────────────────────┴────────────────────────────────────┐
│                      Backend Layer (Flask)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ API Routes   │  │  Security    │  │  Validation  │         │
│  │  /register   │  │ Rate Limiter │  │   Pydantic   │         │
│  │  /verify     │  │   Hashing    │  │   Schemas    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
┌───────▼────────┐  ┌────────▼────────┐  ┌───────▼────────┐
│   ML Engine    │  │   Blockchain    │  │   Database     │
│                │  │                 │  │                │
│ • Random Forest│  │ • Block Chain   │  │ • SQLite       │
│ • Isolation    │  │ • SHA-256 Hash  │  │ • Identity DB  │
│   Forest       │  │ • Validation    │  │ • Registry     │
│ • SHAP Values  │  │ • Merkle Tree   │  │ • Audit Logs   │
│ • Risk Scoring │  │                 │  │                │
└────────────────┘  └─────────────────┘  └────────────────┘
```

**Architecture Highlights:**
- **Microservices Design**: Modular components for scalability
- **RESTful API**: Stateless communication between layers
- **Data Persistence**: SQLite for development, scalable to PostgreSQL
- **Blockchain Layer**: Independent verification system
- **ML Pipeline**: Preprocessing → Feature Engineering → Prediction → Explanation

---

## 🔄 Workflow

### Identity Registration & Verification Flow

```
┌─────────────┐
│   User      │
│  Submits    │
│  Identity   │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  1. Input Validation & Sanitization     │
│     • Name (letters/spaces, 2-100 chars)│
│     • PAN (10 alphanumeric)             │
│     • Phone (10-15 digits)              │
│     • Email format validation           │
│     • Device ID & IP validation         │
│     • HTML escaping & sanitization      │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  2. Identity Hash Generation            │
│     • SHA-256 hash from name+PAN+phone  │
│     • Duplicate identity check          │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  3. ML Transaction Fraud Score          │
│     • Feature engineering:              │
│       - Balance error calculation       │
│       - Transaction ratio analysis      │
│       - One-hot encode transaction type │
│     • Random Forest prediction (0-1)    │
│     • Generate ML explanation           │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  4. Identity Behavior Score             │
│     • Lookup user in identity profiles  │
│     • Analyze transaction frequency     │
│     • Check average amount patterns     │
│     • Evaluate transaction velocity     │
│     • Return identity score (0-1)       │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  5. Network Propagation Score           │
│     • Check sender's fraud history      │
│     • Analyze recipient risk profile    │
│     • Evaluate network connections      │
│     • Return propagation score (0-1)    │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  6. Final Risk Calculation              │
│     • Weighted ensemble:                │
│       - ML score × 0.5                  │
│       - Identity score × 0.3            │
│       - Propagation score × 0.2         │
│     • Assign risk level (Low/Medium/    │
│       High/Critical)                    │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  7. Blockchain Registration             │
│     • Create new block with index       │
│     • Link to previous block hash       │
│     • Store in SQLite database          │
│     • Update blockchain chain           │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│  8. Logging & Response                  │
│     • Log fraud attempts (score ≥ 30%)  │
│     • Log successful registration       │
│     • Return comprehensive response:    │
│       - Identity hash                   │
│       - Risk level & fraud score        │
│       - Individual score breakdown      │
│       - ML explanation                  │
│       - Block index & timestamp         │
└─────────────────────────────────────────┘
```

**Decision Logic:**
- **Risk Score 0-29**: ✅ Low Risk - Auto-approve
- **Risk Score 30-59**: ⚠️ Medium Risk - Manual review
- **Risk Score 60-79**: 🚨 High Risk - Flag for investigation
- **Risk Score 80-100**: 🔴 Critical Risk - Reject/Block

---

## 📸 Screenshots

### Input Form - Identity Registration
![Identity Registration Form](./screenshots/input 1.png)
*User-friendly interface for submitting identity information with real-time validation*

### Input Form - Transaction Details
![Transaction Input](./screenshots/input 2.png)
*Capture transaction patterns and behavioral data for comprehensive analysis*

### Fraud Detection Results
![Fraud Detection Output](./screenshots/Result.png)
*Detailed risk assessment with SHAP explainability and blockchain verification*

### Analytics Dashboard & Blockchain Explorer
![Dashboard and Blockchain](./screenshots/dashboard final.png)
*Real-time monitoring and statistics*

---

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|------------|---------|
| **Python 3.8+** | Core programming language |
| **Flask 2.3.0** | Web framework & REST API |
| **Scikit-learn 1.3.0** | Machine learning models |
| **SHAP 0.42.0** | Model explainability |
| **Pandas 2.0.0** | Data manipulation |
| **NumPy 1.24.0** | Numerical computing |
| **Pydantic 2.5.0** | Data validation |
| **SQLite** | Database (dev environment) |
| **Pytest** | Testing framework |

### Frontend
| Technology | Purpose |
|------------|---------|
| **React 19.2.0** | UI framework |
| **Vite 7.3.1** | Build tool & dev server |
| **Axios** | HTTP client |
| **React Router** | Navigation |
| **CSS3** | Styling |

### DevOps & Tools
- **Git** - Version control
- **ESLint** - Code linting
- **Pytest** - Unit & integration testing
- **Logging** - Application monitoring

---

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- Node.js 16+ and npm
- Git

### Backend Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/AI-Fraud-Detection-System.git
cd AI-Fraud-Detection-System

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python verify_database.py

# Train ML models (if needed)
python training/train_model.py

# Run backend server
cd backend
python app.py
```

Backend will run on `http://localhost:5000`

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will run on `http://localhost:5173`

---

## 💻 Usage

### 1. Register a New Identity

**API Endpoint:**
```bash
POST http://localhost:5000/register
```

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john.doe@example.com",
  "phone": "1234567890",
  "pan": "ABCDE1234F",
  "device_id": "device-12345-abc",
  "ip_address": "192.168.1.100",
  "user_id": "JOHNDOE",
  "transaction_type": "TRANSFER",
  "amount": 5000.00,
  "oldbalanceOrg": 10000.00,
  "newbalanceOrig": 5000.00,
  "recipient_id": "MERCHANT123"
}
```

**Response:**
```json
{
  "message": "Identity registered successfully",
  "identity_hash": "a3f5e8d9c2b1f4a7e6d8c9b2a1f3e5d7",
  "risk_level": "Low",
  "fraud_score": 25.5,
  "ml_fraud_probability": 15.2,
  "identity_score": 35.0,
  "propagation_score": 20.0,
  "ml_explanation": [
    "High-risk transaction type: TRANSFER",
    "Transaction amount is large relative to available balance"
  ],
  "block_index": 42,
  "timestamp": "2024-03-21T14:30:00"
}
```

### 2. Validate Blockchain

```bash
GET http://localhost:5000/validate-chain
```

**Response:**
```json
{
  "valid": true,
  "message": "Blockchain integrity verified",
  "chain_length": 42
}
```

### 3. Get All Identities

```bash
GET http://localhost:5000/identities
```

**Response:**
```json
{
  "identities": [...],
  "risk_distribution": {
    "Low": 25,
    "Medium": 10,
    "High": 5,
    "Critical": 2
  },
  "total_count": 42
}
```

### 4. Access Dashboard

Navigate to `http://localhost:5173` in your browser to access the full dashboard interface with:
- Real-time statistics
- Risk distribution charts
- Recent activity monitoring
- Blockchain validation status

---

## 📚 API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Register new identity with fraud analysis |
| GET | `/validate-chain` | Validate blockchain integrity |
| GET | `/identities` | Get all identities with risk statistics |

### CORS Configuration
- **Development**: All origins allowed (`*`)
- **Production**: Configure specific origins in `app.py`

### Error Codes
- `200` - Success
- `400` - Bad Request (validation error)
- `404` - Not Found
- `429` - Too Many Requests
- `500` - Internal Server Error

---

## 🧪 Testing

### Run All Tests

```bash
# Backend tests
pytest backend/tests/ -v --cov=backend

# Specific test files
pytest backend/tests/test_api.py
pytest backend/tests/test_validation.py
pytest backend/tests/test_database.py
```

### Test Coverage
- Unit tests for all core modules
- Integration tests for API endpoints
- Validation tests for input schemas
- Blockchain integrity tests

---

## 📁 Project Structure

```
project/
├── backend/
│   ├── blockchain/          # Blockchain implementation
│   │   ├── block.py
│   │   └── registry.py
│   ├── config/              # Configuration files
│   ├── database/            # Database management
│   │   └── db_manager.py
│   ├── models/              # ML models
│   │   ├── fraud_model.py
│   │   └── train_model.py
│   ├── routes/              # API routes
│   │   └── auth_routes.py
│   ├── security/            # Security utilities
│   │   ├── hashing.py
│   │   ├── rate_limiter.py
│   │   └── validation.py
│   ├── services/            # Business logic
│   │   ├── identity_service.py
│   │   └── risk_engine.py
│   ├── tests/               # Test suite
│   └── app.py               # Main application
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API services
│   │   └── utils/           # Utility functions
│   └── package.json
├── models/                  # Trained ML models
│   ├── fraud_model.pkl
│   └── feature_names.pkl
├── data/                    # Data files
├── training/                # Model training scripts
├── requirements.txt         # Python dependencies
└── README.md
```

---

## 📊 Project Stats

- **Lines of Code**: 2500+
- **ML Model**: Random Forest with 100 estimators
- **Training Dataset**: PaySim synthetic financial dataset
- **Model Features**: 10 engineered features (balance error, transaction ratio, type encoding)
- **Scoring System**: 3-layer weighted ensemble (ML 50%, Identity 30%, Propagation 20%)
- **Database**: SQLite with 6 indexed columns for fast queries
- **Blockchain Validation**: 100% integrity with SHA-256 hashing

---

## 🔮 Future Enhancements

- [ ] Integration with external KYC APIs
- [ ] Multi-language support
- [ ] Mobile application (React Native)
- [ ] Advanced analytics with ML insights
- [ ] Distributed blockchain network
- [ ] Real-time alerting system
- [ ] Export reports (PDF/CSV)
- [ ] Role-based access control (RBAC)

---

