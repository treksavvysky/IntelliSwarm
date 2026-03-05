import os
import json

class Config:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self, config_file='config.json'):
        self.config_file = config_file
        if not os.path.exists(self.config_file):
            self.config = {}
            self.save_config()
        else:
            with open(self.config_file, 'r') as file:
                self.config = json.load(file)

    def save_config(self):
        with open(self.config_file, 'w') as file:
            json.dump(self.config, file, indent=2)

    def get(self, key, default=None):
        return self.config.get(key, default)

    def set(self, key, value):
        self.config[key] = value
        self.save_config()

    def get_projects_dir(self):
        return self.get('projects_dir', 'projects')