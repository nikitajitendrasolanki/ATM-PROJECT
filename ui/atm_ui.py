# ui/atm_ui.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QStackedWidget,
    QLineEdit, QGridLayout, QMessageBox, QInputDialog
)
from PyQt6.QtCore import Qt
from atm.card_reader import CardReader
from atm.pin_pad import PinPad


class AtmApp(QWidget):
    def __init__(self, switch, theme='neutral'):
        super().__init__()
        self.switch = switch
        self.setWindowTitle('Neutral ATM - Professional')
        self.resize(420, 620)

        # Apply theme
        self.apply_theme(theme)

        # Core components
        self.card_reader = CardReader()
        self.pin_pad = PinPad()
        self.stack = QStackedWidget()

        # Screens
        self.welcome = self._build_welcome()
        self.pin_screen = self._build_pin()
        self.menu = self._build_menu()

        # Add screens
        self.stack.addWidget(self.welcome)
        self.stack.addWidget(self.pin_screen)
        self.stack.addWidget(self.menu)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.stack)
        self.setLayout(layout)

    # ---------------- Theme ----------------
    def apply_theme(self, theme_name='neutral'):
        try:
            with open(f'ui/themes/{theme_name}.qss', 'r') as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"Failed to load theme '{theme_name}': {e}")

    # ---------------- Welcome Screen ----------------
    def _build_welcome(self):
        w = QWidget()
        v = QVBoxLayout()

        lbl = QLabel('Welcome — Insert Card (Simulated)')
        lbl.setObjectName('title')
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(lbl)

        btn = QPushButton('Insert Dummy Card')
        btn.setFixedSize(200, 50)
        btn.clicked.connect(self._on_insert)
        v.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        w.setLayout(v)
        return w

    # ---------------- Card Insert ----------------
    def _on_insert(self):
        self.current_card = self.card_reader.insert_card()
        card_info = self.current_card
        msg = (
            f"Cardholder: {card_info['name']}\n"
            f"Card Number: **** **** **** {card_info['pan'][-4:]}\n"
            f"Expiry: {card_info['expiry']}\n\n"
            "Proceed with transaction?"
        )
        reply = QMessageBox.question(
            self, 'Card Inserted', msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.stack.setCurrentWidget(self.pin_screen)
            self.pin_display.clear()
            self.pin_pad.reset()
        else:
            self.card_reader.eject_card()
            self.stack.setCurrentWidget(self.welcome)

    # ---------------- PIN Screen ----------------
    def _build_pin(self):
        w = QWidget()
        v = QVBoxLayout()

        lbl = QLabel('Enter PIN')
        lbl.setObjectName('subtitle')
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(lbl)

        self.pin_display = QLineEdit()
        self.pin_display.setEchoMode(QLineEdit.EchoMode.Password)
        self.pin_display.setReadOnly(True)
        v.addWidget(self.pin_display)

        pad = self.pin_pad
        pad.pin_entered.connect(self._on_pin)
        pad.pin_changed.connect(self._update_pin_display)
        v.addWidget(pad)

        # Optional: Cancel button
        cancel_btn = QPushButton('Cancel')
        cancel_btn.clicked.connect(self._cancel_pin)
        v.addWidget(cancel_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        w.setLayout(v)
        return w

    def _update_pin_display(self, length):
        self.pin_display.setText('*' * length)

    def _cancel_pin(self):
        self.pin_display.clear()
        self.pin_pad.reset()
        self.stack.setCurrentWidget(self.welcome)
        self.card_reader.eject_card()

    def _on_pin(self, pin: str):
        pan = self.current_card['pan']
        resp = self.switch.authorize(pan, pin, 'balance_inquiry', amount=0)
        if resp.get('rcode') == '00':
            QMessageBox.information(self, 'Success', 'PIN OK — Welcome')
            self.current_account = resp.get('account')
            self.stack.setCurrentWidget(self.menu)
            self.pin_display.clear()
            self.pin_pad.reset()
        else:
            QMessageBox.warning(self, 'Denied', resp.get('message', 'Denied'))
            self.pin_display.clear()
            self.pin_pad.reset()
            if resp.get('rcode') == '75':  # blocked card
                self.stack.setCurrentWidget(self.welcome)
                self.card_reader.eject_card()

    # ---------------- Main Menu ----------------
    def _build_menu(self):
        w = QWidget()
        g = QGridLayout()

        b1 = QPushButton('Balance')
        b2 = QPushButton('Withdraw')
        b3 = QPushButton('Deposit')
        b4 = QPushButton('Transfer')
        b5 = QPushButton('Eject Card')

        b1.clicked.connect(self._balance)
        b2.clicked.connect(self._withdraw)
        b3.clicked.connect(self._deposit)
        b4.clicked.connect(self._transfer)
        b5.clicked.connect(self._eject)

        g.addWidget(b1, 0, 0)
        g.addWidget(b2, 0, 1)
        g.addWidget(b3, 1, 0)
        g.addWidget(b4, 1, 1)
        g.addWidget(b5, 2, 0, 1, 2)

        w.setLayout(g)
        return w

    # ---------------- Transactions ----------------
    def _get_amount(self, title):
        amount, ok = QInputDialog.getDouble(self, title, 'Amount:', decimals=2)
        if ok and amount > 0:
            return amount
        elif ok:
            QMessageBox.warning(self, 'Error', 'Amount must be positive.')
        return None

    def _balance(self):
        resp = self.switch.authorize(self.current_card['pan'], None, 'balance_inquiry')
        if resp.get('rcode') == '00':
            balance = resp.get('balance', 0.0)
            QMessageBox.information(self, 'Balance', f"Balance: {balance:.2f}")
        else:
            QMessageBox.warning(self, 'Error', resp.get('message', 'Error'))

    def _withdraw(self):
        amount = self._get_amount('Withdraw')
        if amount is not None:
            resp = self.switch.authorize(self.current_card['pan'], None, 'withdraw', amount=amount)
            QMessageBox.information(self, 'Withdraw', resp.get('message', 'Done'))

    def _deposit(self):
        amount = self._get_amount('Deposit')
        if amount is not None:
            resp = self.switch.authorize(self.current_card['pan'], None, 'deposit', amount=amount)
            QMessageBox.information(self, 'Deposit', resp.get('message', 'Done'))

    def _transfer(self):
        target, ok1 = QInputDialog.getText(self, 'Transfer', 'To Account:')
        amount = self._get_amount('Transfer')
        if ok1 and amount is not None and target.strip():
            resp = self.switch.authorize(
                self.current_card['pan'], None, 'transfer',
                amount=amount, to_account=target.strip()
            )
            QMessageBox.information(self, 'Transfer', resp.get('message', 'Done'))
        elif ok1 and not target.strip():
            QMessageBox.warning(self, 'Error', 'Target account cannot be empty.')

    def _eject(self):
        self.card_reader.eject_card()
        QMessageBox.information(self, 'Eject', 'Card ejected. Thank you.')
        self.stack.setCurrentWidget(self.welcome)
