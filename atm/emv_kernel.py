import random
import time

def generate_arqc(card_pan: str) -> str:
    """
    Return a mock ARQC (Authorization Request Cryptogram).
    Real ARQC uses symmetric keys and transaction data.
    """
    # 8 hex chars random (demo)
    return ''.join(random.choice('0123456789ABCDEF') for _ in range(8))

def verify_arqc(arqc: str) -> bool:
    """
    Mock verify (always true in demo).
    In a real system issuer validates using shared key.
    """
    return True

def get_emv_track2(card_pan: str) -> str:
    """
    Mock track2 data builder (PAN=expiry + discretionary)
    """
    expiry = '2512'  # YYMM
    discretionary = '000000000000'  # dummy
    return f"{card_pan}={expiry}{discretionary}"

def card_is_expired(expiry_str: str) -> bool:
    """Expiry format MM/YY or MM/YYYY - simple check (demo)"""
    try:
        if '/' in expiry_str:
            mm, yy = expiry_str.split('/')
            yy = yy if len(yy) == 4 else ('20' + yy)
            exp_ts = time.mktime((int(yy), int(mm), 1, 0, 0, 0, 0, 0, 0))
            return time.time() > exp_ts
    except Exception:
        return False
    return False
