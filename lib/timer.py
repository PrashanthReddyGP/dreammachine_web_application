import threading
import time
from PySide6.QtCore import Signal, QDateTime, QObject, QTimer

class Timer(QObject):
    
    time_tick = Signal(str)  # Signal to emit time updates
    
    def __init__(self, parent):
        super().__init__()  # Call QObject's constructor
        
        self.parent = parent
        
        self.previous_minute = None
        self.timer = QTimer()  # Create a QTimer object
        self.timer.timeout.connect(self.update_time)  # Connect timeout to the update function
        
        self.countdown = 16
        
        self.running = False
        self.worker_thread = None
    
    def start_ticker(self):
        # Create a background worker thread to run the periodic task
        self.running = True
        self.worker_thread = threading.Thread(target=self._background_worker)
        self.worker_thread.daemon = True  # Daemon thread will exit when the main program exits
        self.worker_thread.start()
        
    def _background_worker(self):
        # Background thread will run this method
        while self.running:
            # Get the current date and time
            current_datetime = QDateTime.currentDateTime()
            
            # Format the date and time (12-hour format with AM/PM)
            datetime_str = current_datetime.toString('MMMM dd, yyyy      hh:mm:ss AP')
            
            # Emit the time update (UI updates must happen on the main thread)
            self.time_tick.emit(datetime_str)
            
            # Get the current minute
            current_minute = current_datetime.time().minute()
            
            # Check if the minute has changed
            if self.previous_minute is None or current_minute != self.previous_minute:
                # Perform tasks that should happen every minute
                self.parent.update_on_min_change()
                # Update the previous_minute to the current minute
                
                self.countdown -= 1
                
                if self.countdown <= 0:
                    self.parent.periodic_restart()
                
                self.previous_minute = current_minute
            
            # Sleep for 1 second before updating again
            time.sleep(1)

    def update_time(self):
        # This will be triggered by QTimer from the main thread
        # Get the current date and time
        current_datetime = QDateTime.currentDateTime()
        
        # Format the date and time (12-hour format with AM/PM)
        datetime_str = current_datetime.toString('MMMM dd, yyyy      hh:mm:ss AP')
        
        # Emit the time update (UI updates must happen on the main thread)
        self.time_tick.emit(datetime_str)

    def stop_timer(self):
        # Stop the background worker thread
        self.running = False
        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join()  # Wait for the thread to finish