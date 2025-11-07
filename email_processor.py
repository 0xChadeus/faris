"""Email processing for draft generation and label management."""

import logging
from typing import Dict, List, Any, Optional

from gmail_client import GmailClient
from llm_client import LLMClient
from config import settings

logger = logging.getLogger(__name__)


class EmailProcessor:
    """Process emails to generate drafts and apply labels."""
    
    def __init__(
        self,
        gmail_client: Optional[GmailClient] = None,
        llm_client: Optional[LLMClient] = None
    ):
        """
        Initialize email processor.
        
        Args:
            gmail_client: GmailClient instance (creates new if None)
            llm_client: LLMClient instance (creates new if None)
        """
        self.gmail = gmail_client or GmailClient()
        self.llm = llm_client or LLMClient()
        self.label_cache: Dict[str, str] = {}
        self._refresh_label_cache()
        logger.info("EmailProcessor initialized")
    
    def _refresh_label_cache(self) -> None:
        """Refresh the cache of Gmail labels."""
        self.label_cache = self.gmail.get_labels()
        logger.info(f"Loaded {len(self.label_cache)} Gmail labels")
    
    def _get_or_create_label(self, label_name: str) -> Optional[str]:
        """
        Get label ID, creating it if it doesn't exist.
        
        Args:
            label_name: Name of the label
            
        Returns:
            Label ID or None if creation fails
        """
        if label_name in self.label_cache:
            return self.label_cache[label_name]
        
        label_id = self.gmail.create_label(label_name)
        if label_id:
            self.label_cache[label_name] = label_id
            return label_id
        
        return None
    
    def generate_draft_for_email(
        self,
        message: Dict[str, Any],
        prompt: str,
        apply_labels: bool = True,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a draft response for an email.
        
        Args:
            message: Raw Gmail message object
            prompt: Custom prompt for draft generation
            apply_labels: Whether to apply suggested labels
            context: Optional additional context for LLM
            
        Returns:
            Dictionary with processing results
        """
        parsed_email = self.gmail.parse_message(message)
        logger.info(f"Generating draft for: {parsed_email['subject'][:50]}")
        
        # Generate draft using LLM
        draft_result = self.llm.generate_draft(parsed_email, prompt, context)
        
        # Create draft in Gmail
        draft_id = self.gmail.create_draft(
            message_id=parsed_email['id'],
            draft_body=draft_result['draft_body'],
            subject=draft_result.get('suggested_subject')
        )
        
        result = {
            'email_id': parsed_email['id'],
            'subject': parsed_email['subject'],
            'from': parsed_email['from'],
            'draft_id': draft_id,
            'draft_created': draft_id is not None,
            'labels_applied': []
        }
        
        # Apply suggested labels
        if apply_labels and draft_result.get('labels'):
            label_ids = []
            for label_name in draft_result['labels']:
                label_id = self._get_or_create_label(label_name)
                if label_id:
                    label_ids.append(label_id)
            
            if label_ids:
                success = self.gmail.add_labels(parsed_email['id'], label_ids)
                if success:
                    result['labels_applied'] = draft_result['labels']
        
        return result
    
    def apply_labels_to_emails(
        self,
        messages: List[Dict[str, Any]],
        custom_rules: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Apply labels to emails based on LLM suggestions.
        
        Args:
            messages: List of raw Gmail message objects
            custom_rules: Optional custom rules for label suggestion
            
        Returns:
            List of processing results
        """
        results = []
        
        for message in messages:
            try:
                parsed_email = self.gmail.parse_message(message)
                logger.info(f"Processing labels for: {parsed_email['subject'][:50]}")
                
                # Get label suggestions
                suggested_labels = self.llm.suggest_labels(parsed_email, custom_rules)
                
                # Apply labels
                label_ids = []
                for label_name in suggested_labels:
                    label_id = self._get_or_create_label(label_name)
                    if label_id:
                        label_ids.append(label_id)
                
                success = False
                if label_ids:
                    success = self.gmail.add_labels(parsed_email['id'], label_ids)
                
                results.append({
                    'email_id': parsed_email['id'],
                    'subject': parsed_email['subject'],
                    'from': parsed_email['from'],
                    'labels_applied': suggested_labels if success else [],
                    'success': success
                })
                
            except Exception as e:
                logger.error(f"Failed to process message {message.get('id')}: {e}")
                results.append({
                    'email_id': message.get('id'),
                    'error': str(e)
                })
        
        return results
    
    def batch_generate_drafts(
        self,
        max_emails: Optional[int] = None,
        prompt: str = "Generate a professional response",
        unread_only: bool = True,
        apply_labels: bool = True,
        query: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate drafts for multiple emails.
        
        Args:
            max_emails: Maximum number of emails to process
            prompt: Custom prompt for draft generation
            unread_only: Only process unread emails
            apply_labels: Whether to apply suggested labels
            query: Additional Gmail search query
            
        Returns:
            List of processing results
        """
        max_emails = max_emails or settings.max_emails_per_run
        
        logger.info(f"Starting batch draft generation: max={max_emails}, prompt='{prompt[:50]}'")
        
        # Check LLM availability
        if not self.llm.check_availability():
            logger.error("LLM service is not available. Aborting.")
            return []
        
        # Fetch messages
        messages = self.gmail.get_messages(
            max_results=max_emails,
            unread_only=unread_only,
            query=query
        )
        
        if not messages:
            logger.info("No messages to process")
            return []
        
        # Process each message
        results = []
        for i, message in enumerate(messages, 1):
            try:
                logger.info(f"Processing message {i}/{len(messages)}")
                result = self.generate_draft_for_email(
                    message,
                    prompt=prompt,
                    apply_labels=apply_labels
                )
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to process message {message.get('id')}: {e}")
                results.append({
                    'email_id': message.get('id'),
                    'error': str(e)
                })
        
        logger.info(f"Batch processing complete: {len(results)} drafts generated")
        return results
    
    def preview_draft(
        self,
        message: Dict[str, Any],
        prompt: str,
        context: Optional[str] = None
    ) -> None:
        """
        Preview what a draft would look like without creating it.
        
        Args:
            message: Raw Gmail message object
            prompt: Custom prompt for draft generation
            context: Optional additional context
        """
        parsed_email = self.gmail.parse_message(message)
        draft_result = self.llm.generate_draft(parsed_email, prompt, context)
        
        print("\n" + "="*80)
        print(f"Original Email:")
        print(f"Subject: {parsed_email['subject']}")
        print(f"From: {parsed_email['from']}")
        print("-"*80)
        print(f"\nDraft Response:")
        print(f"Subject: {draft_result.get('suggested_subject', 'N/A')}")
        print(f"\n{draft_result['draft_body']}")
        print("-"*80)
        print(f"Suggested Labels: {', '.join(draft_result.get('labels', []))}")
        print(f"Reasoning: {draft_result.get('reasoning', 'N/A')}")
        print("="*80 + "\n")
