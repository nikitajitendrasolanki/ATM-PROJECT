# atm/card_reader.py
import random
import csv

class CardReader:
    """
    Card Reader Simulator
    - Reads card numbers from users.csv (real accounts)
    - Generates track2 data like EMV/Magstripe
    """

    def __init__(self):
        self.cards = []
        try:
            with open("database/users.csv", "r") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    self.cards.append({
                        "pan": row["account_no"],
                        "expiry": row["expiry"],
                        "name": row["name"],
                        "cvv": row["cvv"]
                    })
        except FileNotFoundError:
            # fallback if csv missing
            self.cards = [
                {"pan": str(100001 + i), "expiry": "12/30", "name": "Demo User", "cvv": "000"}
                for i in range(200)
            ]

    def insert_card(self):
        """
        Simulate card insertion from users.csv
        Returns:
            pan, expiry, name, track2 full data
        """
        card = random.choice(self.cards)

        track2 = f"{card['pan']}={card['expiry'].replace('/', '')}201000000000000"  # EMV format
        return {
            "pan": card["pan"],
            "expiry": card["expiry"],
            "name": card["name"],
            "track2": track2,
            "cvv": card["cvv"]
        }

    def eject_card(self):
        print("\n[ATM] Card ejected\n")
