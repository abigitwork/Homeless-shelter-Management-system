import json
import os
import datetime

class Volunteers:
    def __init__(self, file_path="data/volunteers.json", logger=None):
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

    def add_volunteer(self, name, contact, role, availability):
        data = self._load_data()
        volunteer = {
            "name": name,
            "contact": contact,
            "role": role,
            "availability": availability,
            "joined_date": datetime.datetime.now().strftime("%Y-%m-%d")
        }
        data.append(volunteer)
        self._save_data(data)
        if self.logger:
            self.logger.add_log(f"Volunteer added: {name}")
        return True

    def get_all_volunteers(self):
        return self._load_data()

    def get_total_volunteers(self):
        return len(self._load_data())
