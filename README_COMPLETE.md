# SafePulse - Complete Project Documentation

## 📋 Project Overview

**SafePulse** is a comprehensive mobile and web application built with **React Native/Expo** on the frontend and **Python FastAPI** on the backend. The app appears to focus on emergency alert management, contact management, card-based information sharing, and secure communication with encryption and data masking features.

---

## 🏗️ Architecture & Tech Stack

### Frontend (Expo/React Native)
- **Framework**: Expo with React Native
- **Language**: TypeScript
- **Router**: Expo Router (file-based routing)
- **State Management**: Zustand
- **Backend Integration**: Supabase + Custom API
- **Styling**: Tailwind CSS (via tailwind.config.js)
- **UI Components**: Custom components library + lucide-react-native icons
- **Key Libraries**:
  - `expo-router` - Navigation
  - `@supabase/supabase-js` - Database & Auth
  - `react-native-qrcode-svg` - QR code generation
  - `expo-secure-store` - Secure credential storage
  - `react-native-reanimated` - Animations
  - `expo-image-picker` - Image selection
  - `react-native-svg` - SVG support

### Backend (Python FastAPI)
- **Framework**: FastAPI with Uvicorn
- **Database**: PostgreSQL (via SQLAlchemy + asyncpg)
- **Authentication**: Firebase Admin SDK
- **Security**: Cryptography library for encryption
- **Notifications**: Firebase Cloud Messaging (FCM)
- **Email**: Resend service
- **Key Libraries**:
  - `fastapi` - Web framework
  - `sqlalchemy` - ORM
  - `firebase-admin` - Auth & messaging
  - `cryptography` - Encryption/decryption
  - `httpx` - HTTP client
  - `supabase` - Database client

---

## 📁 Folder Structure & Contents

### Root Level Files
```
├── app.json                 # Expo app configuration
├── expo-env.d.ts           # Expo environment types
├── package.json            # Frontend dependencies & scripts
├── tsconfig.json           # TypeScript configuration
├── tailwind.config.js      # Tailwind CSS config
├── schema.sql              # Database schema definition
└── README.md               # Project README
```

---

## 📱 Frontend Structure (`/app` & `/components`)

### App Routing (`/app`)
The app uses Expo Router with a nested structure:

#### Root Level (`/app`)
- **`_layout.tsx`** - Root layout wrapper for the entire app
- **`index.tsx`** - Home/initial screen
- **`+not-found.tsx`** - 404 error page
- **`expo-env.d.ts`** - Expo environment types

#### Auth Routes (`/app/(auth)`)
Unauthenticated user screens:
- **`_layout.tsx`** - Auth layout (manages auth flow)
- **`login.tsx`** - User login screen
- **`signup.tsx`** - User registration screen

#### App Routes (`/app/(app)`)
Authenticated user screens:
- **`_layout.tsx`** - Authenticated app layout
- **`index.tsx`** - Dashboard/home screen
- **`alerts.tsx`** - Alerts management screen
- **`contacts.tsx`** - Contacts management screen
- **`profile.tsx`** - User profile screen
- **`qr.tsx`** - QR code generation/scanning screen
- **`settings.tsx`** - App settings screen

#### Card Details Route (`/app/card`)
- **`[id].tsx`** - Dynamic card detail page (takes card ID as parameter)

### Components Library (`/components`)

#### Dashboard Components (`/components/dashboard`)
- **`AlertFeedItem.tsx`** - Individual alert item component for displaying alerts in a feed

#### Navigation Components (`/components/navigation`)
- **`AdaptiveShell.tsx`** - Adaptive navigation shell that changes based on screen size
- **`BottomNav.tsx`** - Bottom navigation bar for mobile
- **`SidebarNav.tsx`** - Sidebar navigation for larger screens (tablet/web)

#### UI Components (`/components/ui`)
Reusable UI components:
- **`Avatar.tsx`** - User profile avatar component
- **`Badge.tsx`** - Badge/label display component
- **`Button.tsx`** - Customizable button component
- **`Card.tsx`** - Generic card container component
- **`CountdownText.tsx`** - Countdown timer display component
- **`Divider.tsx`** - Visual divider/separator component
- **`EmptyState.tsx`** - Empty state placeholder component
- **`Input.tsx`** - Text input field component
- **`MaskableField.tsx`** - Input field with data masking capability
- **`Modal.tsx`** - Modal dialog component
- **`Shimmer.tsx`** - Loading skeleton/shimmer effect component
- **`StatCard.tsx`** - Card for displaying statistics
- **`Toast.tsx`** - Toast notification component

---

## 🎨 Styling & Constants (`/constants`)

- **`colors.ts`** - Color palette definitions
- **`endpoints.ts`** - API endpoint URLs
- **`shadows.ts`** - Shadow/elevation definitions
- **`spacing.ts`** - Margin/padding spacing scale
- **`typography.ts`** - Font families and text styles

---

## 🔧 Utilities & Hooks (`/hooks`, `/utils`, `/lib`)

### Hooks (`/hooks`)
- **`useResponsive.ts`** - Hook for responsive design (detect screen size)

### Utilities (`/utils`)
- **`masking.ts`** - Functions to mask sensitive data (SSN, credit card, etc.)

### Libraries (`/lib`)
- **`api.ts`** - Centralized API client for backend communication
- **`supabase.ts`** - Supabase client initialization and configuration

---

## 🗄️ State Management (`/stores`)

**Uses Zustand for lightweight state management**

- **`authStore.ts`** - Authentication state (user, tokens, login/logout)
- **`uiStore.ts`** - UI state (modals, toasts, theme preferences)

