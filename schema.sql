-- SafePulse — Complete Supabase Schema
-- Run this ONCE in: Supabase Dashboard → SQL Editor → New Query → Run
-- This script is idempotent — safe to run multiple times.

-- ── EXTENSIONS ────────────────────────────────────────────────────────────────
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ── TABLES ────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.users (
  id              UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  auth_id         UUID REFERENCES auth.users(id) ON DELETE CASCADE UNIQUE NOT NULL,
  name            TEXT NOT NULL,
  blood_group     TEXT DEFAULT 'Unknown'
                  CHECK (blood_group IN ('A+','A-','B+','B-','O+','O-','AB+','AB-','Unknown')),
  medical_notes   TEXT DEFAULT '',
  profile_photo   TEXT,
  qr_unique_id    TEXT UNIQUE NOT NULL,
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.emergency_contacts (
  id               UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id          UUID REFERENCES public.users(id) ON DELETE CASCADE NOT NULL,
  name             TEXT NOT NULL,
  relation         TEXT NOT NULL
    CHECK (relation IN ('Mother','Father','Guardian','Sibling','Doctor','Friend','Other')),
  -- Contacts are stored AES-256-GCM encrypted. The raw email/phone are NEVER stored.
  encrypted_email  TEXT NOT NULL,
  encrypted_phone  TEXT NOT NULL,
  order_index      INTEGER NOT NULL DEFAULT 0,
  created_at       TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.alerts (
  id              UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id         UUID REFERENCES public.users(id) ON DELETE CASCADE NOT NULL,
  alert_type      TEXT NOT NULL
    CHECK (alert_type IN ('scan','message','callback','location')),
  location_lat    DOUBLE PRECISION,
  location_lng    DOUBLE PRECISION,
  -- stranger_note stores the message text (not an email address)
  stranger_note   TEXT,
  -- stranger_phone stores the phone the stranger voluntarily provided for callback
  stranger_phone  TEXT,
  stranger_ip     TEXT,
  is_read         BOOLEAN DEFAULT FALSE,
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.fcm_tokens (
  id          UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id     UUID REFERENCES public.users(id) ON DELETE CASCADE NOT NULL,
  token       TEXT NOT NULL,
  platform    TEXT NOT NULL CHECK (platform IN ('android','ios','web')),
  created_at  TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(user_id, token)
);

-- ── INDEXES ───────────────────────────────────────────────────────────────────
-- QR lookup is the most frequent query — must be fast
CREATE INDEX IF NOT EXISTS idx_users_qr         ON public.users(qr_unique_id);
CREATE INDEX IF NOT EXISTS idx_users_auth       ON public.users(auth_id);
CREATE INDEX IF NOT EXISTS idx_alerts_user      ON public.alerts(user_id);
CREATE INDEX IF NOT EXISTS idx_alerts_created   ON public.alerts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_contacts_user    ON public.emergency_contacts(user_id);
CREATE INDEX IF NOT EXISTS idx_contacts_order   ON public.emergency_contacts(user_id, order_index);

-- ── ROW LEVEL SECURITY ────────────────────────────────────────────────────────
-- RLS enabled on all tables. The backend uses the service_role key which bypasses
-- RLS. The anon/frontend key only needs very limited access (auth flow).
ALTER TABLE public.users              ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.emergency_contacts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.alerts             ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.fcm_tokens         ENABLE ROW LEVEL SECURITY;

-- ── TRIGGER: auto-update updated_at ──────────────────────────────────────────
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_users_updated_at ON public.users;
CREATE TRIGGER trg_users_updated_at
  BEFORE UPDATE ON public.users
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();
