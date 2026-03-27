import json
import os
import datetime


class Shelters:
    def __init__(self, file_path="data/shelters.json", logger=None):
        self.file_path = file_path
        self.logger = logger

        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            self._save_data({})

    def _load_data(self):
        try:
            with open(self.file_path, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def _save_data(self, data):
        with open(self.file_path, "w") as f:
            json.dump(data, f, indent=4)

    def add_shelter(self, name, location, capacity):
        data = self._load_data()

        if name in data:
            return False

        data[name] = {
            "location": location,
            "capacity": int(capacity),
            "occupancy": 0,
            "last_updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        self._save_data(data)

        if self.logger:
            self.logger.add_log(f"Shelter added: {name}")

        return True

    def update_occupancy(self, name, occupancy):
        data = self._load_data()

        if name not in data:
            return False, "Shelter not found"

        if occupancy > data[name]["capacity"]:
            return False, "Occupancy exceeds capacity"

        data[name]["occupancy"] = int(occupancy)
        data[name]["last_updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self._save_data(data)

        if self.logger:
            self.logger.add_log(
                f"Shelter updated: {name} occupancy to {occupancy}"
            )

        return True, "Success"

    def get_all_shelters(self):
        return self._load_data()

    def get_total_capacity(self):
        data = self._load_data()
        total = 0

        for shelter in data.values():
            try:
                total += int(shelter.get("capacity", 0))
            except (ValueError, TypeError):
                pass

        return total
    
    def update_capacity(self, name, capacity):
        data = self._load_data()

        if name not in data:
            return False, "Shelter not found"

        if capacity < data[name].get("occupancy", 0):
            return False, "Capacity cannot be less than current occupancy"

        data[name]["capacity"] = capacity
        data[name]["last_updated"] = datetime.datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        self._save_data(data)

        if self.logger:
            self.logger.add_log(
                f"Shelter updated: {name} capacity to {capacity}"
            )

        return True, "Success"