---

## 🖼️ Assets (`/assets`)

- **`/images`** - Image assets used throughout the app

---

## 🐍 Backend Structure (`/backend`)

### Core Files

#### Configuration & Setup
- **`config.py`** - Application configuration settings
- **`database.py`** - Database connection and session management
- **`dependencies.py`** - FastAPI dependency injection setup
- **`main.py`** - FastAPI application entry point

#### Deployment
- **`Dockerfile`** - Docker containerization
- **`docker-compose.yml`** - Multi-container orchestration
- **`Procfile`** - Heroku/Procfile-based deployment
- **`requirements.txt`** - Python package dependencies
- **`README.md`** - Backend documentation

### Database Models (`/backend/models`)

ORM models for database tables:
- **`user.py`** - User account model
- **`auth.py`** - Authentication-related models
- **`alert.py`** - Alert data model
- **`contact.py`** - Contact information model

### API Routes (`/backend/routers`)

RESTful endpoint handlers organized by feature:
- **`auth.py`** - Authentication endpoints (login, signup, token refresh)
- **`users.py`** - User management endpoints
- **`profile.py`** - User profile endpoints
- **`contacts.py`** - Contact management endpoints (CRUD)
- **`alerts.py`** - Alert management endpoints
- **`card.py`** - Card/information sharing endpoints
- **`qr.py`** - QR code generation endpoints
- **`dashboard.py`** - Dashboard/analytics endpoints
- **`notifications.py`** - Push notification endpoints
- **`actions.py`** - Generic action endpoints

### Services (`/backend/services`)

Business logic and utility services:
- **`auth_service.py`** - Authentication logic (JWT, sessions)
- **`encryption_service.py`** - Data encryption/decryption
- **`masking_service.py`** - Data masking for sensitive info
- **`notification_service.py`** - In-app notification logic
- **`fcm_service.py`** - Firebase Cloud Messaging service (push notifications)
- **`resend_service.py`** - Email sending service

### Testing (`/backend/tests`)

- **`test_api_endpoints.py`** - API endpoint tests
- **`test_encryption.py`** - Encryption service tests
- **`test_masking.py`** - Data masking tests

---

## 🔐 Key Features Overview

### Authentication
- User signup/login flow
- Secure token storage (expo-secure-store on frontend, JWT/Firebase on backend)
- Profile management

### Alert System
- Create/manage emergency alerts
- Alert feed display
- Real-time alert notifications via FCM

### Contact Management
- Add/edit/delete contacts
- Contact list management
- Contact sharing capabilities

### QR Code System
- Generate QR codes for card/profile sharing
- QR code scanning functionality

### Data Security
- End-to-end encryption for sensitive data
- Data masking for PII (Personal Identifiable Information)
- Secure credential storage

### Dashboard
- Statistics and analytics
- Alert history
- User activity tracking

---

## 🚀 Running the Project

### Frontend (Expo)
```bash
npm install
npm start              # Start Expo dev server
npm run android        # Run on Android emulator
npm run ios           # Run on iOS simulator
npm run web           # Run in web browser
npm run lint          # Run ESLint
npm run tsc           # TypeScript type checking
```

### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
python main.py        # Run FastAPI server (typically on http://localhost:8000)
# Or with uvicorn directly:
uvicorn main:app --reload
```

### Docker (Backend)
```bash
cd backend
docker-compose up     # Start backend with PostgreSQL in containers
```

---

## 📊 Database Schema

See [schema.sql](schema.sql) for the complete PostgreSQL database schema including:
- Users table
- Alerts table
- Contacts table
- Cards/Profiles table
- Authentication tokens
- Relationships and constraints

---

## 🔗 API Integration

The frontend communicates with the backend via:
- REST API endpoints (configured in `/constants/endpoints.ts`)
- Supabase for real-time database sync and authentication
- Firebase for push notifications

See `/lib/api.ts` for the centralized API client implementation.

---

## 📝 Environment Setup

**Frontend** (.env or app.json):
- `EXPO_PUBLIC_SUPABASE_URL` - Supabase project URL
- `EXPO_PUBLIC_SUPABASE_ANON_KEY` - Supabase public key
- API endpoint configurations

**Backend** (.env):
- `DATABASE_URL` - PostgreSQL connection string
- `FIREBASE_CREDENTIALS` - Firebase admin SDK JSON
- `JWT_SECRET` - Secret key for JWT tokens
- `FCM_CREDENTIALS` - Firebase Cloud Messaging credentials
- `RESEND_API_KEY` - Email service API key

---

## 📦 Project Dependencies Summary

### Frontend Highlights
- React 18.2.0
- React Native 0.74.5
- Expo 51.0.20
- TypeScript 5.3.3
- Tailwind CSS
- Zustand (state management)

### Backend Highlights
- FastAPI 0.110.0+
- SQLAlchemy 2.0.0+
- PostgreSQL (via asyncpg)
- Firebase Admin SDK
- Cryptography library
- Pytest for testing

---

## 🎯 Summary

SafePulse is a **full-stack mobile/web application** with:
- ✅ Modern React Native/Expo frontend with TypeScript
- ✅ Python FastAPI backend with async support
- ✅ Secure authentication and encryption
- ✅ Real-time notifications via Firebase
- ✅ Responsive UI with adaptive navigation
- ✅ Comprehensive alert and contact management
- ✅ Data masking and privacy protection
- ✅ QR-based card sharing system
- ✅ Docker deployment ready
- ✅ Full test coverage setup

This is a production-ready application focused on emergency alerting and secure personal information management.

---

**Last Updated**: 2026-06-11
