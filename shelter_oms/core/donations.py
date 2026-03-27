import json
import os
import datetime

class Donations:
    def __init__(self, file_path="data/donations.json", logger=None, inventory=None):
       

        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.file_path = os.path.join(BASE_DIR, file_path)

        self.logger = logger
        self.inventory = inventory

        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            self._save_data([])



    def _load_data(self):
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_data(self, data):
        with open(self.file_path, 'w') as f:
            json.dump(data, f, indent=4)

    def add_donation(
        self,
        donor_name,
        donation_type,
        item="",
        amount="",
        quantity="",
        unit="",
        category="",
        per_person_per_day=None
    ):
        
        item = item.strip().title()

        data = self._load_data()

        donation = {
            "donor_name": donor_name,
            "type": donation_type,
            "item": item,
            "amount": amount,
            "quantity": quantity,
            "unit": unit,
            "category": category,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        data.append(donation)
        self._save_data(data)

        if donation_type == "Item" and self.inventory:
            qty = float(quantity)
            inventory_items = self.inventory.get_all_items()

            if item in inventory_items:
                self.inventory.add_from_donation(
                    name=item,
                    quantity=qty,
                    unit=unit,
                    category=category
                )
            else:
                if per_person_per_day is None:
                    return False

                self.inventory.add_from_donation(
                    name=item,
                    quantity=qty,
                    unit=unit,
                    category=category,
                    per_person_per_day=per_person_per_day
                )

        if self.logger:
            self.logger.add_log(f"Donation added: {donation_type} from {donor_name}")

        return True


    def get_all_donations(self):
        return self._load_data()

    def get_total_amount(self):
        data = self._load_data()
        total = 0

        for d in data:
            if d.get("type", "").lower() == "money":
                try:
                    total += float(d.get("amount", 0))
                except (ValueError, TypeError):
                    pass

        return total

