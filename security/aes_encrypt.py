# security/aes_encrypt.py
from atm.utils import aes_encrypt_bytes, aes_decrypt_bytes
import os, base64

# Demo: 32 byte key (AES-256). In production use proper key management/HSM.
DEFAULT_KEY = b"\x00" * 32

def encrypt_pin_block(key: bytes, pin_block: bytes) -> str:
    iv = os.urandom(16)
    ct = aes_encrypt_bytes(key, iv, pin_block)
    return base64.b64encode(iv + ct).decode()

def decrypt_pin_block(key: bytes, token: str) -> bytes:
    raw = base64.b64decode(token)
    iv, ct = raw[:16], raw[16:]
    return aes_decrypt_bytes(key, iv, ct)
