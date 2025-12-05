# security/hsm_mock.py
from security.aes_encrypt import DEFAULT_KEY, encrypt_pin_block, decrypt_pin_block

class HsmMock:
    """
    Very small HSM mock for demo:
    - Holds symmetric key
    - Can encrypt a PIN block and decrypt it back
    Note: This is educational only—not secure for production.
    """
    def __init__(self, key: bytes = DEFAULT_KEY):
        self.key = key

    def encrypt_pin(self, pin_plaintext: str) -> str:
        pb = pin_plaintext.encode()
        return encrypt_pin_block(self.key, pb)

    def decrypt_pin(self, token: str) -> str:
        return decrypt_pin_block(self.key, token).decode()
