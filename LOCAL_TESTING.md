# Local Testing on a Real Phone (ngrok)

By default, the backend runs at `http://localhost:8000` and the frontend at
`http://localhost:8081`. These addresses only work in the browser on the same
machine. To test the QR code scan flow on a real phone (or share the app with
another device), you need a public HTTPS tunnel.

---

## Quick Setup with ngrok

### 1. Install ngrok (free tier — no credit card)

```bash
npm install -g ngrok
# or download from https://ngrok.com/download
```

Sign up at [ngrok.com](https://ngrok.com) (free) and run:

```bash
ngrok config add-authtoken <your-authtoken>
```

### 2. Tunnel the backend

```bash
ngrok http 8000
```

ngrok will print something like:

```
Forwarding  https://abc123.ngrok-free.app -> http://localhost:8000
```

Copy that HTTPS URL (e.g. `https://abc123.ngrok-free.app`).

### 3. Update your `.env`

In the **root** `.env`, change these two lines:

```env
EXPO_PUBLIC_API_URL=https://abc123.ngrok-free.app
APP_URL=https://abc123.ngrok-free.app
```

> `APP_URL` is used by the backend's `/qr` endpoint to build the QR code URL.
> Set it to the ngrok URL so scanned QR codes point to your live backend.

If you also want the card page to be publicly reachable on the phone (not just
the API), you need a second tunnel for the frontend:

```bash
ngrok http 8081
```

Then set `EXPO_PUBLIC_APP_URL` to that second URL and update `APP_URL` to match.

### 4. Restart everything

```powershell
# Terminal 1 — backend
python -m backend.main

# Terminal 2 — frontend
npm run web
```

### 5. Regenerate the QR code

After changing `APP_URL`, the old QR code still points to localhost. Go to the
**QR screen** in the app and tap **Regenerate QR**. The new QR code will encode
the ngrok URL.

### 6. Scan on your phone

Scan the new QR code with your phone's camera. It will open the card page via
ngrok → frontend → backend, and any message/callback/location action will
actually deliver an email via Resend.

---

## Notes

- ngrok free tier URLs change every time you restart ngrok. Regenerate the QR
  after each ngrok restart.
- The Resend sandbox (`onboarding@resend.dev` from address) only delivers to
  the verified Resend account owner's email. Use your own email as the emergency
  contact email during local testing.
- FCM push notifications require a Firebase service account JSON. Until that is
  configured, push notifications log in demo mode but emails still deliver.

---

## Resend Sandbox Limitation

Resend's free tier requires a verified sender domain for sending to arbitrary
addresses. During development with `RESEND_FROM_EMAIL=onboarding@resend.dev`,
Resend can **only deliver to the email address associated with your Resend
account**. This is a Resend sandbox restriction, not a SafePulse bug.

To test email delivery end-to-end locally:
- Add your own email (the one you signed up to Resend with) as the emergency
  contact email when creating contacts.
- Once you have a verified domain (e.g. `safepulse.app`), update
  `RESEND_FROM_EMAIL` in `backend/.env` and emails will deliver to any address.

---

## Firebase FCM Setup (Optional — Push Notifications)

1. Go to [console.firebase.google.com](https://console.firebase.google.com)
2. Create a project (free tier)
3. Go to **Project Settings → Service Accounts → Generate New Private Key**
4. Save the downloaded JSON as `firebase-service-account.json` in the project root
5. Update `backend/.env`:
   ```env
   FIREBASE_CREDENTIALS_JSON=./firebase-service-account.json
   ```
6. Restart the backend — the health check at `/health` will show `"fcm": true`
