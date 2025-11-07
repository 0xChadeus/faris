# Usage Examples

This document provides practical examples of using the Gmail AI Assistant.

## Basic Usage Examples

### Example 1: First Time Setup and Test

```bash
# Run setup
./setup.sh

# Activate virtual environment
source venv/bin/activate

# Test Ollama connection
python main.py test-llm

# Test with actual analysis
python main.py test-llm --test-analysis

# Preview your first email
python main.py preview -n 1
```

**Expected Output:**
```
Testing connection to Ollama at http://localhost:11434...
Using model: deepseek-r1:14b

✅ LLM service is available and working!

Testing email analysis...

Test Analysis Results:
{
  "tags": ["invoice", "billing"],
  "category": "Finance",
  "priority": "medium",
  "summary": "Monthly invoice notification",
  "reasoning": "Email from billing department about invoice..."
}
```

### Example 2: Preview Emails Before Processing

```bash
# Preview 3 unread emails
python main.py preview -n 3
```

**Expected Output:**
```
Previewing 3 email(s)...

================================================================================
Subject: Project Update - Q4 2025
From: manager@company.com
Date: Mon, 4 Nov 2025 10:30:00 -0800
--------------------------------------------------------------------------------
Category: Work
Priority: high
Tags: project, deadline, review

Summary: Project status update with upcoming deadlines

Reasoning: Email from manager containing project updates and mentions of 
deadlines, indicating work-related content requiring attention.
================================================================================

[... more emails ...]
```

### Example 3: Dry Run Processing

```bash
# Process 10 emails without applying labels
python main.py process --dry-run -n 10
```

**Expected Output:**
```
================================================================================
PROCESSING SUMMARY
================================================================================
Total Processed: 10
Successful: 10
Errors: 0

Categories:
  - Work: 6
  - Personal: 2
  - Finance: 1
  - Shopping: 1

Priorities:
  - high: 2
  - medium: 6
  - low: 2

Top Tags:
  - meeting: 3
  - project: 2
  - invoice: 2
  - family: 1
  - order: 1
================================================================================
```

### Example 4: Process and Apply Labels

```bash
# Process 20 unread emails and apply labels
python main.py process -n 20
```

### Example 5: Process and Mark as Read

```bash
# Process, apply labels, and mark as read
python main.py process -n 50 --mark-read
```

### Example 6: Process All Emails

```bash
# Process all emails (not just unread)
python main.py process --all -n 100
```

### Example 7: View Gmail Labels

```bash
# List all labels
python main.py labels
```

**Expected Output:**
```
Found 25 label(s):

AI-Generated Labels:
  AI/Work (Label_123)
  AI/Personal (Label_124)
  AI/Finance (Label_125)
  AI/Priority/High (Label_126)
  AI/Priority/Medium (Label_127)
  AI/Priority/Low (Label_128)
  AI/Tag/meeting (Label_129)
  AI/Tag/invoice (Label_130)

User Labels:
  Projects (Label_456)
  Travel (Label_457)
```

### Example 8: Save Detailed Results

```bash
# Process and save results to JSON file
python main.py process -n 30 -o analysis_results.json

# View the results
cat analysis_results.json | jq
```

### Example 9: Verbose Mode for Debugging

```bash
# Run with detailed logging
python main.py -v process -n 5
```

**Expected Output:**
```
2025-11-04 10:30:00 - __main__ - INFO - Starting email processing...
2025-11-04 10:30:01 - gmail_client - INFO - Loaded existing credentials
2025-11-04 10:30:02 - gmail_client - INFO - Gmail service initialized
2025-11-04 10:30:03 - llm_client - INFO - Initialized LLM client with model 'deepseek-r1:14b'
2025-11-04 10:30:04 - email_processor - DEBUG - Processing email 1/5...
[... detailed logs ...]
```

## Advanced Examples

### Example 10: Custom Batch Processing Script

Create a custom script for specific needs:

```bash
#!/bin/bash
# custom_process.sh

source venv/bin/activate

# Process work emails only
python main.py process \
    -n 50 \
    --mark-read \
    -o "results/work_$(date +%Y%m%d).json"

echo "Work emails processed!"
```

### Example 11: Process Specific Email Query

Modify `email_processor.py` to add custom query:

```python
# Process emails from a specific sender
messages = gmail.get_messages(
    max_results=50,
    unread_only=True,
    query="from:newsletter@example.com"
)
```

### Example 12: Multiple Models Comparison

Test different LLM models:

```bash
# Test with different models
OLLAMA_MODEL=deepseek-r1:14b python main.py preview -n 3
OLLAMA_MODEL=llama2 python main.py preview -n 3
OLLAMA_MODEL=mistral python main.py preview -n 3
```

## Real-World Scenarios

### Scenario 1: Daily Morning Email Triage

```bash
#!/bin/bash
# morning_triage.sh

source venv/bin/activate

echo "Good morning! Processing overnight emails..."

# Process up to 100 unread emails
python main.py process -n 100 -o "logs/morning_$(date +%Y%m%d).json"

# Show summary
echo ""
echo "Check your Gmail for organized emails!"
```

### Scenario 2: Weekly Email Cleanup

```bash
#!/bin/bash
# weekly_cleanup.sh

source venv/bin/activate

echo "Running weekly email organization..."

# Process all emails from last week
python main.py process --all -n 500

# Mark newsletters as read
# (Could add custom logic here)

echo "Weekly cleanup complete!"
```

### Scenario 3: High-Priority Email Detection

Create a script to find high-priority emails:

