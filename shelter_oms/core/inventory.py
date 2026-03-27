import json
import os
import datetime

class Inventory:
    def __init__(self, file_path="data/inventory.json", logger=None):
        self.file_path = file_path
        self.logger = logger
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            self._save_data({})

    def _load_data(self):
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def _save_data(self, data):
        with open(self.file_path, 'w') as f:
            json.dump(data, f, indent=4)

    def add_item(self, name, category, quantity, unit, per_person_per_day):
        data = self._load_data()
        if name in data:
            data[name]['quantity'] += quantity
            data[name]['last_updated'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        else:
            data[name] = {
            "category": category,
            "quantity": quantity,
            "unit": unit,
            "per_person_per_day": per_person_per_day,
            "last_updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        self._save_data(data)
        if self.logger:
            self.logger.add_log(f"Inventory updated: {name} (+{quantity} {unit})")
        return True
    
    def add_from_donation(self, name, quantity, unit, category, per_person_per_day=None):
        data = self._load_data()

        if quantity <= 0:
            return False

        if name in data:
            if data[name]["unit"] != unit:
                return False

            data[name]["quantity"] += quantity
        else:
            data[name] = {
                "category": category,
                "quantity": quantity,
                "unit": unit,
                "per_person_per_day": per_person_per_day or 0
            }

        data[name]["last_updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._save_data(data)

        if self.logger:
            self.logger.add_log(f"Inventory updated from donation: {name} (+{quantity} {unit})")

        return True



    def update_quantity(self, name, change):
        data = self._load_data()

        if name not in data:
            return False, "Item not found"

        new_qty = data[name]["quantity"] + change

        if new_qty < 0:
            return False, "Quantity cannot be negative"

        if new_qty == 0:
            del data[name]
            self._save_data(data)

            if self.logger:
                self.logger.add_log(f"Inventory item removed: {name}")

            return True, "Item removed"

        data[name]["quantity"] = new_qty
        data[name]["last_updated"] = datetime.datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        self._save_data(data)

        if self.logger:
            self.logger.add_log(f"Inventory updated: {name} ({change:+})")

        return True, "Success"


    def get_all_items(self):
        return self._load_data()

    def get_total_items_count(self):
        data = self._load_data()
        return sum(item['quantity'] for item in data.values())
