# SafePulse — Secure Emergency Contact System

SafePulse is a privacy-first emergency contact card gateway. It lets strangers reach your guardians during an emergency — without ever seeing their real phone number or email address. The stranger scans a QR card, sends a message or shares a location, and SafePulse relays it to the right people through an encrypted, anonymised pipeline.

---

## Table of Contents

1. [How It Works](#how-it-works)
2. [Architecture Overview](#architecture-overview)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Security Model](#security-model)
6. [API Reference](#api-reference)
7. [Frontend Screens](#frontend-screens)
8. [Database Schema](#database-schema)
9. [Quick Start — Local Development](#quick-start--local-development)
10. [Environment Variables](#environment-variables)
11. [Production Setup (Supabase)](#production-setup-supabase)
12. [Docker Deployment](#docker-deployment)
13. [Running Tests](#running-tests)

---

## How It Works

1. A **guardian** signs up, adds up to 5 emergency contacts, and prints or shares their SafePulse QR card.
2. A **stranger** who finds them in an emergency scans the QR code in any camera app — no account required.
3. The stranger sees a masked contact card (`h****@gmail.com`, `+1 ***-***-1234`) and can:
   - Send a free-text message
   - Request a callback by sharing their own phone number
   - Share their GPS location
4. SafePulse encrypts the action log, sends an email alert and a push notification to every emergency contact, and logs the event for the guardian to review later.

At no point does the stranger see any real PII. All contact details are stored AES-256-GCM encrypted at rest.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────┐
│  Expo / React Native (iOS · Android · Web)       │
│  Expo Router  ·  Zustand  ·  Supabase JS         │
└────────────────────┬────────────────────────────┘
                     │ HTTPS / REST
┌────────────────────▼────────────────────────────┐
│  FastAPI  (Python 3.11+)                         │
│  Auth · Card · Actions · Dashboard               │
│  Contacts · Profile · QR · Notifications         │
├──────────────────────────────────────────────────┤
│  Services                                        │
│  AES-256-GCM Encryption  ·  Email (Resend)       │
│  Push Notifications (FCM)  ·  Masking            │
├──────────────────────────────────────────────────┤
│  Database                                        │
│  Development: SQLite (aiosqlite)                 │
│  Production:  Supabase PostgreSQL + RLS          │
└──────────────────────────────────────────────────┘
```

---

## Tech Stack

### Frontend

| Layer | Technology |
|---|---|
| Framework | Expo 51 / React Native 0.74 |
| Language | TypeScript 5.3 |
| Routing | Expo Router 3.5 (file-based) |
| State | Zustand 4.5 |
| Auth client | Supabase JS 2.43 |
| Secure storage | expo-secure-store |
| QR rendering | react-native-qrcode-svg |
| Icons | Lucide React Native |
| Styling | Tailwind CSS (NativeWind) |

### Backend

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.110+ |
| Server | Uvicorn 0.28+ |
| ORM | SQLAlchemy 2.0 (async) |
| DB drivers | asyncpg (Postgres), aiosqlite (SQLite) |
| Validation | Pydantic 2.6+ |
| Encryption | cryptography 42 (AES-256-GCM) |
| Email | Resend API (httpx) |
| Push | Firebase Admin SDK 6.4 |
| Testing | pytest + pytest-asyncio |

### Infrastructure

| Concern | Technology |
|---|---|
| Local database | SQLite (auto-created) |
| Production database | Supabase PostgreSQL |
| Row-level security | Supabase RLS policies |
| Containerisation | Docker + docker-compose |
| PaaS deploy | Render / Heroku (Procfile included) |

---

## Project Structure

```
Safepulse/
├── app/                        # Expo Router screens
│   ├── index.tsx               # Root (redirects to login or dashboard)
│   ├── +not-found.tsx          # 404 handler
│   ├── (auth)/                 # Unauthenticated routes
│   │   ├── login.tsx
│   │   └── signup.tsx
│   ├── (app)/                  # Protected routes (tab shell)
│   │   ├── index.tsx           # Dashboard
│   │   ├── alerts.tsx          # Alert history
│   │   ├── contacts.tsx        # Emergency contacts
│   │   ├── profile.tsx         # Profile settings
│   │   ├── qr.tsx              # QR management
│   │   └── settings.tsx        # App settings
│   └── card/
│       └── [id].tsx            # Public QR scan view (no auth required)
│
├── components/
│   ├── ui/                     # Reusable primitives (Button, Input, Card…)
│   ├── navigation/             # AdaptiveShell, BottomNav, SidebarNav
│   └── dashboard/              # AlertFeedItem
│
├── constants/                  # endpoints.ts, colors.ts, typography.ts…
├── hooks/                      # useResponsive
├── stores/                     # authStore.ts, uiStore.ts (Zustand)
├── lib/                        # api.ts (HTTP client), supabase.ts
├── utils/                      # masking.ts
│
├── backend/
│   ├── main.py                 # FastAPI app, CORS, startup hooks
│   ├── config.py               # Pydantic settings (reads .env)
│   ├── database.py             # Dual SQLite / Supabase engine
│   ├── dependencies.py         # Auth guard, rate limiter
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── Procfile
│   ├── models/                 # SQLAlchemy ORM
│   │   ├── user.py
│   │   ├── contact.py
│   │   ├── alert.py
│   │   └── auth.py             # FCM token model
│   ├── routers/
│   │   ├── auth.py             # /auth/*
│   │   ├── card.py             # /card/{id}
│   │   ├── actions.py          # /actions/*
│   │   ├── dashboard.py        # /dashboard/*
│   │   ├── contacts.py         # /contacts/*
│   │   ├── profile.py          # /profile/*
│   │   ├── qr.py               # /qr/*
│   │   └── notifications.py    # /notifications/*
│   ├── services/
│   │   ├── encryption_service.py
│   │   ├── masking_service.py
│   │   ├── resend_service.py
│   │   ├── fcm_service.py
│   │   └── notification_service.py
│   └── tests/
│       ├── test_api_endpoints.py
│       ├── test_encryption.py
│       └── test_masking.py
│
├── schema.sql                  # PostgreSQL schema (RLS, triggers, indexes)
├── .env.template               # Env variable template
├── app.json                    # Expo app metadata
├── package.json
└── tailwind.config.js
```

---

## Security Model

### PII Encryption at Rest

Every emergency contact's email and phone number is encrypted with **AES-256-GCM** before being written to the database.

- A 12-byte cryptographically random nonce is generated per encryption call.
- The nonce is prepended to the ciphertext and the whole value is base64-encoded.
- Decryption is only performed server-side on an authenticated `/reveal` endpoint call.

### Display Masking

The frontend and the public card endpoint only ever receive masked values:
- Email: `h****@gmail.com`
- Phone: `+1 ***-***-1234`

Raw values never leave the backend except over an authenticated, audited reveal call.

### Rate Limiting

Public endpoints are protected by an IP-based rate limiter to prevent abuse:

| Endpoint | Limit |
|---|---|
| `GET /card/{id}` | 30 requests / hour / IP |
| `POST /actions/send-message` | 3 requests / hour / IP |
| `POST /actions/request-callback` | 3 requests / hour / IP |
| `POST /actions/send-location` | 5 requests / hour / IP |

### Email Privacy

All alert emails are sent **from** `noreply@safepulse.app` and have `reply_to` set to the same address. Replying to an alert email does not leak the guardian's real address.

### Row-Level Security

In production, every Supabase table has RLS policies enabled. Users can only read and write their own rows; service-role operations bypass RLS only for the backend.

---

## API Reference

All endpoints are served at `http://localhost:8002` in development. Interactive docs are available at `/docs` (Swagger UI) and `/redoc`.

### Auth — `/auth`

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/auth/signup` | — | Register with email, password, name, blood group, medical notes |
| POST | `/auth/login` | — | Login, returns JWT token |
| GET | `/auth/me` | Required | Get current user profile |
| POST | `/auth/change-password` | Required | Change password |

### Card — `/card`

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/card/{unique_id}` | — | Fetch masked emergency card (rate-limited, logs scan alert) |

### Actions — `/actions`

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/actions/send-message` | — | Send a text message to all emergency contacts |
| POST | `/actions/request-callback` | — | Request a callback; share your phone number |
| POST | `/actions/send-location` | — | Share GPS coordinates (generates Google Maps link) |

All action endpoints require the guardian's `qr_unique_id` in the request body.

### Dashboard — `/dashboard`

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/dashboard/stats` | Required | Alert counts by type and unread count |
| GET | `/dashboard/alerts` | Required | Paginated alert feed (filterable by type) |
| POST | `/dashboard/alerts/mark-read` | Required | Mark alerts read (by ID list or all) |

### Contacts — `/contacts`

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/contacts` | Required | List contacts (masked) |
| POST | `/contacts` | Required | Create contact (encrypted, max 5) |
| PUT | `/contacts/{id}` | Required | Update contact |
| PUT | `/contacts/reorder/bulk` | Required | Reorder contacts |
| GET | `/contacts/{id}/reveal` | Required | Decrypt and reveal real email/phone |
| DELETE | `/contacts/{id}` | Required | Delete contact |

### Profile — `/profile`

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/profile` | Required | Get profile |
| PUT | `/profile` | Required | Update name, blood group, medical notes |
| POST | `/profile/photo` | Required | Upload profile photo |
| DELETE | `/profile/account` | Required | Delete account (cascades) |

### QR — `/qr`

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/qr` | Required | Get QR details and scan URL |
| POST | `/qr/regenerate` | Required | Generate new QR ID (invalidates old) |

### Notifications — `/notifications`

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/notifications/register-token` | Required | Register FCM device token |

### Health

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Returns status of database, Resend, and FCM services |

---

## Frontend Screens

### Public

| Screen | Route | Description |
|---|---|---|
| Splash | `/` | Redirects to login or dashboard based on auth state |
| Emergency Card | `/card/[id]` | Public view shown when a QR code is scanned |
| 404 | `*` | Not-found fallback |

### Auth Group

| Screen | Route | Description |
|---|---|---|
| Login | `/(auth)/login` | Email / password login |
| Sign Up | `/(auth)/signup` | Registration with medical details |

### App Group (requires authentication)

| Screen | Route | Description |
|---|---|---|
| Dashboard | `/(app)/` | QR code, stats (scans / messages / callbacks / locations), recent alerts |
| Alerts | `/(app)/alerts` | Full alert history with type filter tabs |
| Contacts | `/(app)/contacts` | Manage up to 5 emergency contacts |
| Profile | `/(app)/profile` | Edit medical info, photo upload, delete account |
| QR | `/(app)/qr` | View, share, download, regenerate QR |
| Settings | `/(app)/settings` | Notification preferences, account info |

The layout adapts automatically: a **bottom tab bar** on mobile and a **sidebar** on wider screens via `AdaptiveShell`.

---

## Database Schema

### Tables

| Table | Purpose |
|---|---|
| `users` | Guardian profiles: name, blood group, medical notes, QR ID, photo URL |
| `emergency_contacts` | Up to 5 contacts per user; email and phone stored AES-256-GCM encrypted |
| `alerts` | Immutable log of every scan, message, callback, and location event |
| `fcm_tokens` | Firebase device tokens for push notifications (unique per user+token) |

### Key Design Decisions

- All primary keys are UUIDs generated server-side (compatible with both SQLite and PostgreSQL).
- `updated_at` timestamps are maintained by a PostgreSQL trigger (`set_updated_at`).
- Indexes on `users.qr_unique_id` (public lookup hot path), `alerts.user_id`, and `alerts.created_at`.
- RLS is enabled on every table; the backend uses the `service_role` key to bypass policies where needed.

---

## Quick Start — Local Development

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- Git

### 1. Clone and configure

```bash
git clone https://github.com/your-org/safepulse.git
cd safepulse
cp .env.template .env
```

Edit `.env` and set at minimum:

```env
ENCRYPTION_KEY=<64-char hex string>   # see note below
EXPO_PUBLIC_API_URL=http://localhost:8002
PORT=8002
```

To generate a secure encryption key:

```python
python -c "import secrets; print(secrets.token_hex(32))"
```

### 2. Start the backend

```powershell
pip install -r backend/requirements.txt
python -m backend.main
```

The server starts at `http://localhost:8002`. Swagger UI is at `http://localhost:8002/docs`.

In local mode (no real Supabase credentials) the backend automatically creates a SQLite database at `safepulse.db` and seeds it with a demo user.

### 3. Start the frontend

```bash
npm install
npm run web
```

The app opens at `http://localhost:8081`.

---

## Environment Variables

Full reference for `.env` (copy from `.env.template`):

```env
# === Server ===
PORT=8002
ENVIRONMENT=development
APP_URL=http://localhost:8081

# === Frontend ===
EXPO_PUBLIC_API_URL=http://localhost:8002

# === Database ===
# Leave as-is for local SQLite mode. Replace with real URL for Supabase.
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/postgres

# === Supabase (production) ===
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# === Security ===
# 64-char hex string (32 bytes) — required
ENCRYPTION_KEY=your-64-char-hex-key

# === Email (optional — demo mode if blank) ===
RESEND_API_KEY=re_xxxxxxxxxxxx
RESEND_FROM_EMAIL=noreply@safepulse.app
RESEND_FROM_NAME=SafePulse Emergency

# === Push Notifications (optional — demo mode if blank) ===
FIREBASE_CREDENTIALS_JSON={"type":"service_account",...}
```

The backend detects **mock mode** when `SUPABASE_URL` contains `your-project` or `localhost`. In this mode it uses SQLite and skips Supabase auth, which is safe for local development.

---

## Production Setup (Supabase)

1. Create a project at [supabase.com](https://supabase.com).
2. Go to **Project Settings → API** and copy:
   - Project URL
   - `anon` public key
   - `service_role` secret key (backend only — never expose to the client)
3. Update `.env`:
   ```env
   SUPABASE_URL=https://<project-id>.supabase.co
   SUPABASE_ANON_KEY=<anon-key>
   SUPABASE_SERVICE_ROLE_KEY=<service-role-key>
   DATABASE_URL=postgresql+asyncpg://postgres.<project-id>:<password>@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres
   ```
4. Open **Supabase → SQL Editor**, paste the contents of `schema.sql`, and click **Run**. This creates all tables, RLS policies, indexes, and triggers.
5. Restart the backend. It will detect live credentials and switch from SQLite to PostgreSQL automatically.

For email alerts, create a free account at [resend.com](https://resend.com) and set `RESEND_API_KEY`.

For push notifications, create a Firebase project, download the service account JSON, and set `FIREBASE_CREDENTIALS_JSON`.

---

## Docker Deployment

A `Dockerfile` and `docker-compose.yml` are provided in the `backend/` directory.

```bash
# Build and run backend only
cd backend
docker build -t safepulse-api .
docker run -p 8002:8002 --env-file ../.env safepulse-api

# Or run with docker-compose (includes a local Postgres instance)
docker compose up --build
```

For Render or Heroku, the `Procfile` at `backend/Procfile` is already configured:

```
web: uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

---

## Running Tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

The test suite covers:
- `test_api_endpoints.py` — integration tests for all routers
- `test_encryption.py` — AES-256-GCM round-trip correctness
- `test_masking.py` — email and phone masking edge cases

Tests run against a fresh in-memory SQLite instance; no Supabase credentials are required.

---

## Key File Reference

| File | Purpose |
|---|---|
| `.env` | All runtime configuration (ports, keys, API credentials) |
| `constants/endpoints.ts` | Frontend API URL and route constants |
| `backend/database.py` | Dual SQLite / Supabase database engine |
| `backend/services/encryption_service.py` | AES-256-GCM encrypt / decrypt |
| `backend/services/masking_service.py` | Email and phone masking |
| `backend/services/resend_service.py` | Email alert delivery (Resend API) |
| `backend/services/fcm_service.py` | Push notification delivery (Firebase) |
| `backend/services/notification_service.py` | Orchestrates email + push together |
| `schema.sql` | PostgreSQL schema: tables, RLS, triggers, indexes |
| `backend/dependencies.py` | FastAPI auth guard and IP rate limiter |
