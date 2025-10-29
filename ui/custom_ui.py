import os
from PySide6.QtGui import QPixmap, QIcon
from PySide6.QtWidgets import QMainWindow
from importlib import resources

from .app_ui import Ui_dreammachine

class CustomUiDreammachine(QMainWindow, Ui_dreammachine):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.parent = parent
        
        self.setupUi(self)
        self.custom_setup()
    
    def custom_setup(self):
        # Add your custom setup code here
        return
    
    def icon_setting(self):
            
        # Reset icons for specific widgets
        self.reset_icons(self.parent.ui.app_icon_button, "bot_icon")
        self.reset_icons(self.parent.ui.connect_button, "reload")
        self.reset_icons(self.parent.ui.delete_order_button, "bin")
        self.reset_icons(self.parent.ui.add_strategy_button, "plus")
        self.reset_icons(self.parent.ui.run_button, "pause")
        self.reset_icons(self.parent.ui.settings_button, "settings")
        self.reset_icons(self.parent.ui.minimize_button, "minimize")
        self.reset_icons(self.parent.ui.maximize_button, "maximize")
        self.reset_icons(self.parent.ui.close_button, "close")
        self.reset_icons(self.parent.ui.savelog_button, "download")
        self.reset_icons(self.parent.ui.info_icon_button, "info_yellow")
        self.reset_icons(self.parent.ui.time_icon_button, "clock_gray")
    
    # Dynamically set fallback icons for widgets
    def reset_icons(self, widget, icon_name):
        try:
            with resources.open_binary("dreammachine.resources.icons", f"{icon_name}.png") as f:
                # Read the binary data
                icon_data = f.read()
                
            # Load the icon from binary data
            pixmap = QPixmap()
            pixmap.loadFromData(icon_data)  # Load QPixmap from binary data
            icon = QIcon(pixmap)

            widget.setIcon(icon)
        except FileNotFoundError:
            print(f"Icon '{icon_name}.png' not found in resources.")
        except Exception as e:
            print(f"Error loading icon '{icon_name}.png': {str(e)}")