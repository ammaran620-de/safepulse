import os
import base64
import logging
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from backend.config import settings

logger = logging.getLogger("safepulse.encryption")

class EncryptionService:
    """
    AES-256-GCM encryption service.

    Key format: 64-char hex string (= 32 bytes).
    Generate once with:  python -c "import os; print(os.urandom(32).hex())"

    Storage format: base64(nonce[12 bytes] + ciphertext)
    The 12-byte nonce is randomly generated per encrypt call and prepended.
    """

    def __init__(self):
        self._key: bytes = self._load_key()

    def _load_key(self) -> bytes:
        key_hex = settings.ENCRYPTION_KEY
        # Support both Fernet-style base64 keys (legacy) and hex keys
        # We expect a 64-char hex string for AES-256-GCM (32 bytes = 64 hex chars)
        if len(key_hex) >= 64:
            try:
                return bytes.fromhex(key_hex[:64])
            except ValueError:
                pass
        # Fallback: if it looks like a base64 Fernet key, hash it to 32 bytes
        # This prevents crashes but means old data won't decrypt — expected in dev
        import hashlib
        logger.warning(
            "[ENCRYPTION] ENCRYPTION_KEY is not a valid 64-char hex string. "
            "Using derived key. Re-enter contacts after restarting."
        )
        return hashlib.sha256(key_hex.encode()).digest()

    def encrypt(self, plaintext: str) -> str:
        """
        Encrypts plaintext using AES-256-GCM.
        Returns base64-encoded string of: nonce(12 bytes) + ciphertext.
        """
        if not plaintext:
            return ""
        aesgcm = AESGCM(self._key)
        nonce = os.urandom(12)  # 96-bit nonce, unique per call
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        return base64.b64encode(nonce + ciphertext).decode("ascii")

    def decrypt(self, encrypted: str) -> str:
        """
        Decrypts a string produced by encrypt().
        Returns the original plaintext.
        """
        if not encrypted:
            return ""
        try:
            raw = base64.b64decode(encrypted.encode("ascii"))
            nonce = raw[:12]
            ciphertext = raw[12:]
            aesgcm = AESGCM(self._key)
            plaintext = aesgcm.decrypt(nonce, ciphertext, None)
            return plaintext.decode("utf-8")
        except Exception as e:
            logger.error(f"[ENCRYPTION] Decryption failed: {e}")
            return "Decryption Error"


encryption_service = EncryptionService()
