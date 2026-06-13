# SafePulse Backend — API Gateway Documentation

This is the secure FastAPI Python backend for SafePulse, serving as the secure router for emergency alerts, PII encryption/decryption, rate-limiting, and dual notification relays.

---

## Technical Stack
- **FastAPI**: Asynchronous Python API framework.
- **SQLAlchemy / Supabase client**: Dual support for local SQLite/SQLAlchemy (mock mode) and direct Supabase Python client integration (production mode).
- **AES-256-GCM (cryptography)**: Symmetric authenticated PII encryption at rest.
- **FCM (firebase-admin)**: Free push notification dispatch.
- **Resend (httpx)**: Asynchronous email dispatch via Resend API.

---

## Directory Structure
```
backend/
├── main.py                 # App entrypoint & middleware
├── config.py               # Env var validation (Pydantic)
├── database.py             # SQLAlchemy Async Engine & Supabase client wrapper
├── dependencies.py         # Auth & IP rate limit checks
├── requirements.txt        # python packages
├── Dockerfile              # multi-stage builder
├── docker-compose.yml      # DB + app service compose
├── Procfile                # Heroku/Render command
├── models/                 # SQLAlchemy models (for mock/SQLite mode)
│   ├── auth.py             # FCM tokens
│   ├── user.py             # Users profiles
│   ├── contact.py          # Emergency Contacts
│   └── alert.py            # Scans & alert logs
├── routers/                # API routers
│   ├── auth.py             # login/signup proxy
│   ├── card.py             # public scans
│   ├── actions.py          # messages, coordinates
│   ├── dashboard.py        # telemetry stats
│   ├── contacts.py         # CRUD operations
│   └── qr.py               # QR sticker actions
└── services/               # Core utility services
    ├── encryption_service.py # AES-256-GCM encryption
    ├── masking_service.py  # Email & phone masking utilities
    ├── resend_service.py   # Resend email integrations & templates
    ├── fcm_service.py      # Firebase push notifications
    └── notification_service.py # Combined notifications pipeline
```

---

## Local Development Setup

### 1. Requirements
Ensure you have **Python 3.11+** installed.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the root directory (based on `.env.template`):
```env
PORT=8002
ENVIRONMENT=development
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/postgres
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
ENCRYPTION_KEY=bf51e9b97a8e5bed8da5e8277a5dbd1f9a2c8030287fd5e5cd9b63513fc7da53
RESEND_API_KEY=re_your_api_key
FIREBASE_CREDENTIALS_JSON=
```

### 4. Running the Server
```bash
python -m backend.main
```
The server will start at `http://localhost:8002`. You can inspect the interactive docs at `http://localhost:8002/docs`.

---

## Docker Compose Setup

Run both the PostgreSQL database and the FastAPI application containers together:
```bash
docker-compose -f docker-compose.yml up --build
```
This automatically maps the `schema.sql` template on startup to instantiate tables, indexes, and triggers.

---

## Production Security Notes

### 1. RLS Tables
Make sure to execute `schema.sql` in your Supabase SQL Editor to enable **Row Level Security** on all public tables. The backend connects directly to PostgreSQL using the service_role key to bypass RLS, while client-side access is locked down.

### 2. Encryption Key
Do not use the placeholder `ENCRYPTION_KEY`. Generate a fresh AES-256-GCM key using python:
```python
import os
print(os.urandom(32).hex())
```

---

## API Summary

- **GET /health**: Public, no limit. Services status.
- **POST /auth/signup**: Profile registration + unique QR generation.
- **POST /auth/login**: Fetch session credentials.
- **GET /card/{qr_unique_id}**: Public, 30/hour. Logs scan and retrieves masked guardian fields.
- **POST /actions/send-message**: Public, 3/hour. Dispatches email/push message.
- **POST /actions/request-callback**: Public, 3/hour. Request callback request.
- **POST /actions/send-location**: Public, 5/hour. Sends coordinates + Google Maps URL link.
- **GET /contacts/{id}/reveal**: Auth owner only. Decrypts and reveals real contact PII.
- **PUT /contacts/reorder/bulk**: Re-orders order index lists in one transaction.
