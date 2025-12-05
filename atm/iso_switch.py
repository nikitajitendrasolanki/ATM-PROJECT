import time
import random
import json
import os
from typing import Optional

class IsoSwitch:
    def __init__(self, core_bank, trace_path: str = 'database/switch_trace.log'):
        self.core = core_bank
        self.trace_path = trace_path
        os.makedirs(os.path.dirname(self.trace_path), exist_ok=True)

    def authorize(self,
                  pan: str,
                  pin: Optional[str],
                  txn_type: str,
                  amount: float = 0.0,
                  to_account: Optional[str] = None) -> dict:
        """
        Simulate receiving an ISO request and routing to core banking.
        - pan: card/account number (string)
        - pin: plaintext PIN (string) or None
        - txn_type: 'balance_inquiry' | 'withdraw' | 'deposit' | 'transfer'
        - amount: float amount for transactions
        - to_account: destination account for transfers
        Returns a dict containing at least 'rcode' and 'message' and other fields.
        """
        mti = '0200'  # financial request (simplified)
        stan = self._generate_stan()
        timestamp = time.time()

        request = {
            'mti': mti,
            'stan': stan,
            'pan': pan,
            'txn': txn_type,
            'amount': float(amount),
            'to_account': to_account,
            'time': timestamp
        }

        # If PIN provided, verify first (core returns (ok, message))
        if pin is not None:
            try:
                ok, msg = self.core.verify_pin(pan, pin)
            except Exception as e:
                resp = {'rcode': '96', 'message': f'Verify error: {e}'}
                self._trace(request, resp)
                return resp

            if not ok:
                resp = {'rcode': '55', 'message': msg}  # 55 = wrong PIN
                self._trace(request, resp)
                return resp

        # Route transaction to core banking
        try:
            if txn_type == 'balance_inquiry':
                resp = self.core.balance_inquiry(pan)
            elif txn_type == 'withdraw':
                resp = self.core.withdraw(pan, amount)
            elif txn_type == 'deposit':
                resp = self.core.deposit(pan, amount)
            elif txn_type == 'transfer':
                resp = self.core.transfer(pan, to_account, amount)
            else:
                resp = {'rcode': '96', 'message': 'Unsupported txn'}
        except Exception as e:
            resp = {'rcode': '96', 'message': f'Processing error: {e}'}

        # Trace the ISO-like request/response
        self._trace(request, resp)
        return resp

    def _generate_stan(self) -> int:
        """Generate a simple 6-digit STAN (System Trace Audit Number)."""
        return random.randint(100000, 999999)

    def _trace(self, request: dict, response: dict) -> None:
        """Append a JSON line to the switch trace log for auditing/debugging."""
        entry = {
            'timestamp': time.time(),
            'request': request,
            'response': response
        }
        try:
            with open(self.trace_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry) + '\n')
        except Exception:
            # Don't crash the switch for tracing failures; keep silent.
            pass