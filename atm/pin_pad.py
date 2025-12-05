from PyQt6.QtWidgets import QWidget, QGridLayout, QPushButton
from PyQt6.QtCore import pyqtSignal

class PinPad(QWidget):
    pin_entered = pyqtSignal(str)
    pin_changed = pyqtSignal(int)  

    def __init__(self):
        super().__init__()
        self.box = []
        grid = QGridLayout()
        buttons = [
            '1','2','3',
            '4','5','6',
            '7','8','9',
            'C','0','E'
        ]
        positions = [(i, j) for i in range(4) for j in range(3)]
        for pos, label in zip(positions, buttons):
            btn = QPushButton(label)
            btn.clicked.connect(lambda _, b=label: self._on_press(b))
            grid.addWidget(btn, *pos)
        self.setLayout(grid)

    def _on_press(self, b):
        if b == 'C':
            self.box = []
            self.pin_changed.emit(len(self.box))
            return

        if b == 'E':
            pin = ''.join(self.box)
            self.pin_entered.emit(pin)
            self.box = []
            self.pin_changed.emit(len(self.box))
            return

        if len(self.box) < 6:
            self.box.append(b)
            self.pin_changed.emit(len(self.box))

    # ---------------- Reset Method ----------------
    def reset(self):
        """Clears the entered PIN"""
        self.box = []
        self.pin_changed.emit(0)
