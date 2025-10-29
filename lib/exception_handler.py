import sys

from .logger import logger
from lib import notifier

## CRASH REPORTING ##
# Define a function to handle uncaught exceptions and log them
def log_uncaught_exceptions(exctype, value, tb):
    
    Notifier = notifier.Notifier()
    
    # Log the exception details
    logger.error("Uncaught exception occurred", exc_info=(exctype, value, tb))
        
    Notifier.pb("APPLICATION STATUS",                 
                f'Application Crashed!\nAn unexpected error has caused the application to crash.\n{exctype}: {value}'
                )
    
    Notifier.send_email("APPLICATION STATUS",
                'Application Crashed!\n'
                f"An unexpected error has caused the application to crash.\n{exctype}: {value}"
                )

# Set the exception hook to our function. 
# No () so it won't get executed immediately as you run this application and only run when the prior happens.
sys.excepthook = log_uncaught_exceptions