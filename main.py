import re
import importlib.util
import sys
import os
import threading
import importlib
import inspect
import pandas as pd
import toml
import subprocess
from time import sleep
from importlib import resources
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox, QFileDialog, QMenu
from PySide6.QtCore import Qt, QRect, QTimer
from PySide6.QtGui import QShortcut, QKeySequence, QAction

from binance.um_futures import UMFutures

from .modules.base_strategy import BaseStrategy
from .lib.notifier import Notifier
from .lib.logger import logger
from .modules.chart import Chart
from .modules.account import Account
from .modules.indicators import Indicators
from .lib import resource_manager
from .ui.custom_ui import CustomUiDreammachine
from .lib.timer import Timer
from .modules.trade import Trade
from .modules.websocket import Websocket
from .modules.strategy_widget import StrategyWidget
from .modules.fetcher import Fetcher
from .ui.resources import *
from .lib.terminal import Terminal

## CLASS FOR APPLICATION WORKFLOW ##
    # This is gonna set the application and keep it running correctly #
class Main(QMainWindow):
    
    # Default function
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.variables()
        self.function_calls()

    def variables(self):
        
        self.draggable = True
        self.dragging = False
        self.offset = None
        
        self.is_maximized = True
        
        with resources.open_text("dreammachine.resources", "user_setup.toml") as f:
            self.user_setup = toml.load(f)
        
        self.idk = Indicators()
        self.account = Account(self)
        self.chart = Chart(self)
        self.trade = Trade(self)
        self.websocket = Websocket(self)
        self.strategy_widget = StrategyWidget(self)
        self.notifier = Notifier()
        self.fetcher = Fetcher(self)
        self.base_strategy = BaseStrategy()
        
        self.df = pd.DataFrame(columns=['symbol', 'interval', 'timestamp', 'open', 'high', 'low', 'close', 'volume'])
        self.max_candles = 500
        self.positions = []
        self.leverage = 1
        
        self.strategies_filepaths = []
        self.strategiesWidgetList = []
    
    # Function that calls other default functions
    def function_calls(self):
        
        self.ui_function()
        self.ui_actions()
        
        # Start the background thread for updating time
        self.start_time_updater_thread()
        
        # Connect the signal to the slot that clears the output
        # self.fetcher.initial_update.connect(self.chart.display_candlestick_chart)
        self.websocket.candle_closed_signal.connect(self.clear_output)
        
        # Create a shortcut for toggling fullscreen
        self.fullscreen_shortcut = QShortcut(QKeySequence("F11"), self)
        self.fullscreen_shortcut.activated.connect(self.toggle_fullscreen)
        
        # self.chart.display_candlestick_chart(pd.DataFrame, 'BTCUSDT', 1)
    
    # Function that initiates the UI
    def ui_function(self):
    
        self.ui = CustomUiDreammachine(parent=self)
        self.ui.setupUi(self)
        
        self.ui.icon_setting()
        
        # self.redirect_output()
        
        self.showFullScreen()
        
        self.load_application_state() # Load from file
        self.go_online() # Load the strategies
    
    def ui_actions(self):
        
        self.ui.minimize_button.clicked.connect(self.showMinimized)
        self.ui.maximize_button.clicked.connect(self.toggle_maximize_restore)
        
        self.ui.close_button.clicked.connect(self.close_application)
        self.ui.connect_button.clicked.connect(self.connect_to_broker)
        
        self.ui.connect_button.clicked.connect(self.connect_to_broker)
        self.ui.connect_button.clicked.connect(self.account.account_information)
        self.ui.connect_button.clicked.connect(self.account.get_today_pnl)
        
        self.ui.add_strategy_button.clicked.connect(self.import_strategy)
        
        self.ui.settings_button.clicked.connect(self.show_settings_menu)
        
        self.ui.run_button.setEnabled(False)
        self.ui.run_button.clicked.connect(self.go_online)
    
    def toggle_maximize_restore(self):
        if self.is_maximized:
            self.showNormal()
        else:
            self.showMaximized()
        self.is_maximized = not self.is_maximized
    
    def close_application(self):
                
        QApplication.instance().quit()
    
    def redirect_output(self):
        """
        Redirect sys.stdout and sys.stderr to the QPlainTextEdit widget.
        """
        sys.stdout = Terminal(self.ui.terminal_plaintextedit)
        sys.stderr = Terminal(self.ui.terminal_plaintextedit)
    
    def clear_output(self):
        aasad=13
        # self.ui.terminal_plaintextedit.clear()
    
    def connect_to_broker(self):
        
        self.ui.api_key_input_lineedit.setText(self.user_setup['binance_api'])
        self.ui.secret_key_input_lineedit.setText(self.user_setup['binance_secret'])
        
        self.binance_api = self.ui.api_key_input_lineedit.text()
        self.binance_secret = self.ui.secret_key_input_lineedit.text()
        
        self.client = UMFutures(self.binance_api, self.binance_secret)
        
        self.update_on_min_change()
    
    # UI POPULATING and ACTIONS

    def start_time_updater_thread(self):
        
        timer = Timer(self)
        
        # Create a background worker thread to run the periodic task
        time_thread = threading.Thread(target=timer.start_ticker)
        time_thread.daemon = True # Daemon thread will exit when the main program exits
        time_thread.start()
        
    def update_time_label(self, datetime_str):
        
        # Update the label on the main thread
        self.ui.time_label.setText(datetime_str)
    
    def update_on_min_change(self):
                
        # Check if the brokerage is connected
        if hasattr(self, 'client') and self.client is not None:
            
            os.system('cls')  # For Windows
            
            self.account.get_today_pnl()
            
            self.account.monitor_account()
            
            positions_df, balance_df = self.account.account_information()
            
            print(balance_df)
            
            # balance = self.get_balance_usdt()
            balance = round(float(balance_df['Total Wallet Balance'].iloc[0]), 2)
            
            risk_percent = 1
            risk_amount = round(balance * (risk_percent/100), 4)
            
            print(f'Risk Amount: ${risk_amount}')
        
    def go_online(self):
                
        if self.strategies_filepaths:
            
            for strategy_file in self.strategies_filepaths:
                
                module = self.load_module_from_file(strategy_file)
                strategy_class = self.get_strategy_class(module)
                # print('External script path:', strategy_file)
                
                # print('Strategy class:', strategy_class)
                
                if strategy_class:
                    # Instantiate the class and print values of its attributes
                    strategy_instance = strategy_class()
                    self.websocket.establish_websocket_connections(strategy_instance)
                else:
                    logger.error("No class found that inherits from 'BaseStrategy'.")
    
    # Function to dynamically load the Python file as a module
    def load_module_from_file(self, file_path):
        
        try:
            module_name = os.path.splitext(os.path.basename(file_path))[0]
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)  # Potentially blocking line
            return module
        
        except Exception as e:
            logger.error(f"Error occurred: {e}")
            return None
    
    # Function to get the class that inherits from BaseStrategy
    def get_strategy_class(self, module):
        
        # from DreamMachine import BaseStrategy  # Import BaseStrategy from your module
        
        # Iterate over all classes in the module and check if they inherit from BaseStrategy
        for name, obj in inspect.getmembers(module, inspect.isclass):
            # print(name, obj)
            if name != 'BaseStrategy':
                return obj
        return None
    
    def import_strategy(self):
        
        # Open file dialog to select location to open the strategy
        file_dialog = QFileDialog(self)
        strategy_file_paths, _ = file_dialog.getOpenFileNames(self, "Select Strategy Files", "", "Python Files (*.py)")
        
        # If no files are selected, return early
        if not strategy_file_paths:
            return
        
        try:
            for strategy_file_path in strategy_file_paths:
                # Read the file to extract symbol and timeframe
                with open(strategy_file_path, "r") as f:
                    strategy_code = f.read()
                
                # Use regular expressions to extract symbol and timeframe
                symbol_match = re.search(r"self\.symbol\s*=\s*['\"](\w+)['\"]", strategy_code)
                timeframe_match = re.search(r"self\.timeframe\s*=\s*['\"](\w+)['\"]", strategy_code)
                
                symbol = symbol_match.group(1) if symbol_match else "UnknownSymbol"
                timeframe = timeframe_match.group(1) if timeframe_match else "UnknownTimeframe"
                
                self.strategies_filepaths.append(strategy_file_path) # Actual script
                
                self.strategy_widget.add_strategy_widget(strategy_file_path, symbol, timeframe) # Visual Part
            
            self.ui.run_button.setEnabled(True)
            
            # Show a success message
            # QMessageBox.information(self, "Success", f"Data imported successfully from {self.strategy_file_path}")
            
        except Exception as e:
            # Handle any errors that occur during file reading
            QMessageBox.critical(self, "Error", f"Failed to import the data. Error: {str(e)}")
    
    # ACCOUNT MONITORING AND UPDATES !!
        # Balance, PnL, Positions, and Orders
        # Customizations to Marin mode
    
    # PORTFOLIO AND RISK MANAGEMENT !!
        # Risk % customization
        # Parallel trades customization
    
    # CHARTING
    
    # BOT STATUS AND CONTROL !!
        # For pausing, starting or resetting

    def mousePressEvent(self, event):
        if self.is_maximized and self.ui.menu_widget.underMouse():
            # Restore the window if maximized and clicked on the menu bar
            self.showNormal()
            self.dragging = True
            self.offset = event.globalPos() - self.pos()
        elif event.button() == Qt.LeftButton:
            if self.ui.menu_widget.underMouse():
                # Start dragging if clicked on the menu bar
                self.dragging = True
                self.offset = event.globalPos() - self.pos()
        event.accept()
    
    def mouseMoveEvent(self, event):
        if self.dragging:
            global_pos = event.globalPos()
            
            # Get the screen where the window is currently located
            current_screen = self.windowHandle().screen()
            if current_screen:
                screen_geometry = current_screen.availableGeometry()
            else:
                screen_geometry = QApplication.primaryScreen().availableGeometry()

            # Snap to edges
            snap_margin = 5
            new_geometry = self.geometry()
            if abs(global_pos.x() - screen_geometry.left()) < snap_margin:
                new_geometry.moveLeft(screen_geometry.left())
            elif abs(global_pos.x() + self.width() - screen_geometry.right()) < snap_margin:
                new_geometry.moveRight(screen_geometry.right())
            if abs(global_pos.y() - screen_geometry.top()) < snap_margin:
                new_geometry.moveTop(screen_geometry.top())

            # Maximize when dragged to the top
            if abs(global_pos.y() - screen_geometry.top()) < snap_margin:
                self.showMaximized()
                self.dragging = False
                return

            self.setGeometry(new_geometry)
            self.move(global_pos - self.offset)
        
        event.accept()

    def mouseReleaseEvent(self, event):
        # Stop dragging when the mouse button is released
        self.dragging = False
        event.accept()
    
    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()  # Exit fullscreen
        else:
            self.showFullScreen()  # Enter fullscreen
    
    def closeEvent(self, event):
        
        self.notifier.send_email('APPLICATION STATUS', 'Application is down!')
        self.notifier.pb("APPLICATION STATUS", "Application has restarted!")
        # Log when the application is about to close
        logger.critical("Application Closed!")
        
        # self.save_application_state() # Moved to settings menu
        
        event.accept()  # Proceed with closing the window
        
        # Reset stdout and stderr when closing the application
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__
        super().closeEvent(event)
    
    def save_application_state(self):
        
        import json
        
        state = {
            'strategies_filepaths': self.strategies_filepaths
        }
        
        try:
            with open('application_state.json', 'w') as f:
                json.dump(state, f)
            logger.info("Application state saved successfully.")
        except Exception as e:
            logger.error(f"Failed to save application state: {str(e)}")
    
    def load_application_state(self):

        self.connect_to_broker()
        
        self.account.account_information()
        self.account.get_today_pnl()

        import json
        
        try:
            with open('application_state.json', 'r') as f:
                state = json.load(f)
            
            self.strategies_filepaths = state.get('strategies_filepaths', [])
            logger.info("Application state loaded successfully.")

            # Recreate strategy widgets
            for strategy_file_path in self.strategies_filepaths:
                try:
                    # Read the file to extract symbol and timeframe
                    with open(strategy_file_path, "r") as f:
                        strategy_code = f.read()

                    # Use regular expressions to extract symbol and timeframe
                    symbol_match = re.search(r"self\.symbol\s*=\s*['\"](\w+)['\"]", strategy_code)
                    timeframe_match = re.search(r"self\.timeframe\s*=\s*['\"](\w+)['\"]", strategy_code)

                    symbol = symbol_match.group(1) if symbol_match else "UnknownSymbol"
                    timeframe = timeframe_match.group(1) if timeframe_match else "UnknownTimeframe"

                    self.strategy_widget.add_strategy_widget(strategy_file_path, symbol, timeframe)  # Visual Part
                except Exception as e:
                    logger.error(f"Failed to load strategy {strategy_file_path}: {str(e)}")

            self.ui.run_button.setEnabled(True)

        except FileNotFoundError:
            logger.info("No application state file found.")
        except Exception as e:
            logger.error(f"Failed to load application state: {str(e)}")

    def load_application_state_triggered(self):
        self.load_application_state()

        # Recreate strategy widgets in UI
        for stratagyWidget, strategyLabel, strategySelection, strategyDelete in self.strategiesWidgetList:
            self.ui.strategies_holder_widget.layout().removeWidget(stratagyWidget)
            stratagyWidget.deleteLater()
        self.strategiesWidgetList = []

        for strategy_file_path in self.strategies_filepaths:
            try:
                # Read the file to extract symbol and timeframe
                with open(strategy_file_path, "r") as f:
                    strategy_code = f.read()

                # Use regular expressions to extract symbol and timeframe
                symbol_match = re.search(r"self\.symbol\s*=\s*['\"](\w+)['\"]", strategy_code)
                timeframe_match = re.search(r"self\.timeframe\s*=\s*['\"](\w+)['\"]", strategy_code)

                symbol = symbol_match.group(1) if symbol_match else "UnknownSymbol"
                timeframe = timeframe_match.group(1) if timeframe_match else "UnknownTimeframe"

                self.strategy_widget.add_strategy_widget(strategy_file_path, symbol, timeframe)  # Visual Part
        
            except Exception as e:
                logger.error(f"Failed to load strategy {strategy_file_path}: {str(e)}")
        
        self.go_online()

    def show_settings_menu(self):
        menu = QMenu(self)

        save_action = QAction("Save", self)
        load_action = QAction("Load", self)

        save_action.triggered.connect(self.save_application_state)
        load_action.triggered.connect(self.load_application_state_triggered)

        menu.addAction(save_action)
        menu.addAction(load_action)

        menu.popup(self.ui.settings_button.mapToGlobal(self.ui.settings_button.rect().bottomLeft()))

    def periodic_restart(self):
        
        print("Periodic restart triggered!")
        
        self.save_application_state()
        
        sleep(2)
        
        print("Closing application!")
        # QApplication.instance().shutdown()
        os._exit(1)