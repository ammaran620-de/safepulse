import logging
from typing import List
import httpx
from backend.config import settings

logger = logging.getLogger("safepulse.resend")


# ── HTML EMAIL BUILDERS ────────────────────────────────────────────────────────

def build_message_html(person_name: str, message: str) -> str:
    """
    Email the guardian receives when a stranger sends a message.
    RULE: Never includes any email address — not the guardian's, not the stranger's.
    The stranger's identity only appears if they wrote it in the message body.
    """
    safe_name = person_name.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    safe_msg = (
        message
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('\n', '<br>')
    )
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="margin:0;padding:0;background:#F1F5F9;font-family:Arial,sans-serif;">
<div style="max-width:560px;margin:32px auto;background:#fff;border-radius:16px;overflow:hidden;border:1px solid #E2E8F0;">
  <div style="background:linear-gradient(135deg,#1B4FD8,#0F2A6B);padding:28px 24px;">
    <p style="color:rgba(255,255,255,.7);font-size:11px;margin:0 0 4px;letter-spacing:1px;text-transform:uppercase;">SafePulse Emergency System</p>
    <h1 style="color:#fff;font-size:20px;margin:0;">Emergency Message</h1>
  </div>
  <div style="padding:28px 24px;">
    <p style="color:#475569;font-size:15px;margin:0 0 20px;line-height:1.6;">
      Someone found <strong style="color:#0F172A;">{safe_name}</strong> and sent you this message:
    </p>
    <div style="background:#F8FAFF;border-left:4px solid #1B4FD8;padding:16px 20px;border-radius:0 12px 12px 0;margin:0 0 20px;">
      <p style="color:#0F172A;font-size:15px;line-height:1.7;margin:0;">{safe_msg}</p>
    </div>
    <p style="color:#94A3B8;font-size:13px;margin:0;">Please respond as soon as possible.</p>
  </div>
  <div style="background:#F8FAFF;padding:16px 24px;border-top:1px solid #E2E8F0;text-align:center;">
    <p style="color:#94A3B8;font-size:11px;margin:0;">
      🔒 Sent via SafePulse. Contact details are always encrypted. · safepulse.app
    </p>
  </div>
</div>
</body></html>"""


def build_callback_html(person_name: str, stranger_phone: str) -> str:
    """
    Email the guardian receives when a stranger requests a callback.
    Shows the stranger's phone (they provided it intentionally).
    Does NOT show the guardian's email or any other private info.
    """
    safe_name = person_name.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    safe_phone = stranger_phone.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="margin:0;padding:0;background:#F1F5F9;font-family:Arial,sans-serif;">
<div style="max-width:560px;margin:32px auto;background:#fff;border-radius:16px;overflow:hidden;border:1px solid #E2E8F0;">
  <div style="background:linear-gradient(135deg,#1B4FD8,#0F2A6B);padding:28px 24px;">
    <p style="color:rgba(255,255,255,.7);font-size:11px;margin:0 0 4px;letter-spacing:1px;text-transform:uppercase;">SafePulse Emergency System — URGENT</p>
    <h1 style="color:#fff;font-size:20px;margin:0;">Call Requested</h1>
  </div>
  <div style="padding:28px 24px;">
    <p style="color:#475569;font-size:15px;margin:0 0 20px;line-height:1.6;">
      Someone found <strong style="color:#0F172A;">{safe_name}</strong> and needs you to call them back.
    </p>
    <div style="background:#ECFDF5;border:1px solid #A7F3D0;padding:20px 24px;border-radius:12px;margin:0 0 20px;text-align:center;">
      <p style="color:#065F46;font-size:12px;margin:0 0 8px;text-transform:uppercase;letter-spacing:.5px;">Call them back at</p>
      <p style="color:#059669;font-size:28px;font-weight:700;margin:0;letter-spacing:1px;">{safe_phone}</p>
    </div>
    <p style="color:#DC2626;font-size:14px;font-weight:600;margin:0 0 8px;">⚠ Please call as soon as possible.</p>
  </div>
  <div style="background:#F8FAFF;padding:16px 24px;border-top:1px solid #E2E8F0;text-align:center;">
    <p style="color:#94A3B8;font-size:11px;margin:0;">🔒 Sent via SafePulse · safepulse.app</p>
  </div>
</div>
</body></html>"""


