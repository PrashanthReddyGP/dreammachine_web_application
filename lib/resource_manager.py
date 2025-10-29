import os
import sys

class ResourceManager:
    def __init__(self):
        # Determine the base path once during initialization
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            self.base_path = sys._MEIPASS
        except Exception:
            # Fallback to the script's directory during development
            self.base_path = os.path.dirname(os.path.abspath(__file__))
        
        # Define the project root explicitly
        self.project_root = os.getenv("PROJECT_ROOT") or os.path.abspath(os.path.join(self.base_path, os.pardir))

    def resource_path(self, relative_path):
        """ Get absolute path to resource """
        return os.path.join(self.base_path, relative_path)

    def project_root_path(self, relative_path):
        """ Get absolute path relative to the project root """
        return os.path.join(self.project_root, relative_path)