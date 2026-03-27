import json
import os
import datetime

class Distribution:
    def __init__(self, inventory_manager, file_path="data/distribution.json", logger=None):
        self.inventory_manager = inventory_manager
        self.file_path = file_path
        self.logger = logger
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

    def distribute_item(self, item_name, quantity, recipient):
        success, message = self.inventory_manager.update_quantity(item_name, -quantity)
        if success:
            data = self._load_data()
            distribution = {
                "item": item_name,
                "quantity": quantity,
                "recipient": recipient,
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            data.append(distribution)
            self._save_data(data)
            if self.logger:
                self.logger.add_log(f"Distribution made: {quantity} {item_name} to {recipient}")
            return True, "Success"
        return False, message

    def get_all_distributions(self):
        return self._load_data()
