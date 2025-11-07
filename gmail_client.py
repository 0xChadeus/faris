"""Gmail API client for email retrieval and manipulation."""

import base64
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config import settings

logger = logging.getLogger(__name__)


class GmailClient:
    """Client for interacting with Gmail API."""
    
    def __init__(self):
        """Initialize Gmail client with authentication."""
        self.service = None
        self.authenticate()
    
    def authenticate(self) -> None:
        """Authenticate with Gmail API using OAuth2."""
        creds = None
        
        # Load existing token if available
        if settings.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(
                    str(settings.token_path), 
                    settings.gmail_scopes_list
                )
                logger.info("Loaded existing credentials from token file")
            except Exception as e:
                logger.warning(f"Failed to load credentials: {e}")
        
        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    logger.info("Refreshed expired credentials")
                except Exception as e:
                    logger.error(f"Failed to refresh credentials: {e}")
                    creds = None
            
            if not creds:
                if not settings.credentials_path.exists():
                    raise FileNotFoundError(
                        f"Credentials file not found at {settings.credentials_path}. "
                        "Please download it from Google Cloud Console."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(settings.credentials_path),
                    settings.gmail_scopes_list
                )
                creds = flow.run_local_server(port=0)
                logger.info("Obtained new credentials via OAuth flow")
            
            # Save credentials for next run
            settings.token_path.parent.mkdir(parents=True, exist_ok=True)
            with open(settings.token_path, 'w') as token:
                token.write(creds.to_json())
            logger.info(f"Saved credentials to {settings.token_path}")
        
        # Build Gmail service
        self.service = build('gmail', 'v1', credentials=creds)
        logger.info("Gmail service initialized successfully")
    
    def get_messages(
        self,
        max_results: int = 50,
        unread_only: bool = True,
        query: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve messages from Gmail.
        
        Args:
            max_results: Maximum number of messages to retrieve
            unread_only: Only fetch unread messages
            query: Additional Gmail search query
            
        Returns:
            List of message dictionaries with full details
        """
        try:
            # Build query
            search_query = []
            if unread_only:
                search_query.append("is:unread")
            if query:
                search_query.append(query)
            
            final_query = " ".join(search_query) if search_query else None
            
            # Get message IDs
            results = self.service.users().messages().list(
                userId='me',
                maxResults=max_results,
                q=final_query
            ).execute()
            
            messages = results.get('messages', [])
            logger.info(f"Found {len(messages)} messages matching query: {final_query}")
            
            # Fetch full message details
            full_messages = []
            for message in messages:
                try:
                    msg = self.service.users().messages().get(
                        userId='me',
                        id=message['id'],
                        format='full'
                    ).execute()
                    full_messages.append(msg)
                except HttpError as e:
                    logger.error(f"Failed to fetch message {message['id']}: {e}")
            
            return full_messages
            
        except HttpError as error:
            logger.error(f"An error occurred while fetching messages: {error}")
            return []
    
    def parse_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse a Gmail message into a more usable format.
        
        Args:
            message: Raw Gmail API message object
            
        Returns:
            Parsed message dictionary
        """
        headers = {
            header['name'].lower(): header['value']
            for header in message['payload'].get('headers', [])
        }
        
        # Extract body
        body = self._get_message_body(message['payload'])
        
        return {
            'id': message['id'],
            'thread_id': message['threadId'],
            'subject': headers.get('subject', '(No Subject)'),
            'from': headers.get('from', ''),
            'to': headers.get('to', ''),
            'date': headers.get('date', ''),
            'body': body,
            'labels': message.get('labelIds', []),
            'snippet': message.get('snippet', '')
        }
    
    def _get_message_body(self, payload: Dict[str, Any]) -> str:
        """Extract message body from payload."""
        body = ""
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(
                            part['body']['data']
                        ).decode('utf-8')
                        break
                elif part['mimeType'] == 'text/html' and not body:
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(
                            part['body']['data']
                        ).decode('utf-8')
        elif 'body' in payload and 'data' in payload['body']:
            body = base64.urlsafe_b64decode(
                payload['body']['data']
            ).decode('utf-8')
        
        return body
    
    def add_labels(self, message_id: str, label_ids: List[str]) -> bool:
        """
        Add labels to a message.
        
        Args:
            message_id: Gmail message ID
            label_ids: List of label IDs to add
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'addLabelIds': label_ids}
            ).execute()
            logger.info(f"Added labels {label_ids} to message {message_id}")
            return True
        except HttpError as error:
            logger.error(f"Failed to add labels: {error}")
            return False
    
    def remove_labels(self, message_id: str, label_ids: List[str]) -> bool:
        """
        Remove labels from a message.
        
        Args:
            message_id: Gmail message ID
            label_ids: List of label IDs to remove
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': label_ids}
            ).execute()
            logger.info(f"Removed labels {label_ids} from message {message_id}")
            return True
        except HttpError as error:
            logger.error(f"Failed to remove labels: {error}")
            return False
    
    def create_label(self, label_name: str) -> Optional[str]:
        """
        Create a new Gmail label.
        
        Args:
            label_name: Name of the label to create
            
        Returns:
            Label ID if successful, None otherwise
        """
        try:
            label = {
                'name': label_name,
                'labelListVisibility': 'labelShow',
                'messageListVisibility': 'show'
            }
            created_label = self.service.users().labels().create(
                userId='me',
                body=label
            ).execute()
            logger.info(f"Created label '{label_name}' with ID {created_label['id']}")
            return created_label['id']
        except HttpError as error:
            logger.error(f"Failed to create label: {error}")
            return None
    
    def get_labels(self) -> Dict[str, str]:
        """
        Get all labels for the user.
        
        Returns:
            Dictionary mapping label names to label IDs
        """
        try:
            results = self.service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])
            return {label['name']: label['id'] for label in labels}
        except HttpError as error:
            logger.error(f"Failed to fetch labels: {error}")
            return {}
    
    def mark_as_read(self, message_id: str) -> bool:
        """Mark a message as read by removing UNREAD label."""
        return self.remove_labels(message_id, ['UNREAD'])
    
    def get_profile(self) -> Dict[str, Any]:
        """
        Get the user's Gmail profile information.
        
        Returns:
            Dictionary with email address and other profile info
        """
        try:
            profile = self.service.users().getProfile(userId='me').execute()
            logger.info(f"Retrieved profile for {profile.get('emailAddress')}")
            return profile
        except HttpError as error:
            logger.error(f"Failed to fetch profile: {error}")
            return {}
    
    def create_draft(
        self,
        message_id: str,
        draft_body: str,
        subject: Optional[str] = None
    ) -> Optional[str]:
        """
        Create a draft reply to a message.
        
        Args:
            message_id: Gmail message ID to reply to
            draft_body: Body text for the draft
            subject: Optional subject line (defaults to Re: original subject)
            
        Returns:
            Draft ID if successful, None otherwise
        """
        try:
            # Get original message to extract thread and references
            original = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            
            thread_id = original.get('threadId')
            headers = {
                h['name'].lower(): h['value']
                for h in original['payload'].get('headers', [])
            }
            
            # Build reply
            to = headers.get('from', '')
            original_subject = headers.get('subject', '')
            reply_subject = subject or f"Re: {original_subject}"
            
            # Create RFC 2822 message
            from email.mime.text import MIMEText
            message = MIMEText(draft_body)
            message['to'] = to
            message['subject'] = reply_subject
            if thread_id:
                message['In-Reply-To'] = headers.get('message-id', '')
                message['References'] = headers.get('message-id', '')
            
            # Encode message
            import base64
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            # Create draft
            draft = {
                'message': {
                    'raw': raw_message,
                    'threadId': thread_id
                }
            }
            
            result = self.service.users().drafts().create(
                userId='me',
                body=draft
            ).execute()
            
            draft_id = result['id']
            logger.info(f"Created draft {draft_id} for message {message_id}")
            return draft_id
            
        except HttpError as error:
            logger.error(f"Failed to create draft: {error}")
            return None
    
    def list_drafts(self, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        List existing drafts.
        
        Args:
            max_results: Maximum number of drafts to return
            
        Returns:
            List of draft objects
        """
        try:
            results = self.service.users().drafts().list(
                userId='me',
                maxResults=max_results
            ).execute()
            
            drafts = results.get('drafts', [])
            logger.info(f"Found {len(drafts)} drafts")
            return drafts
            
        except HttpError as error:
            logger.error(f"Failed to list drafts: {error}")
            return []

