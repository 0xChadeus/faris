#!/usr/bin/env python3
"""Main entry point for the Gmail AI Assistant."""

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
        print("5. Download the credentials and save as 'credentials.json' in this directory")
        print("\nFor detailed instructions, see the README.md file.\n")
        return False
    return True


def cmd_process(args) -> int:
    """Process emails command."""
    logger = logging.getLogger(__name__)
    
    if not check_credentials():
        return 1
    
    try:
        processor = EmailProcessor()
        
        logger.info("Starting email processing...")
        results = processor.process_batch(
            max_emails=args.max_emails,
            unread_only=args.unread_only,
            apply_labels=not args.dry_run,
            mark_read=args.mark_read
        )
        
        if not results:
            print("No emails to process.")
            return 0
        
        # Generate and display summary
        summary = processor.get_processing_summary(results)
        
        print("\n" + "="*80)
        print("PROCESSING SUMMARY")
        print("="*80)
        print(f"Total Processed: {summary['total_processed']}")
        print(f"Successful: {summary['successful']}")
        print(f"Errors: {summary['errors']}")
        
        if summary['categories']:
            print("\nCategories:")
            for category, count in sorted(summary['categories'].items()):
                print(f"  - {category}: {count}")
        
        if summary['priorities']:
            print("\nPriorities:")
            for priority, count in sorted(summary['priorities'].items()):
                print(f"  - {priority}: {count}")
        
        if summary['top_tags']:
            print("\nTop Tags:")
            for tag, count in summary['top_tags'][:10]:
                print(f"  - {tag}: {count}")
        
        print("="*80 + "\n")
        
        # Save detailed results if requested
        if args.output:
            output_path = Path(args.output)
            with open(output_path, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"Detailed results saved to: {output_path}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Failed to process emails: {e}", exc_info=True)
        return 1


def cmd_preview(args) -> int:
    """Preview email analysis command."""
    logger = logging.getLogger(__name__)
    
    if not check_credentials():
        return 1
    
    try:
        gmail = GmailClient()
        processor = EmailProcessor(gmail_client=gmail)
        
        # Fetch messages
        messages = gmail.get_messages(
            max_results=args.count,
            unread_only=args.unread_only
        )
        
        if not messages:
            print("No messages found to preview.")
            return 0
        
        print(f"\nPreviewing {len(messages)} email(s)...\n")
        
        for message in messages:
            processor.preview_email_analysis(message)
        
        return 0
        
    except Exception as e:
        logger.error(f"Failed to preview emails: {e}", exc_info=True)
        return 1


def cmd_test_llm(args) -> int:
    """Test LLM connection command."""
    logger = logging.getLogger(__name__)
    
    try:
        print(f"Testing connection to Ollama at {settings.ollama_host}...")
        print(f"Using model: {settings.ollama_model}\n")
        
        llm = LLMClient()
        
        if llm.check_availability():
            print("✅ LLM service is available and working!")
            
            # Test analysis
            if args.test_analysis:
                print("\nTesting email analysis...")
                test_email = {
                    'subject': 'Your monthly invoice is ready',
                    'from': 'billing@example.com',
                    'to': 'user@example.com',
                    'body': 'Your invoice for this month is now available. Please review and process payment.',
                    'snippet': 'Your invoice for this month is now available...'
                }
                
                analysis = llm.analyze_email(test_email)
                print("\nTest Analysis Results:")
                print(json.dumps(analysis, indent=2))
            
            return 0
        else:
            print("❌ LLM service is not available.")
            print("\nTroubleshooting:")
            print("1. Make sure Ollama is installed and running")
            print("2. Check that the Ollama service is accessible at the configured host")
            print(f"3. Verify the model '{settings.ollama_model}' is installed")
            print(f"   Run: ollama pull {settings.ollama_model}")
            return 1
            
    except Exception as e:
        logger.error(f"Failed to test LLM: {e}", exc_info=True)
        print(f"❌ Error: {e}")
        return 1


def cmd_labels(args) -> int:
    """List Gmail labels command."""
    logger = logging.getLogger(__name__)
    
    if not check_credentials():
        return 1
    
    try:
        gmail = GmailClient()
        labels = gmail.get_labels()
        
        print(f"\nFound {len(labels)} label(s):\n")
        
        # Group labels by prefix
        ai_labels = []
        system_labels = []
        user_labels = []
        
        for name, label_id in sorted(labels.items()):
            if name.startswith('AI/'):
                ai_labels.append((name, label_id))
            elif name.upper() == name and '_' not in name:
                system_labels.append((name, label_id))
            else:
                user_labels.append((name, label_id))
        
        if ai_labels:
            print("AI-Generated Labels:")
            for name, label_id in ai_labels:
                print(f"  {name} ({label_id})")
            print()
        
        if user_labels:
            print("User Labels:")
            for name, label_id in user_labels:
                print(f"  {name} ({label_id})")
            print()
        
        if args.show_system and system_labels:
            print("System Labels:")
            for name, label_id in system_labels:
                print(f"  {name} ({label_id})")
            print()
        
        return 0
        
    except Exception as e:
        logger.error(f"Failed to list labels: {e}", exc_info=True)
        return 1


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Gmail AI Assistant - Organize and tag emails using local LLM'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Process command
    process_parser = subparsers.add_parser(
        'process',
        help='Process and organize emails'
    )
    process_parser.add_argument(
        '-n', '--max-emails',
        type=int,
        default=settings.max_emails_per_run,
        help=f'Maximum number of emails to process (default: {settings.max_emails_per_run})'
    )
    process_parser.add_argument(
        '--all',
        dest='unread_only',
        action='store_false',
        help='Process all emails, not just unread'
    )
    process_parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Analyze emails without applying labels'
    )
    process_parser.add_argument(
        '--mark-read',
        action='store_true',
        help='Mark emails as read after processing'
    )
    process_parser.add_argument(
        '-o', '--output',
        help='Save detailed results to JSON file'
    )
    process_parser.set_defaults(func=cmd_process)
    
    # Preview command
    preview_parser = subparsers.add_parser(
        'preview',
        help='Preview email analysis without making changes'
    )
    preview_parser.add_argument(
        '-n', '--count',
        type=int,
        default=5,
        help='Number of emails to preview (default: 5)'
    )
    preview_parser.add_argument(
        '--all',
        dest='unread_only',
        action='store_false',
        help='Preview all emails, not just unread'
    )
    preview_parser.set_defaults(func=cmd_preview)
    
    # Test LLM command
    test_parser = subparsers.add_parser(
        'test-llm',
        help='Test LLM connection and availability'
    )
    test_parser.add_argument(
        '--test-analysis',
        action='store_true',
        help='Run a test email analysis'
    )
    test_parser.set_defaults(func=cmd_test_llm)
    
    # Labels command
    labels_parser = subparsers.add_parser(
        'labels',
        help='List Gmail labels'
    )
    labels_parser.add_argument(
        '--show-system',
        action='store_true',
        help='Show system labels (INBOX, SPAM, etc.)'
    )
    labels_parser.set_defaults(func=cmd_labels)
    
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

