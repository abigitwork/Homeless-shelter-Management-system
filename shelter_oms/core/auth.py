import json
import os
import hashlib

class Auth:
    def __init__(self, users_file, logger=None):
        self.users_file = users_file
        self.logger = logger
        self.users = self._load_users()

    def _load_users(self):
        if not os.path.exists(self.users_file):
            default_users = [
                {"username": "admin", "password": self._hash_password("admin123")},
                {"username": "staff", "password": self._hash_password("staff123")}
            ]
            self._save_users(default_users)
            return default_users
        
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            if self.logger:
                self.logger.add_log(f"Error loading users: {str(e)}")
            return []

    def _save_users(self, users):
        try:
            with open(self.users_file, 'w') as f:
                json.dump(users, f, indent=4)
        except Exception as e:
            if self.logger:
                self.logger.add_log(f"Error saving users: {str(e)}")

    def _hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def authenticate(self, username, password):
        hashed_pw = self._hash_password(password)
        for user in self.users:
            if user['username'] == username and user['password'] == hashed_pw:
                if self.logger:
                    self.logger.add_log(f"User logged in: {username}")
                return True
        
        if self.logger:
            self.logger.add_log(f"Failed login attempt for user: {username}")
        return False

    def add_user(self, username, password):
        if any(u['username'] == username for u in self.users):
            return False, "User already exists"
        
        new_user = {
            "username": username,
            "password": self._hash_password(password)
        }
        self.users.append(new_user)
        self._save_users(self.users)
        return True, "User added successfully"
