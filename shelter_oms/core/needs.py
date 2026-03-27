import json
import os

class Needs:
    def __init__(self, inventory_manager, file_path="data/needs.json"):
        self.inventory_manager = inventory_manager
        self.file_path = file_path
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

    def set_threshold(self, item_name, threshold):
        data = self._load_data()
        data[item_name] = threshold
        self._save_data(data)
        return True

    def calculate_needs(self):
        thresholds = self._load_data()
        inventory = self.inventory_manager.get_all_items()
        needs_list = []
        
        for item_name, threshold in thresholds.items():
            current_qty = inventory.get(item_name, {}).get('quantity', 0)
            if current_qty < threshold:
                deficit = threshold - current_qty
                priority = "High" if current_qty < (threshold * 0.2) else "Medium" if current_qty < (threshold * 0.5) else "Low"
                needs_list.append({
                    "item": item_name,
                    "required": deficit,
                    "priority": priority
                })
        return needs_list

    def get_critical_needs_count(self):
        needs = self.calculate_needs()
        return len([n for n in needs if n['priority'] == "High"])