def build_location_html(person_name: str, maps_url: str, lat: float, lng: float) -> str:
    """
    Email the guardian receives when a stranger shares GPS location.
    """
    safe_name = person_name.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    safe_url = maps_url.replace('"', '%22')
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="margin:0;padding:0;background:#F1F5F9;font-family:Arial,sans-serif;">
<div style="max-width:560px;margin:32px auto;background:#fff;border-radius:16px;overflow:hidden;border:1px solid #E2E8F0;">
  <div style="background:linear-gradient(135deg,#1B4FD8,#0F2A6B);padding:28px 24px;">
    <p style="color:rgba(255,255,255,.7);font-size:11px;margin:0 0 4px;letter-spacing:1px;text-transform:uppercase;">SafePulse Emergency System</p>
    <h1 style="color:#fff;font-size:20px;margin:0;">Emergency Location Shared</h1>
  </div>
  <div style="padding:28px 24px;">
    <p style="color:#475569;font-size:15px;margin:0 0 20px;line-height:1.6;">
      Someone shared <strong style="color:#0F172A;">{safe_name}</strong>'s location with you.
    </p>
    <a href="{safe_url}" style="display:block;background:#FFFBEB;border:1px solid #FDE68A;padding:20px 24px;border-radius:12px;margin:0 0 20px;text-decoration:none;text-align:center;">
      <p style="color:#92400E;font-size:12px;margin:0 0 8px;text-transform:uppercase;letter-spacing:.5px;">📍 Tap to open Google Maps</p>
      <p style="color:#D97706;font-size:16px;font-weight:600;margin:0;">{lat:.5f}° N, {lng:.5f}° E</p>
    </a>
  </div>
  <div style="background:#F8FAFF;padding:16px 24px;border-top:1px solid #E2E8F0;text-align:center;">
    <p style="color:#94A3B8;font-size:11px;margin:0;">🔒 Sent via SafePulse · safepulse.app</p>
  </div>
</div>
</body></html>"""


# ── RESEND SERVICE ─────────────────────────────────────────────────────────────

class ResendService:
    """
    Email relay via Resend API.

    CRITICAL PRIVACY RULES:
    - FROM: Always SafePulse. Never the stranger's email.
    - TO:   Guardian's real email — used by Resend for delivery only.
            Never returned in any API response. Never logged with PII.
    - REPLY-TO: SafePulse — guardian cannot accidentally reply to stranger.

    The TO field appearing in the guardian's own inbox is NORMAL and UNAVOIDABLE.
    That is how email works. The privacy guarantee is that the stranger never
    sees it and it is never in any API response.
    """

    def __init__(self):
        self.api_key = settings.RESEND_API_KEY
        self.from_email = settings.RESEND_FROM_EMAIL
        self.from_name = settings.RESEND_FROM_NAME
        self.api_url = "https://api.resend.com/emails"

    @property
    def _from_header(self) -> str:
        return f"{self.from_name} <{self.from_email}>"

    @property
    def _is_demo_mode(self) -> bool:
        return not self.api_key or self.api_key.strip() == "" or self.api_key.startswith("re_your")

    async def send_email(self, to_emails: List[str], subject: str, html_content: str) -> bool:
        """
        Sends an email to one or more guardian addresses.
        FROM is always SafePulse. REPLY-TO is always SafePulse.
        """
        if not to_emails:
            logger.warning("[RESEND] No recipient emails provided.")
            return False

        if self._is_demo_mode:
            logger.info("[RESEND] [DEMO MODE] Email would be sent:")
            logger.info(f"  From:     {self._from_header}")
            logger.info(f"  To:       [REDACTED — {len(to_emails)} recipient(s)]")
            logger.info(f"  Reply-To: {self.from_email}")
            logger.info(f"  Subject:  {subject}")
            return True

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            # FROM: Always SafePulse — the guardian sees this brand, not the stranger
            "from": self._from_header,

            # TO: Guardian's real email — Resend uses this for delivery
            # This is the guardian's OWN inbox; seeing their own email in TO is normal
            "to": to_emails,

            # REPLY-TO: SafePulse — prevents guardian from accidentally replying to stranger
            "reply_to": self.from_email,

            "subject": subject,
            "html": html_content,
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(self.api_url, json=payload, headers=headers)
                if response.status_code in (200, 201):
                    data = response.json()
                    logger.info(f"[RESEND] Email delivered | id={data.get('id')} | recipients={len(to_emails)}")
                    return True
                else:
                    logger.error(f"[RESEND] Failed: {response.status_code} — {response.text}")
                    return False
        except Exception as e:
            logger.error(f"[RESEND] Exception calling API: {e}")
            return False


resend_service = ResendService()
