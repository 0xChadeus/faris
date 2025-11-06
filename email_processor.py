"""Email processing and organization logic."""

import logging
from typing import Dict, List, Any, Optional

from gmail_client import GmailClient
from llm_client import LLMClient
from config import settings

logger = logging.getLogger(__name__)


class EmailProcessor:
    """Process and organize emails using LLM analysis."""
    
    def __init__(self, gmail_client: Optional[GmailClient] = None, 
                 llm_client: Optional[LLMClient] = None):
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
        # Check cache first
        if label_name in self.label_cache:
            return self.label_cache[label_name]
        
        # Create new label
        label_id = self.gmail.create_label(label_name)
        if label_id:
            self.label_cache[label_name] = label_id
            return label_id
        
        return None
    
    def process_email(self, message: Dict[str, Any], 
                     apply_labels: bool = True,
                     mark_read: bool = False) -> Dict[str, Any]:
        """
        Process a single email: analyze and optionally apply labels.
        
        Args:
            message: Raw Gmail message object
            apply_labels: Whether to apply suggested labels to the email
            mark_read: Whether to mark the email as read after processing
            
        Returns:
            Dictionary with processing results
        """
        # Parse email
        parsed_email = self.gmail.parse_message(message)
        logger.info(f"Processing email: {parsed_email['subject'][:50]}")
        
        # Analyze with LLM
        analysis = self.llm.analyze_email(parsed_email)
        
        result = {
            'email_id': parsed_email['id'],
            'subject': parsed_email['subject'],
            'from': parsed_email['from'],
            'analysis': analysis,
            'labels_applied': []
        }
        
        if apply_labels:
            # Prepare label names (category + tags + priority)
            label_names = []
            
            # Add category label
            if analysis.get('category'):
                label_names.append(f"AI/{analysis['category']}")
            
            # Add priority label
            if analysis.get('priority'):
                priority = analysis['priority'].capitalize()
                label_names.append(f"AI/Priority/{priority}")
            
            # Add tag labels
            for tag in analysis.get('tags', []):
                label_names.append(f"AI/Tag/{tag}")
            
            # Get or create label IDs
            label_ids = []
            for label_name in label_names:
                label_id = self._get_or_create_label(label_name)
                if label_id:
                    label_ids.append(label_id)
            
            # Apply labels to email
            if label_ids:
                success = self.gmail.add_labels(parsed_email['id'], label_ids)
                if success:
                    result['labels_applied'] = label_names
                    logger.info(f"Applied labels to email: {label_names}")
        
        # Mark as read if requested
        if mark_read:
            self.gmail.mark_as_read(parsed_email['id'])
            result['marked_read'] = True
        
        return result
    
    def process_batch(self, max_emails: Optional[int] = None,
                     unread_only: bool = True,
                     apply_labels: bool = True,
                     mark_read: bool = False) -> List[Dict[str, Any]]:
        """
        Process a batch of emails.
        
        Args:
            max_emails: Maximum number of emails to process (uses config default if None)
            unread_only: Only process unread emails
            apply_labels: Whether to apply suggested labels
            mark_read: Whether to mark emails as read after processing
            
        Returns:
            List of processing results
        """
        max_emails = max_emails or settings.max_emails_per_run
        
        logger.info(
            f"Starting batch processing: max={max_emails}, "
            f"unread_only={unread_only}, apply_labels={apply_labels}"
        )
        
        # Check LLM availability
        if not self.llm.check_availability():
            logger.error("LLM service is not available. Aborting.")
            return []
        
        # Fetch messages
        messages = self.gmail.get_messages(
            max_results=max_emails,
            unread_only=unread_only
        )
        
        if not messages:
            logger.info("No messages to process")
            return []
        
        # Process each message
        results = []
        for i, message in enumerate(messages, 1):
            try:
                logger.info(f"Processing message {i}/{len(messages)}")
                result = self.process_email(
                    message,
                    apply_labels=apply_labels,
                    mark_read=mark_read
                )
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to process message {message.get('id')}: {e}")
                results.append({
                    'email_id': message.get('id'),
                    'error': str(e)
                })
        
        logger.info(f"Batch processing complete: {len(results)} emails processed")
        return results
    
    def get_processing_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate summary statistics from processing results.
        
        Args:
            results: List of processing results from process_batch
            
        Returns:
            Summary dictionary with statistics
        """
        total = len(results)
        successful = len([r for r in results if 'error' not in r])
        errors = total - successful
        
        # Count by category
        categories: Dict[str, int] = {}
        priorities: Dict[str, int] = {}
        all_tags: List[str] = []
        
        for result in results:
            if 'analysis' in result:
                analysis = result['analysis']
                
                category = analysis.get('category', 'Unknown')
                categories[category] = categories.get(category, 0) + 1
                
                priority = analysis.get('priority', 'unknown')
                priorities[priority] = priorities.get(priority, 0) + 1
                
                all_tags.extend(analysis.get('tags', []))
        
        # Count tag frequency
        tag_counts: Dict[str, int] = {}
        for tag in all_tags:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        return {
            'total_processed': total,
            'successful': successful,
            'errors': errors,
            'categories': categories,
            'priorities': priorities,
            'top_tags': sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        }
    
    def preview_email_analysis(self, message: Dict[str, Any]) -> None:
        """
        Preview email analysis without applying changes.
        
        Args:
            message: Raw Gmail message object
        """
        parsed_email = self.gmail.parse_message(message)
        analysis = self.llm.analyze_email(parsed_email)
        
        print("\n" + "="*80)
        print(f"Subject: {parsed_email['subject']}")
        print(f"From: {parsed_email['from']}")
        print(f"Date: {parsed_email['date']}")
        print("-"*80)
        print(f"Category: {analysis['category']}")
        print(f"Priority: {analysis['priority']}")
        print(f"Tags: {', '.join(analysis['tags'])}")
        print(f"\nSummary: {analysis['summary']}")
        print(f"\nReasoning: {analysis['reasoning']}")
        print("="*80 + "\n")

