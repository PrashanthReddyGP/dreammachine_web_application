import os
import logging
from logging.handlers import RotatingFileHandler
from importlib import resources

# Configure logging
logger = logging.getLogger('DreamMachine')
logger.setLevel(logging.DEBUG)

if not logger.hasHandlers():
    # Get the file path for Bot_Summary.Log using importlib.resources
    try:
        # Use resources.files (Python 3.9+) to get the resource path
        resource_path = resources.files("support").joinpath("Bot_Summary.log")
        
        # Convert the resource path to a string (if necessary)
        support_filepath = str(resource_path)

        # Ensure the directory exists
        support_dir = os.path.dirname(support_filepath)
        os.makedirs(support_dir, exist_ok=True)  # Create the directory if it doesn't exist

        # Create a rotating file handler (max file size = 5MB, keep up to 5 backups)
        handler = RotatingFileHandler(
            support_filepath,
            maxBytes=5 * 1024 * 1024,  # 5MB
            backupCount=5
        )
        handler.setLevel(logging.DEBUG)

        # Create formatter and add it to the handler
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s\n%(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)

        # Add the handler to the logger
        logger.addHandler(handler)
    except Exception as e:
        print(f"Error setting up logger: {str(e)}")