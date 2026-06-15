# SafePulse — Secure Emergency Contact System

SafePulse is a full-stack mobile application that lets you store your emergency contacts securely and share them via a QR code sticker. When someone scans your QR code (on your car, wallet, helmet, or bag), they can instantly send a message, request a callback, or share your location — all without needing an account. Your real contact details are always encrypted and never exposed publicly.

---

## Table of Contents

1. [What Does SafePulse Do?](#what-does-safepulse-do)
2. [How It Works — Step by Step](#how-it-works--step-by-step)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Backend — FastAPI](#backend--fastapi)
6. [Frontend — React Native / Expo](#frontend--react-native--expo)
7. [Database Schema](#database-schema)
8. [Full API Reference](#full-api-reference)
9. [Security Model](#security-model)
10. [Environment Variables](#environment-variables)
11. [Running Locally](#running-locally)
12. [Running on Your Phone (Expo Go)](#running-on-your-phone-expo-go)
13. [Pushing to GitHub](#pushing-to-github)
14. [Key Design Decisions](#key-design-decisions)

---

## What Does SafePulse Do?

Imagine you are in a road accident and you are unconscious. A bystander finds your wallet and sees a QR code sticker. They scan it with their phone:

- They see your name, blood group, and medical notes
- They see a list of your emergency contacts (names and relations only — emails and phones are hidden)
- They can send a message like "There has been an accident at X location"
- They can request a callback — entering their own phone number so your contacts can call them back
- They can share your exact GPS location

All of this happens without the bystander ever seeing your contacts' real phone numbers or email addresses. Your contacts receive the alert instantly via email and push notification.

---

## How It Works — Step by Step

### As the App Owner (You)
1. Sign up and create your profile (name, blood group, medical notes)
2. Add up to 5 emergency contacts (name, relation, email, phone)
3. Your contacts are encrypted with AES-256-GCM and stored securely
4. Go to the QR screen — download or print your unique QR sticker
5. Stick it on your car, helmet, wallet, or bag
6. Every time someone scans it, you see it in your dashboard

### As a Visitor (Someone Who Scans Your QR)
1. Scan the QR code with any phone camera or Expo Go
2. See your public emergency card (name, blood group, notes, masked contacts)
3. Choose an action:
   - **Send Message** — type a note, it goes to a specific contact via email
   - **Request Callback** — enter phone number, all contacts are notified
   - **Share Location** — GPS coordinates sent to all contacts
4. Done — no login required, no app install required

### Behind the Scenes
- Backend decrypts contact emails server-side
- Sends email via Resend API
- Sends push notification via Firebase FCM
- Logs the alert (scan, message, callback, location) in the database
- Rate limits visitors by IP to prevent abuse

---

## Tech Stack

### Frontend
| Technology | Version | Purpose |
|-----------|---------|---------|
| React Native | 0.81.5 | Cross-platform mobile UI |
| Expo | 54.0.0 | Build tooling, native APIs |
| Expo Router | 6.x | File-based navigation |
| TypeScript | 5.9 | Type safety |
| Zustand | 4.x | Global state management |
| expo-secure-store | 15.x | Encrypted token storage |
| expo-location | 19.x | Native GPS access |
| expo-image-picker | 17.x | Profile photo upload |
| expo-sharing | 14.x | Native share sheet |
| expo-clipboard | 8.x | Copy to clipboard |
| react-native-qrcode-svg | 6.x | QR code rendering |
| lucide-react-native | 0.395 | Icons |
| Plus Jakarta Sans | — | Custom font |

### Backend
| Technology | Purpose |
|-----------|---------|
| FastAPI (Python) | Async REST API framework |
| SQLAlchemy + aiosqlite | ORM, SQLite in dev mode |
| asyncpg + Supabase | PostgreSQL in production |
| Supabase Auth | User authentication (JWT) |
| Resend API | Transactional email delivery |
| Firebase Admin SDK | Push notifications (FCM) |
| Python cryptography | AES-256-GCM encryption |
| Pydantic v2 | Settings validation |

### Infrastructure
| Service | Purpose | Cost |
|---------|---------|------|
| Supabase | Auth + PostgreSQL + Storage | Free tier |
| Resend | Email delivery | Free tier (100/day) |
| Firebase FCM | Push notifications | Free |
| SQLite | Local dev database | Free |
| ngrok | Tunnel for local testing | Free tier |

---

## Project Structure

```
SafePulse/
│
├── app/                          # Expo Router screens
│   ├── _layout.tsx               # Root layout (splash screen + auth check)
│   ├── +not-found.tsx            # 404 screen
│   ├── (auth)/                   # Unauthenticated screens
│   │   ├── _layout.tsx
│   │   ├── login.tsx             # Login screen
│   │   └── signup.tsx            # Signup screen
│   ├── (app)/                    # Authenticated screens
│   │   ├── _layout.tsx           # App shell with navigation
│   │   ├── index.tsx             # Dashboard (home)
│   │   ├── alerts.tsx            # Activity feed
│   │   ├── contacts.tsx          # Manage emergency contacts
│   │   ├── qr.tsx                # QR code display
│   │   ├── profile.tsx           # User profile
│   │   └── settings.tsx          # App settings
│   └── card/
│       ├── [id].tsx              # PUBLIC emergency card (no login needed)
│       └── index.tsx             # QR scanner
│
├── backend/                      # FastAPI backend
│   ├── main.py                   # App entry point, CORS, router registration
│   ├── config.py                 # Settings (env vars, Pydantic)
│   ├── database.py               # SQLAlchemy engine, Supabase client
│   ├── dependencies.py           # Auth middleware, rate limiter
│   ├── models/                   # SQLAlchemy ORM models
│   │   ├── user.py               # users table
│   │   ├── contact.py            # emergency_contacts table
│   │   ├── alert.py              # alerts table
│   │   └── auth.py               # fcm_tokens + mock_auth tables
│   ├── routers/                  # API route handlers
│   │   ├── auth.py               # /auth/* endpoints
│   │   ├── card.py               # /card/{id} public endpoint
│   │   ├── actions.py            # /actions/* visitor actions
│   │   ├── contacts.py           # /contacts/* CRUD
│   │   ├── dashboard.py          # /dashboard/* stats + feed
│   │   ├── profile.py            # /profile/* user profile
│   │   ├── qr.py                 # /qr/* QR management
│   │   └── notifications.py      # /notifications/* FCM tokens
│   └── services/                 # Business logic
│       ├── encryption_service.py  # AES-256-GCM encrypt/decrypt
│       ├── masking_service.py     # Mask email/phone for public display
│       ├── notification_service.py # Orchestrate email + push
│       ├── fcm_service.py        # Firebase push notifications
│       └── resend_service.py     # Email via Resend
│
├── components/                   # Reusable UI components
│   ├── navigation/
│   │   ├── AdaptiveShell.tsx     # Responsive layout (mobile/desktop)
│   │   ├── BottomNav.tsx         # Mobile tab bar
│   │   └── SidebarNav.tsx        # Desktop sidebar
│   ├── dashboard/
│   │   └── AlertFeedItem.tsx     # Alert card in feed
│   └── ui/
│       ├── Avatar.tsx            # Profile photo
│       ├── Badge.tsx             # Status/relation badge
│       ├── Button.tsx            # Button component
│       ├── Card.tsx              # Container card
│       ├── Input.tsx             # Text input
│       ├── Modal.tsx             # Dialog
│       ├── MaskableField.tsx     # Masked email/phone with reveal
│       ├── Toast.tsx             # Notification popup
│       ├── Shimmer.tsx           # Loading skeleton
│       ├── StatCard.tsx          # Stat display card
│       ├── CountdownText.tsx     # Countdown timer
│       ├── EmptyState.tsx        # No data placeholder
│       └── Divider.tsx           # Horizontal divider
│
├── constants/
│   ├── colors.ts                 # Full design system (colors)
│   ├── endpoints.ts              # All API endpoint paths
│   ├── spacing.ts                # Padding, margin, border radius
│   ├── typography.ts             # Font sizes, weights
│   └── shadows.ts                # Elevation shadows
│
├── stores/
│   ├── authStore.ts              # Auth state (token, user, login/logout)
│   └── uiStore.ts                # UI state (toast notifications)
│
├── lib/
│   ├── api.ts                    # apiRequest() wrapper with auth headers
│   └── supabase.ts               # Supabase client init
│
├── hooks/
│   └── useResponsive.ts          # Screen size detection hook
│
├── assets/
│   └── images/
│       ├── logo.png              # App logo
│       └── logo-white.png        # White logo for splash
│
├── .env                          # Environment variables (never commit)
├── app.json                      # Expo configuration
├── package.json                  # Frontend dependencies
├── tsconfig.json                 # TypeScript config
├── schema.sql                    # Database schema
├── safepulse.db                  # Local SQLite database (dev only)
├── LOCAL_TESTING.md              # Local setup guide
└── README.md                     # This file
```

---

## Backend — FastAPI

### Entry Point (`backend/main.py`)

The FastAPI app starts here. It:
- Configures CORS to allow requests from Expo (localhost:8081, localhost:19006)
- Registers all 8 routers under their prefixes
- On startup, auto-creates SQLite tables in mock/dev mode
- Exposes `GET /health` to check database, Resend, and FCM connectivity

### Configuration (`backend/config.py`)

Uses Pydantic `BaseSettings` to load all config from environment variables. Loads `backend/.env` first (highest priority), then root `.env`. Key settings:

- `ENVIRONMENT` — `development` or `production`
- `SUPABASE_URL` / `SUPABASE_ANON_KEY` / `SUPABASE_SERVICE_ROLE_KEY`
- `DATABASE_URL` — SQLAlchemy async format (`postgresql+asyncpg://...`)
- `ENCRYPTION_KEY` — 64-character hex string (32 bytes for AES-256)
- `RESEND_API_KEY` — For email delivery
- `FIREBASE_CREDENTIALS_JSON` — Path to or JSON content of service account

### Mock Mode (Local Development)

When `SUPABASE_URL` contains `your-project` (the default placeholder), the backend automatically switches to **mock mode**:
- Uses SQLite instead of PostgreSQL
- Accepts `mock-token-{auth_id}` as valid JWT tokens
- Creates a `mock_auth` table for local user management
- No Supabase account required for development

### Authentication (`backend/dependencies.py`)

Every protected endpoint uses the `get_current_user` dependency:
1. Extract `Bearer {token}` from the `Authorization` header
2. In mock mode: validate against `mock_auth` table
3. In production: call Supabase Auth API to verify JWT
4. Return the user's profile from the `users` table

### Rate Limiting

In-memory rate limiter keyed by `(client_ip, endpoint)`:
- Card scan: 30 requests per hour
- Send message / request callback: 3 requests per hour
- Share location: 5 requests per hour

---

## Frontend — React Native / Expo

### Routing

Uses Expo Router v6 (file-based routing, similar to Next.js). Two route groups:

- `(auth)/` — Shown only to unauthenticated users (login, signup)
- `(app)/` — Shown only to authenticated users (dashboard, contacts, etc.)
- `card/[id]` — Public route, no authentication required

### State Management

**authStore** (Zustand) manages:
- `token` — JWT stored in SecureStore (iOS/Android) or localStorage (web)
- `user` — Cached user profile (name, blood group, qr_unique_id, etc.)
- `isAuthenticated` — Drives route group selection
- Actions: `login()`, `logout()`, `loadAuth()`, `updateUser()`

**uiStore** (Zustand) manages:
- Toast notifications (success, warning, danger, info)
- Shown globally via the `Toast` component in the root layout

### Screens

| Screen | What It Shows |
|--------|--------------|
| **Login** | Email + password form, link to signup |
| **Signup** | Name, email, password, blood group, medical notes, Create Account button |
| **Dashboard** | 4 stat cards (scans, messages, callbacks, locations), recent alert feed, QR code preview |
| **Alerts** | Full paginated activity feed, filter buttons by alert type, mark-read functionality |
| **Contacts** | List of up to 5 emergency contacts with masked email/phone, add/edit/delete/reorder |
| **QR Code** | Large QR code display, copy link button, share button, regenerate button |
| **Profile** | Edit name/blood group/medical notes, upload profile photo, change password |
| **Public Card** | Visitor view — name, blood group, notes, masked contacts, action buttons |

### Navigation

- **Mobile:** Bottom tab bar (Dashboard, Alerts, QR, Contacts, Profile)
- **Tablet/Desktop:** Left sidebar with the same items + Settings at the bottom
- Adaptive via `AdaptiveShell` which detects screen width

### Design System

All colors, spacing, and typography are defined in `/constants`:

```
Brand Blue:     #1D4ED8
Text Dark:      #0F172A
Text Mid:       #475569
Text Light:     #94A3B8
Scan Blue:      #1D4ED8
Message Teal:   #0D9488
Callback Green: #059669
Location Amber: #D97706
Masked Violet:  #7C3AED
```

Font: **Plus Jakarta Sans** (400 Regular, 600 SemiBold, 700 Bold)

---

## Database Schema

```sql
-- Registered users
CREATE TABLE users (
    id            TEXT PRIMARY KEY,        -- UUID
    auth_id       TEXT UNIQUE NOT NULL,    -- From Supabase Auth
    name          TEXT NOT NULL,
    blood_group   TEXT,
    medical_notes TEXT,
    profile_photo TEXT,                    -- URL to Supabase Storage
    qr_unique_id  TEXT UNIQUE NOT NULL,    -- 8-char code for QR URL
    created_at    DATETIME DEFAULT now(),
    updated_at    DATETIME DEFAULT now()
);

-- Emergency contacts (PII encrypted at rest)
CREATE TABLE emergency_contacts (
    id              TEXT PRIMARY KEY,
    user_id         TEXT NOT NULL REFERENCES users(id),
    name            TEXT NOT NULL,
    relation        TEXT NOT NULL,         -- Mother|Father|Guardian|Sibling|Doctor|Friend|Other
    encrypted_email TEXT NOT NULL,         -- AES-256-GCM encrypted
    encrypted_phone TEXT NOT NULL,         -- AES-256-GCM encrypted
    order_index     INTEGER DEFAULT 0,
    created_at      DATETIME DEFAULT now()
);

-- Activity log (every scan, message, callback, location)
CREATE TABLE alerts (
    id             TEXT PRIMARY KEY,
    user_id        TEXT NOT NULL REFERENCES users(id),
    alert_type     TEXT NOT NULL,          -- scan|message|callback|location
    location_lat   REAL,
    location_lng   REAL,
    stranger_note  TEXT,                   -- Message content
    stranger_phone TEXT,                   -- Visitor phone (for callback)
    stranger_ip    TEXT,                   -- Visitor IP address
    is_read        BOOLEAN DEFAULT FALSE,
    created_at     DATETIME DEFAULT now()
);

-- Firebase push notification tokens
CREATE TABLE fcm_tokens (
    id         TEXT PRIMARY KEY,
    user_id    TEXT NOT NULL REFERENCES users(id),
    token      TEXT NOT NULL,
    platform   TEXT NOT NULL,             -- android|ios|web
    created_at DATETIME DEFAULT now(),
    UNIQUE(user_id, token)
);

-- Mock auth table (development only, not used in production)
CREATE TABLE mock_auth (
    auth_id       TEXT PRIMARY KEY,
    email         TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);
```

---

## Full API Reference

### Public Endpoints (No Auth Required)

#### `GET /health`
Check backend status.
```json
{
  "status": "ok",
  "environment": "development",
  "services": { "database": true, "resend": true, "fcm": false }
}
```

#### `POST /auth/signup`
Create a new account.
```json
// Request
{
  "name": "Ali Khan",
  "email": "ali@example.com",
  "password": "secret123",
  "blood_group": "B+",
  "medical_notes": "Allergic to penicillin"
}

// Response
{
  "token": "eyJ...",
  "user": { "id": "...", "name": "Ali Khan", "qr_unique_id": "XK3P9MNQ" }
}
```

#### `POST /auth/login`
```json
// Request
{ "email": "ali@example.com", "password": "secret123" }

// Response
{ "token": "eyJ...", "user": { ... } }
```

#### `GET /card/{unique_id}`
Public emergency card. Rate limited to 30 requests per hour per IP.
```json
// Response
{
  "name": "Ali Khan",
  "blood_group": "B+",
  "medical_notes": "Allergic to penicillin",
  "profile_photo": "https://...",
  "contacts": [
    {
      "id": "...",
      "name": "Sara Khan",
      "relation": "Mother",
      "masked_email": "sa••••@gmail.com",
      "masked_phone": "+92 ••••••••67"
    }
  ]
}
```

#### `POST /actions/send-message`
Rate limited to 3 requests per hour per IP.
```json
// Request
{
  "unique_id": "XK3P9MNQ",
  "contact_id": "...",
  "message": "Your friend needs help at Main Street"
}

// Response
{ "success": true, "message": "Message sent successfully" }
```

#### `POST /actions/request-callback`
Rate limited to 3 requests per hour per IP.
```json
// Request
{ "unique_id": "XK3P9MNQ", "visitor_phone": "+923001234567" }
```

#### `POST /actions/send-location`
Rate limited to 5 requests per hour per IP.
```json
// Request
{ "unique_id": "XK3P9MNQ", "latitude": 33.6844, "longitude": 73.0479 }
```

---

### Authenticated Endpoints (Bearer Token Required)

Add this header to every request: `Authorization: Bearer {your_token}`

#### `GET /auth/me`
Returns the current user's full profile.

#### `POST /auth/change-password`
```json
{ "current_password": "oldpass", "new_password": "newpass123" }
```

#### `GET /contacts`
List all emergency contacts with masked email and phone.
```json
[
  {
    "id": "...",
    "name": "Sara Khan",
    "relation": "Mother",
    "masked_email": "sa••••@gmail.com",
    "masked_phone": "+92 ••••••••67",
    "order_index": 0
  }
]
```

#### `GET /contacts/{id}/reveal`
Get the real decrypted email and phone for one contact (authenticated owner only).
```json
{ "email": "sara@gmail.com", "phone": "+923001234567" }
```

#### `POST /contacts`
Add a new contact. Maximum 5 contacts per user.
```json
{
  "name": "Sara Khan",
  "relation": "Mother",
  "email": "sara@gmail.com",
  "phone": "+923001234567"
}
```

#### `PUT /contacts/{id}`
Update an existing contact's details.

#### `DELETE /contacts/{id}`
Delete a contact and re-index the remaining ones.

#### `PUT /contacts/reorder/bulk`
Change the display order of contacts.
```json
{
  "order": [
    { "id": "contact-1-id", "order_index": 0 },
    { "id": "contact-2-id", "order_index": 1 }
  ]
}
```

#### `GET /dashboard/stats`
```json
{ "scans": 42, "messages": 5, "callbacks": 2, "locations": 1, "unread": 3 }
```

#### `GET /dashboard/alerts?page=1&limit=20&type=message`
Paginated alert feed. Optional `type` filter: `scan`, `message`, `callback`, `location`.

#### `POST /dashboard/alerts/mark-read`
```json
{ "alert_ids": ["alert-uuid-1", "alert-uuid-2"], "mark_all": false }
```

#### `GET /profile`
Full user profile including email from Supabase Auth.

#### `PUT /profile`
```json
{ "name": "Ali Khan", "blood_group": "B+", "medical_notes": "Updated notes" }
```

#### `POST /profile/photo`
Upload profile photo as `multipart/form-data` with field name `file`.

#### `DELETE /profile/account`
Permanently delete the account and all associated data. Irreversible.
```json
{ "confirmation": "DELETE" }
```

#### `GET /qr`
```json
{ "qr_unique_id": "XK3P9MNQ", "card_url": "https://safepulse.app/card/XK3P9MNQ" }
```

#### `POST /qr/regenerate`
Generate a new random QR ID. The old QR sticker will stop working.

#### `POST /notifications/register-token`
Register a device for push notifications.
```json
{ "token": "fcm_device_token_here", "platform": "android" }
```

---

## Security Model

| Layer | What Is Protected | How |
|-------|------------------|-----|
| Authentication | All private endpoints | Supabase JWT verified on every request |
| PII Encryption | Contact emails and phones | AES-256-GCM, unique nonce per field |
| Public Masking | Visitor-facing card | Partial display only (`sa••••@gmail.com`) |
| Rate Limiting | Card scan, visitor actions | In-memory per-IP counters with hourly windows |
| Token Storage | JWT on device | iOS Keychain / Android Keystore via SecureStore |
| Secrets | API keys, encryption key | `.env` files, excluded from git |
| IP Logging | Every visitor action | Stored in alerts for owner review |

### How AES-256-GCM Encryption Works

```
plaintext: "sara@gmail.com"
       ↓
Generate random 12-byte nonce
       ↓
Encrypt with AES-256-GCM using ENCRYPTION_KEY (32 bytes)
       ↓
Store: base64(nonce + ciphertext + auth_tag)
       ↓
Stored in DB: "rK9mXp2...base64string..."
```

Decryption only happens server-side — either when the authenticated owner clicks "Reveal", or when the backend needs to send a notification email to a contact.

---

## Environment Variables

### Root `.env`
```env
# Backend server
PORT=8000
ENVIRONMENT=development
APP_URL=http://localhost:8081

# Database (SQLite auto-used in dev when SUPABASE_URL is placeholder)
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/postgres

# Supabase (leave as placeholder for mock/dev mode — no account needed)
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_ANON_KEY=your_anon_key_here
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here

# Frontend (EXPO_PUBLIC_ prefix = visible to the Expo client)
EXPO_PUBLIC_API_URL=http://localhost:8000
EXPO_PUBLIC_APP_URL=http://localhost:8081
EXPO_PUBLIC_SUPABASE_URL=https://your-project-id.supabase.co
EXPO_PUBLIC_SUPABASE_ANON_KEY=your_anon_key_here
```

### `backend/.env` (higher priority, backend only)
```env
# 64-character hex string — generate with:
# python -c "import secrets; print(secrets.token_hex(32))"
ENCRYPTION_KEY=your_64_char_hex_key_here

# Resend email — free tier only delivers to verified email until domain is set up
RESEND_API_KEY=re_your_resend_api_key
RESEND_FROM_EMAIL=onboarding@resend.dev
RESEND_FROM_NAME=SafePulse Emergency

# Firebase — optional, push notifications disabled if missing
FIREBASE_CREDENTIALS_JSON=./firebase-service-account.json
```

Neither `.env` file is committed to git. The `.gitignore` excludes both.

---

## Running Locally

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm

### 1. Clone the Repository
```bash
git clone https://github.com/ammaran620-de/safepulse.git
cd safepulse
```

### 2. Set Up Environment Variables

For local development, leave `SUPABASE_URL` as the placeholder — this activates mock mode (SQLite + mock auth, no cloud needed).

The minimum you need in `backend/.env`:
```env
ENCRYPTION_KEY=0719120c7de87b3a295d0bc64fba4c19c1e855b38c22a211c2eb2eaab1aceddd
RESEND_API_KEY=re_your_key_here
RESEND_FROM_EMAIL=onboarding@resend.dev
RESEND_FROM_NAME=SafePulse Emergency
```

### 3. Install Backend Dependencies
```bash
pip install fastapi uvicorn sqlalchemy aiosqlite asyncpg supabase cryptography httpx python-dotenv firebase-admin resend pydantic-settings
```

### 4. Start the Backend
```bash
python -m backend.main
```

Backend runs at `http://localhost:8000`.
Verify it works: open `http://localhost:8000/health` — should return `{"status":"ok", ...}`

### 5. Install Frontend Dependencies
```bash
npm install
```

### 6. Start the Frontend (Web)
```bash
npx expo start --web
```

Opens at `http://localhost:8081` in your browser.

---

## Running on Your Phone (Expo Go)

### Requirements
- Expo Go app installed from Play Store or App Store (SDK 54)
- Backend running and reachable from your phone

### Step 1 — Expose Backend via ngrok

Your phone cannot reach `localhost` on your PC. Use ngrok to create a public URL:

1. Sign up at ngrok.com (free)
2. Install ngrok from the Microsoft Store
3. Run: `ngrok config add-authtoken YOUR_TOKEN`
4. Run: `ngrok http 8000`
5. Copy the `https://xxxx.ngrok-free.dev` URL
6. Update your `.env`:
```env
EXPO_PUBLIC_API_URL=https://xxxx.ngrok-free.dev
```

### Step 2 — Start Expo

```bash
npx expo start --tunnel --clear
```

If tunnel fails, connect your phone to the same WiFi as your PC and use:
```bash
npx expo start --lan --clear
```

### Step 3 — Open in Expo Go

Open Expo Go on your phone and scan the QR code shown in the terminal.

### Common Errors and Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `Project is incompatible with this version of Expo Go` | SDK version mismatch | Ensure `app.json` sdkVersion is `54.0.0` |
| `PlatformConstants could not be found` | Stale Metro cache | Run `npx expo start --clear` |
| `Failed to download remote update` | Phone cannot reach PC | Use `--tunnel` or connect to same WiFi |
| `Unable to connect to server` | Backend not running or wrong URL | Start backend, update `EXPO_PUBLIC_API_URL` |
| `Cannot find module react-native-worklets/plugin` | Missing peer dependency | Run `npm install react-native-worklets` |
| `expo-asset cannot be found` | Missing package | Run `npm install expo-asset` |

---

## Pushing to GitHub

```bash
# Stage and commit your changes
git add .
git commit -m "your commit message"

# Push to master branch
git push origin master

# Or push master as main (GitHub default branch)
git push origin master:main
```

---

## Key Design Decisions

### Why AES-256-GCM?
Contact emails and phone numbers are the most sensitive data in the app. If the database is ever leaked, the attacker gets only encrypted blobs — useless without the encryption key which lives only in the server environment variables.

### Why Mock Mode?
Running Supabase locally requires Docker and significant setup. Mock mode lets any developer clone the repo and start the backend with just Python installed — no cloud accounts needed. It auto-creates a SQLite database on first run.

### Why Rate Limiting Instead of CAPTCHA?
The public card endpoint needs to work for bystanders in emergencies — adding friction (CAPTCHA, account creation) defeats the purpose. Rate limiting by IP prevents automated abuse while keeping the flow instant for real people in genuine emergencies.

### Why Masked Contacts?
A bystander scanning your QR code does not need your mother's real phone number. They just need to trigger a notification to her. Masking means even a malicious scanner cannot harvest your contacts' personal information.

### Why expo-location Instead of navigator.geolocation?
`navigator.geolocation` only works in web browsers. Expo Go on a real phone needs the native `expo-location` API which handles GPS permissions and accuracy correctly on iOS and Android.

### Why Zustand Instead of Redux?
Zustand requires zero boilerplate. For an app with two simple stores (auth state and toast notifications), Redux would be significant over-engineering. Zustand's store is a plain JavaScript object with actions — easy to read, easy to debug.

---

## Screens Overview

```
UNAUTHENTICATED
  Login ──────────────────────────────► Dashboard
  Signup ─────────────────────────────► Dashboard

AUTHENTICATED
  Dashboard ──── 4 Stat Cards + Recent Alerts + QR Preview
  Alerts ──────── Full Feed + Type Filter + Mark Read
  Contacts ─────── Add / Edit / Delete / Reorder (max 5)
  QR Code ──────── Display + Copy Link + Share + Regenerate
  Profile ──────── Edit Info + Upload Photo + Change Password
  Settings ─────── Logout + Delete Account

PUBLIC (no login required)
  /card/{id} ──── Emergency Card View
                  ├── Name, Blood Group, Medical Notes
                  ├── Masked Contacts List
                  ├── Send Message Button
                  ├── Request Callback Button
                  └── Share Location Button
```

---

## Notification Flow

```
Visitor scans card and takes action
            │
            ▼
POST /actions/send-message (or /request-callback, /send-location)
            │
            ▼
Rate limit check by visitor IP
            │
            ▼
Lookup user by QR unique ID
            │
            ▼
Fetch contact from DB → Decrypt email with AES-256-GCM (server-side only)
            │
            ├──────────────────────────────────────────────┐
            ▼                                              ▼
Send email via Resend API                   Fetch FCM tokens for user
            │                                              │
            ▼                                              ▼
Contact's inbox receives alert         Send push via Firebase FCM
                                                           │
                                                           ▼
                                               Owner's phone notified
            │
            ▼
Log alert in DB (type, visitor IP, data, timestamp)
            │
            ▼
Owner sees new alert in Dashboard / Alerts tab
```

---

## License

MIT License — free to use, modify, and distribute.

---

*Built with FastAPI + Expo SDK 54 + Supabase + Resend + Firebase FCM.*
*Zero paid services required for development and testing.*
