#!/usr/bin/env python3
"""Main entry point for the Gmail Draft Generator."""

import argparse
import json
import logging
import sys
from pathlib import Path

from email_processor import EmailProcessor
from gmail_client import GmailClient
from llm_client import LLMClient
from config import settings


def setup_logging(level: str = None) -> None:
    """Configure logging for the application."""
    log_level = level or settings.log_level
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def check_credentials() -> bool:
    """Check if Gmail API credentials exist."""
    if not settings.credentials_path.exists():
        print(f"\n❌ Error: Gmail API credentials not found at {settings.credentials_path}")
        print("\nTo set up Gmail API credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select an existing one")
        print("3. Enable the Gmail API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download the credentials and save as 'credentials.json' in this directory\n")
        return False
    return True


def cmd_generate_drafts(args) -> int:
    """Generate draft responses for emails."""
    logger = logging.getLogger(__name__)
    
    if not check_credentials():
        return 1
    
    try:
        processor = EmailProcessor()
        
        prompt = args.prompt
        logger.info(f"Generating drafts with prompt: {prompt}")
        
        results = processor.batch_generate_drafts(
            max_emails=args.max_emails,
            prompt=prompt,
            unread_only=args.unread_only,
            apply_labels=not args.no_labels,
            query=args.query
        )
        
        if not results:
            print("No emails to process.")
            return 0
        
        # Display summary
        print("\n" + "="*80)
        print("DRAFT GENERATION SUMMARY")
        print("="*80)
        
        successful = [r for r in results if r.get('draft_created')]
        failed = [r for r in results if 'error' in r or not r.get('draft_created')]
        
        print(f"Total Processed: {len(results)}")
        print(f"Drafts Created: {len(successful)}")
        print(f"Failed: {len(failed)}")
        
        if successful:
            print("\n✅ Drafts created for:")
            for r in successful[:10]:
                print(f"  - {r['subject'][:60]}")
                if r.get('labels_applied'):
                    print(f"    Labels: {', '.join(r['labels_applied'])}")
            if len(successful) > 10:
                print(f"  ... and {len(successful) - 10} more")
        
        if failed:
            print("\n❌ Failed:")
            for r in failed[:5]:
                print(f"  - {r.get('subject', r.get('email_id', 'Unknown'))}")
                if 'error' in r:
                    print(f"    Error: {r['error']}")
        
        print("="*80 + "\n")
        
        # Save results if requested
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"Results saved to: {args.output}\n")
        
        return 0
        
    except Exception as e:
        logger.error(f"Failed to generate drafts: {e}", exc_info=True)
        return 1


def cmd_preview(args) -> int:
    """Preview draft generation without creating drafts."""
    logger = logging.getLogger(__name__)
    
    if not check_credentials():
        return 1
    
    try:
        gmail = GmailClient()
        processor = EmailProcessor(gmail_client=gmail)
        
        messages = gmail.get_messages(
            max_results=args.count,
            unread_only=args.unread_only,
            query=args.query
        )
        
        if not messages:
            print("No messages found to preview.")
            return 0
        
        prompt = args.prompt
        print(f"\nPreviewing {len(messages)} email(s) with prompt: '{prompt}'\n")
        
        for message in messages:
            processor.preview_draft(message, prompt, context=args.context)
        
        return 0
        
    except Exception as e:
        logger.error(f"Failed to preview drafts: {e}", exc_info=True)
        return 1


def cmd_apply_labels(args) -> int:
    """Apply labels to emails based on LLM suggestions."""
    logger = logging.getLogger(__name__)
    
    if not check_credentials():
        return 1
    
    try:
        gmail = GmailClient()
        processor = EmailProcessor(gmail_client=gmail)
        
        messages = gmail.get_messages(
            max_results=args.max_emails,
            unread_only=args.unread_only,
            query=args.query
        )
        
        if not messages:
            print("No messages to label.")
            return 0
        
        print(f"\nApplying labels to {len(messages)} email(s)...")
        
        results = processor.apply_labels_to_emails(
            messages,
            custom_rules=args.rules
        )
        
        successful = [r for r in results if r.get('success')]
        
        print("\n" + "="*80)
        print("LABEL APPLICATION SUMMARY")
        print("="*80)
        print(f"Total Processed: {len(results)}")
        print(f"Successfully Labeled: {len(successful)}")
        
        if successful:
            print("\n✅ Labels applied:")
            for r in successful[:20]:
                print(f"  - {r['subject'][:60]}")
                print(f"    Labels: {', '.join(r['labels_applied'])}")
        
        print("="*80 + "\n")
        
        return 0
        
    except Exception as e:
        logger.error(f"Failed to apply labels: {e}", exc_info=True)
        return 1


def cmd_test_llm(args) -> int:
    """Test LLM connection."""
    logger = logging.getLogger(__name__)
    
    try:
        print(f"Testing connection to Ollama at {settings.ollama_host}...")
        print(f"Using model: {settings.ollama_model}\n")
        
        llm = LLMClient()
        
        if llm.check_availability():
            print("✅ LLM service is available!")
            
            if args.test_generation:
                print("\nTesting draft generation...")
                test_email = {
                    'subject': 'Meeting request for next week',
                    'from': 'colleague@example.com',
                    'to': 'you@example.com',
                    'body': 'Hi! Can we schedule a meeting next week to discuss the project?',
                    'snippet': 'Can we schedule a meeting next week...'
                }
                
                result = llm.generate_draft(test_email, "Accept the meeting politely")
                print("\nTest Draft:")
                print(json.dumps(result, indent=2))
            
            return 0
        else:
            print("❌ LLM service is not available.")
            print(f"\nMake sure Ollama is running and model '{settings.ollama_model}' is available.")
            print(f"Run: ollama pull {settings.ollama_model}")
            return 1
            
    except Exception as e:
        logger.error(f"Failed to test LLM: {e}", exc_info=True)
        print(f"❌ Error: {e}")
        return 1


