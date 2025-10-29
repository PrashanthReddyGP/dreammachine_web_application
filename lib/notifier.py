import os
import tempfile
from importlib import resources
import base64

from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
import toml
# from pushbullet import Pushbullet

class Notifier:
    
    def __init__(self):
        
        self.variables()
        self.function_calls()
    
    def variables(self):
        
        with resources.open_text("resources", "user_setup.toml") as f:
            self.user_setup = toml.load(f)
    
    def function_calls(self):
        
        self.get_pushbullet_api()
        self.get_gmail_service()
        
    def get_pushbullet_api(self):
        
        self.pushbullet_api = self.user_setup['pushbullet_api']
    
    def pb(self, subject, message):
        whatHappened = 'Expired'
        # return Pushbullet(self.pushbullet_api).push_note(subject, message)
    
    # Function to authenticate and get Gmail service
    def get_gmail_service(self):
        
        temp_dir = tempfile.gettempdir()
        token_path = os.path.join(temp_dir, "token.json")
        creds_filepath = os.path.join(temp_dir, "credentials.json")
        
        try:
            with resources.open_text("resources", "credentials.json") as f:
                creds_content = f.read()
            with open(creds_filepath, 'w') as creds_file:
                creds_file.write(creds_content)
        except Exception as e:
            print(f"Error extracting credentials.json: {str(e)}")
            return
        
        # Load saved credentials if they exsist
        creds = None
        # Define the scopes
        SCOPES = ['https://www.googleapis.com/auth/gmail.send']
        
        if os.path.exists(token_path):
            with open(token_path, 'r') as token:
                creds = Credentials.from_authorized_user_info(
                    info=eval(token.read()), scopes=SCOPES
                )
        
        # If no valid credentials, get a new token by authenticating
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(creds_filepath, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save the credentials (including refresh token) to token.json
            with open(token_path, 'w') as token:
                token.write(creds.to_json())

        # Build the Gmail service
        self.service = build('gmail', 'v1', credentials=creds)
    
    # Function to send an email
    def send_email(self, subject, message_text):
        
        message = MIMEText(message_text)
        message['to'] = self.user_setup['gmail']
        message['subject'] = subject

        # Encode the message as base64
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        raw_message = {'raw': encoded_message}

        # Send the email
        # send_message = (self.service.users().messages().send(userId="me", body=raw_message).execute())
        # print(f"Message sent successfully! Message ID: {send_message['id']}")