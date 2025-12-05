# switch/atm_switch_server.py
# Small TCP switch server that accepts JSON lines (ISO-like requests).
import socketserver
import json
from atm.core_bank import CoreBank
from atm.iso_switch import IsoSwitch

class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        data = self.rfile.readline().strip()
        try:
            req = json.loads(data.decode())
        except Exception:
            self.wfile.write(b'{"rcode":"96","message":"bad request"}\n')
            return
        resp = self.server.switch.authorize(
            req.get('pan'),
            req.get('pin'),
            req.get('txn'),
            amount=req.get('amount') or 0.0,
            to_account=req.get('to')
        )
        self.wfile.write((json.dumps(resp) + '\n').encode())

if __name__ == '__main__':
    core = CoreBank(db_path='database/users.csv', ledger_path='database/ledger.log')
    switch = IsoSwitch(core)
    server = socketserver.ThreadingTCPServer(('localhost', 5000), Handler)
    server.core = core
    server.switch = switch
    print('Switch server running on 0.0.0.0:5000')
    server.serve_forever()