def cmd_labels(args) -> int:
    """List Gmail labels."""
    logger = logging.getLogger(__name__)
    
    if not check_credentials():
        return 1
    
    try:
        gmail = GmailClient()
        labels = gmail.get_labels()
        
        print(f"\nFound {len(labels)} label(s):\n")
        
        for name, label_id in sorted(labels.items()):
            if args.show_all or not (name.upper() == name and name in ['INBOX', 'SPAM', 'TRASH', 'UNREAD', 'STARRED', 'IMPORTANT', 'SENT', 'DRAFT', 'CATEGORY_PERSONAL', 'CATEGORY_SOCIAL', 'CATEGORY_PROMOTIONS', 'CATEGORY_UPDATES', 'CATEGORY_FORUMS']):
                print(f"  {name}")
        
        print()
        return 0
        
    except Exception as e:
        logger.error(f"Failed to list labels: {e}", exc_info=True)
        return 1


def cmd_whoami(args) -> int:
    """Show current authenticated Gmail account."""
    logger = logging.getLogger(__name__)
    
    if not check_credentials():
        return 1
    
    try:
        gmail = GmailClient()
        profile = gmail.get_profile()
        
        if not profile:
            print("❌ Failed to retrieve account information")
            return 1
        
        print("\n" + "="*60)
        print("Current Gmail Account")
        print("="*60)
        print(f"Email Address: {profile.get('emailAddress', 'Unknown')}")
        print(f"Total Messages: {profile.get('messagesTotal', 'N/A')}")
        print(f"Total Threads: {profile.get('threadsTotal', 'N/A')}")
        print("="*60 + "\n")
        
        return 0
        
    except Exception as e:
        logger.error(f"Failed to get account info: {e}", exc_info=True)
        return 1


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Gmail Draft Generator - Auto-generate email drafts using local LLM'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Generate drafts command
    generate_parser = subparsers.add_parser(
        'generate',
        help='Generate draft responses for emails'
    )
    generate_parser.add_argument(
        'prompt',
        help='Prompt for how to respond (e.g., "Reply professionally and decline")'
    )
    generate_parser.add_argument(
        '-n', '--max-emails',
        type=int,
        default=10,
        help='Maximum number of emails to process (default: 10)'
    )
    generate_parser.add_argument(
        '--all',
        dest='unread_only',
        action='store_false',
        help='Process all emails, not just unread'
    )
    generate_parser.add_argument(
        '--no-labels',
        action='store_true',
        help='Do not apply labels to emails'
    )
    generate_parser.add_argument(
        '-q', '--query',
        help='Additional Gmail search query (e.g., "from:someone@example.com")'
    )
    generate_parser.add_argument(
        '-o', '--output',
        help='Save results to JSON file'
    )
    generate_parser.set_defaults(func=cmd_generate_drafts)
    
    # Preview command
    preview_parser = subparsers.add_parser(
        'preview',
        help='Preview draft generation without creating drafts'
    )
    preview_parser.add_argument(
        'prompt',
        help='Prompt for how to respond'
    )
    preview_parser.add_argument(
        '-n', '--count',
        type=int,
        default=3,
        help='Number of emails to preview (default: 3)'
    )
    preview_parser.add_argument(
        '--all',
        dest='unread_only',
        action='store_false',
        help='Preview all emails, not just unread'
    )
    preview_parser.add_argument(
        '-q', '--query',
        help='Gmail search query'
    )
    preview_parser.add_argument(
        '--context',
        help='Additional context for the LLM'
    )
    preview_parser.set_defaults(func=cmd_preview)
    
    # Apply labels command
    labels_parser = subparsers.add_parser(
        'apply-labels',
        help='Apply labels to emails based on content'
    )
    labels_parser.add_argument(
        '-n', '--max-emails',
        type=int,
        default=20,
        help='Maximum number of emails to label (default: 20)'
    )
    labels_parser.add_argument(
        '--all',
        dest='unread_only',
        action='store_false',
        help='Label all emails, not just unread'
    )
    labels_parser.add_argument(
        '-q', '--query',
        help='Gmail search query'
    )
    labels_parser.add_argument(
        '--rules',
        help='Custom rules for label suggestion'
    )
    labels_parser.set_defaults(func=cmd_apply_labels)
    
    # Test LLM command
    test_parser = subparsers.add_parser(
        'test-llm',
        help='Test LLM connection'
    )
    test_parser.add_argument(
        '--test-generation',
        action='store_true',
        help='Test draft generation'
    )
    test_parser.set_defaults(func=cmd_test_llm)
    
    # List labels command
    list_labels_parser = subparsers.add_parser(
        'labels',
        help='List all Gmail labels'
    )
    list_labels_parser.add_argument(
        '--show-all',
        action='store_true',
        help='Show system labels too'
    )
    list_labels_parser.set_defaults(func=cmd_labels)
    
    # Whoami command
    whoami_parser = subparsers.add_parser(
        'whoami',
        help='Show current authenticated Gmail account'
    )
    whoami_parser.set_defaults(func=cmd_whoami)
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = 'DEBUG' if args.verbose else settings.log_level
    setup_logging(log_level)
    
    # Run command
    if hasattr(args, 'func'):
        return args.func(args)
    else:
        parser.print_help()
        return 0


if __name__ == '__main__':
    sys.exit(main())
