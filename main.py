from atm.core_bank import CoreBank
from atm.iso_switch import IsoSwitch
from ui.atm_ui import AtmApp
import sys
from PyQt6.QtWidgets import QApplication

def main():
    # Core Bank engine
    core = CoreBank(db_path='database/users.csv', ledger_path='database/ledger.log')
    
    # ISO Switch simulator
    switch = IsoSwitch(core)

    # Launch ATM GUI
    app = QApplication(sys.argv)
    atm = AtmApp(switch)
    atm.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
