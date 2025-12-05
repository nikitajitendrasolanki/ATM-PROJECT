import csv
import os
import threading
from datetime import datetime
from atm.utils import hash_pin

class CoreBank:
    def __init__(self, db_path='database/users.csv', ledger_path='database/ledger.log'):
        self.db_path = db_path
        self.ledger_path = ledger_path
        self.lock = threading.Lock()
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        if not os.path.exists(db_path):
            with open(db_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['account_no', 'name', 'pin_hash', 'cvv', 'expiry', 'balance', 'locked', 'failed_attempts'])

    def _read_users(self):
        users = []
        with open(self.db_path, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                row['balance'] = float(row['balance'])
                row['locked'] = row['locked'] in ('True', 'true', '1')
                row['failed_attempts'] = int(row.get('failed_attempts', 0))
                users.append(row)
        return users

    def _write_users(self, users):
        with open(self.db_path, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['account_no', 'name', 'pin_hash', 'cvv', 'expiry', 'balance', 'locked', 'failed_attempts']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for u in users:
                writer.writerow({
                    'account_no': u['account_no'],
                    'name': u['name'],
                    'pin_hash': u['pin_hash'],
                    'cvv': u.get('cvv','000'),
                    'expiry': u.get('expiry','12/30'),
                    'balance': f"{u['balance']:.2f}",
                    'locked': str(u['locked']),
                    'failed_attempts': str(u.get('failed_attempts', 0))
                })

    def _find_user(self, pan):
        users = self._read_users()
        for u in users:
            if u['account_no'] == pan:
                return u
        return None

    def _update_user(self, user):
        users = self._read_users()
        for i, u in enumerate(users):
            if u['account_no'] == user['account_no']:
                users[i] = user
                self._write_users(users)
                return True
        return False

    def _log(self, entry):
        os.makedirs(os.path.dirname(self.ledger_path), exist_ok=True)
        with self.lock:
            with open(self.ledger_path, 'a', encoding='utf-8') as f:
                f.write(f"{datetime.utcnow().isoformat()} | {entry}\n")

    # Business ops
    def verify_pin(self, pan, pin):
        u = self._find_user(pan)
        if not u:
            return False, 'Account not found'
        if u['locked']:
            return False, 'Account locked'
        if hash_pin(pin) == u['pin_hash']:
            u['failed_attempts'] = 0
            self._update_user(u)
            return True, 'OK'
        else:
            u['failed_attempts'] = u.get('failed_attempts', 0) + 1
            if u['failed_attempts'] >= 3:
                u['locked'] = True
            self._update_user(u)
            return False, 'Invalid PIN'

    def balance_inquiry(self, pan):
        u = self._find_user(pan)
        if not u:
            return {'rcode': '14', 'message': 'Account not found'}
        if u['locked']:
            return {'rcode': '75', 'message': 'Account locked'}
        return {'rcode': '00', 'message': 'OK', 'balance': u['balance'], 'account': u}

    def withdraw(self, pan, amount):
        u = self._find_user(pan)
        if not u:
            return {'rcode': '14', 'message': 'Account not found'}
        if u['locked']:
            return {'rcode': '75', 'message': 'Account locked'}
        if amount <= 0:
            return {'rcode': '13', 'message': 'Invalid amount'}
        if amount > u['balance']:
            return {'rcode': '51', 'message': 'Insufficient funds'}
        u['balance'] -= amount
        self._update_user(u)
        self._log(f"WITHDRAW {pan} -{amount:.2f} => {u['balance']:.2f}")
        return {'rcode': '00', 'message': 'Approved', 'balance': u['balance']}

    def deposit(self, pan, amount):
        u = self._find_user(pan)
        if not u:
            return {'rcode': '14', 'message': 'Account not found'}
        if amount <= 0:
            return {'rcode': '13', 'message': 'Invalid amount'}
        u['balance'] += amount
        self._update_user(u)
        self._log(f"DEPOSIT {pan} +{amount:.2f} => {u['balance']:.2f}")
        return {'rcode': '00', 'message': 'Accepted', 'balance': u['balance']}

    def transfer(self, pan_from, pan_to, amount):
        u_from = self._find_user(pan_from)
        u_to = self._find_user(pan_to)
        if not u_from:
            return {'rcode': '14', 'message': 'Source not found'}
        if not u_to:
            return {'rcode': '14', 'message': 'Destination not found'}
        if amount <= 0:
            return {'rcode': '13', 'message': 'Invalid amount'}
        if amount > u_from['balance']:
            return {'rcode': '51', 'message': 'Insufficient funds'}
        u_from['balance'] -= amount
        u_to['balance'] += amount
        self._update_user(u_from)
        self._update_user(u_to)
        self._log(f"TRANSFER {pan_from} -> {pan_to} {amount:.2f}")
        return {'rcode': '00', 'message': 'Transfer done', 'balance': u_from['balance']}