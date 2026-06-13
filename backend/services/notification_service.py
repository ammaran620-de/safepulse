import asyncio
import logging
from typing import List
from uuid import UUID
from sqlalchemy import select
from backend.database import async_session
from backend.models.auth import FCMToken
from backend.services.resend_service import (
    resend_service,
    build_message_html,
    build_callback_html,
    build_location_html,
)
from backend.services.fcm_service import fcm_service

logger = logging.getLogger("safepulse.notifications")


class NotificationService:

    async def _get_user_tokens(self, user_id: UUID) -> List[str]:
        """Fetch all registered FCM tokens for a user from the database."""
        try:
            async with async_session() as session:
                stmt = select(FCMToken.token).where(FCMToken.user_id == user_id)
                result = await session.execute(stmt)
                tokens = [row[0] for row in result.all()]
                return tokens
        except Exception as e:
            logger.error(f"Error fetching FCM tokens for user {user_id}: {e}")
            return []

    async def notify_message(
        self,
        user_id: UUID,
        recipient_emails: List[str],
        message: str,
        person_name: str,
    ) -> None:
        """
        Send a message notification via Resend Email + FCM Push simultaneously.

        EMAIL PRIVACY RULES:
        - FROM: SafePulse Emergency <noreply@safepulse.app>   ← always
        - TO:   guardian's real email (Resend uses it for delivery; NOT in response)
        - REPLY-TO: noreply@safepulse.app                     ← always
        - The stranger's identity is never in the email unless they wrote it in message body
        """
        subject = f"Emergency Message for {person_name} via SafePulse"
        html_content = build_message_html(person_name, message)

        tokens = await self._get_user_tokens(user_id)

        tasks = [
            resend_service.send_email(recipient_emails, subject, html_content)
        ]
        if tokens:
            push_body = (
                f"Message for {person_name}: {message[:60]}..."
                if len(message) > 60
                else f"Message for {person_name}: {message}"
            )
            tasks.append(
                asyncio.to_thread(
                    fcm_service.send_push,
                    tokens,
                    "Emergency Message Alert",
                    push_body,
                    {"type": "message", "user_id": str(user_id)},
                )
            )

        await asyncio.gather(*tasks, return_exceptions=True)

    async def notify_callback(
        self,
        user_id: UUID,
        recipient_emails: List[str],
        stranger_phone: str,
        person_name: str,
    ) -> None:
        """
        Send a callback request notification via Resend Email + FCM Push simultaneously.
        The stranger's phone is shown (they provided it intentionally).
        The guardian's email is used only for Resend delivery — never returned to stranger.
        """
        subject = f"URGENT: Callback Requested for {person_name} via SafePulse"
        html_content = build_callback_html(person_name, stranger_phone)

        tokens = await self._get_user_tokens(user_id)

        tasks = [
            resend_service.send_email(recipient_emails, subject, html_content)
        ]
        if tokens:
            tasks.append(
                asyncio.to_thread(
                    fcm_service.send_push,
                    tokens,
                    "Callback Request Received",
                    f"Please call back helper at {stranger_phone} for {person_name}.",
                    {"type": "callback", "phone": stranger_phone, "user_id": str(user_id)},
                )
            )

        await asyncio.gather(*tasks, return_exceptions=True)

    async def notify_location(
        self,
        user_id: UUID,
        recipient_emails: List[str],
        lat: float,
        lng: float,
        maps_url: str,
        person_name: str,
    ) -> None:
        """
        Send a location notification via Resend Email + FCM Push simultaneously.
        """
        subject = f"Emergency Location Shared — {person_name}"
        html_content = build_location_html(person_name, maps_url, lat, lng)

        tokens = await self._get_user_tokens(user_id)

        tasks = [
            resend_service.send_email(recipient_emails, subject, html_content)
        ]
        if tokens:
            tasks.append(
                asyncio.to_thread(
                    fcm_service.send_push,
                    tokens,
                    f"Emergency Location — {person_name}",
                    "Tap to open Google Maps",
                    {
                        "type": "location",
                        "lat": str(lat),
                        "lng": str(lng),
                        "maps_url": maps_url,
                        "user_id": str(user_id),
                    },
                )
            )

        await asyncio.gather(*tasks, return_exceptions=True)


notification_service = NotificationService()
