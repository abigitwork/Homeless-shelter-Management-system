import datetime
import os

class Logs:
    def __init__(self, file_path="data/logs.txt"):
        self.file_path = file_path
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                pass

    def add_log(self, action):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {action}\n"
        with open(self.file_path, 'a') as f:
            f.write(log_entry)

    def get_recent_logs(self, limit=5):
        if not os.path.exists(self.file_path):
            return []
        with open(self.file_path, 'r') as f:
            lines = f.readlines()
        return [line.strip() for line in lines[-limit:]][::-1]