```bash
#!/bin/bash
# find_urgent.sh

source venv/bin/activate

# Process recent emails
python main.py process -n 20 -o urgent_check.json

# Extract high-priority emails
jq '.[] | select(.analysis.priority == "high") | .subject' urgent_check.json

# Could send notification here
```

### Scenario 4: Email Analytics

Generate email statistics:

```bash
#!/bin/bash
# email_stats.sh

source venv/bin/activate

# Process last 100 emails
python main.py process --all -n 100 -o email_analysis.json

# Generate statistics
echo "Email Statistics:"
echo "================="

echo -n "Total Emails: "
jq '. | length' email_analysis.json

echo -n "High Priority: "
jq '[.[] | select(.analysis.priority == "high")] | length' email_analysis.json

echo -n "Work Emails: "
jq '[.[] | select(.analysis.category == "Work")] | length' email_analysis.json

echo ""
echo "Top Tags:"
jq '[.[] | .analysis.tags[]] | group_by(.) | map({tag: .[0], count: length}) | sort_by(.count) | reverse | .[0:5]' email_analysis.json
```

## Integration Examples

### Example 13: Webhook Trigger (Future Enhancement)

```python
# webhook_listener.py (concept)

from flask import Flask, request
from email_processor import EmailProcessor

app = Flask(__name__)
processor = EmailProcessor()

@app.route('/process', methods=['POST'])
def process_emails():
    data = request.json
    email_id = data.get('email_id')
    
    # Process single email
    result = processor.process_email_by_id(email_id)
    return result

if __name__ == '__main__':
    app.run(port=5000)
```

### Example 14: Slack Notification

```bash
#!/bin/bash
# process_with_slack.sh

source venv/bin/activate

# Process emails
python main.py process -n 50 -o results.json

# Send summary to Slack
HIGH_PRIORITY=$(jq '[.[] | select(.analysis.priority == "high")] | length' results.json)

curl -X POST $SLACK_WEBHOOK_URL \
  -H 'Content-Type: application/json' \
  -d "{\"text\":\"Processed 50 emails. Found $HIGH_PRIORITY high-priority items.\"}"
```

### Example 15: Email Report Generation

```python
# generate_report.py

import json
from datetime import datetime

# Load results
with open('results.json', 'r') as f:
    results = json.load(f)

# Generate HTML report
html = f"""
<html>
<head><title>Email Report - {datetime.now().strftime('%Y-%m-%d')}</title></head>
<body>
    <h1>Email Processing Report</h1>
    <p>Total Processed: {len(results)}</p>
    
    <h2>High Priority Emails:</h2>
    <ul>
"""

for result in results:
    if result['analysis']['priority'] == 'high':
        html += f"<li>{result['subject']} - {result['from']}</li>\n"

html += """
    </ul>
</body>
</html>
"""

# Save report
with open('email_report.html', 'w') as f:
    f.write(html)

print("Report generated: email_report.html")
```

## Troubleshooting Examples

### Example 16: Debug Authentication

```bash
# Remove token and re-authenticate
rm token.json
python main.py -v test-llm
```

### Example 17: Test LLM with Custom Email

Edit `llm_client.py` temporarily:

```python
# Add test function
def test_custom_email():
    client = LLMClient()
    
    test_email = {
        'subject': 'Your custom subject here',
        'from': 'sender@example.com',
        'to': 'you@example.com',
        'body': 'Email content here...',
        'snippet': 'Preview text...'
    }
    
    result = client.analyze_email(test_email)
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    test_custom_email()
```

Run it:
```bash
python llm_client.py
```

### Example 18: Check Ollama Models

```bash
# List available models
ollama list

# Pull specific models
ollama pull deepseek-r1:14b
ollama pull llama2
ollama pull mistral

# Test different models
for model in deepseek-r1:14b llama2 mistral; do
    echo "Testing $model..."
    OLLAMA_MODEL=$model python main.py test-llm --test-analysis
done
```

## Performance Examples

### Example 19: Benchmark Processing Speed

```bash
#!/bin/bash
# benchmark.sh

source venv/bin/activate

echo "Benchmarking email processing..."

# Test with different batch sizes
for size in 5 10 25 50; do
    echo "Processing $size emails..."
    time python main.py process -n $size > /dev/null 2>&1
done
```

### Example 20: Optimize for Large Batches

```bash
# Process 500 emails in smaller chunks to avoid timeouts
for i in {1..10}; do
    echo "Processing batch $i..."
    python main.py process -n 50 --mark-read
    sleep 5  # Brief pause between batches
done
```

## Tips and Tricks

### Using jq for JSON Analysis

```bash
# Count emails by category
jq 'group_by(.analysis.category) | map({category: .[0].analysis.category, count: length})' results.json

# Find all emails with specific tag
jq '.[] | select(.analysis.tags[] == "invoice")' results.json

# Extract subjects of high-priority emails
jq '.[] | select(.analysis.priority == "high") | .subject' results.json

# Average priority distribution
jq '[.[] | .analysis.priority] | group_by(.) | map({priority: .[0], count: length})' results.json
```

### Shell Aliases

Add to your `.bashrc` or `.zshrc`:

```bash
alias gmail-process='cd /Users/saze/Documents/projects/faris && source venv/bin/activate && python main.py process'
alias gmail-preview='cd /Users/saze/Documents/projects/faris && source venv/bin/activate && python main.py preview'
alias gmail-labels='cd /Users/saze/Documents/projects/faris && source venv/bin/activate && python main.py labels'
```

---

**Want more examples?** Check out the [README.md](README.md) for additional use cases and configuration options!

