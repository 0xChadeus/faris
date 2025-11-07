# Gmail Draft Generator 🤖✉️

Auto-generate email draft responses and apply labels using a local LLM (via Ollama). All processing happens locally on your machine for complete privacy.

## What It Does

1. **Generate Draft Responses** - AI writes draft replies to your emails based on custom prompts
2. **Apply Labels** - Automatically label emails based on content
3. **Custom Prompts** - Tell the AI how to respond ("decline politely", "accept enthusiastically", etc.)
4. **Local Processing** - Everything runs on your machine using Ollama

## Quick Start

```bash
# Setup
./setup.sh
source venv/bin/activate

# Test LLM
python main.py test-llm

# Check your Gmail account
python main.py whoami

# Preview drafts (no changes made)
python main.py preview "Reply professionally and suggest meeting next week" -n 3

# Generate drafts
python main.py generate "Reply professionally and suggest meeting next week" -n 10

# Apply labels
python main.py apply-labels -n 20
```

## Prerequisites

- Python 3.8+
- [Ollama](https://ollama.ai/) with deepseek-r1:14b model
- Gmail API credentials (OAuth 2.0)

## Installation

### 1. Install Dependencies

```bash
./setup.sh
```

Or manually:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Install Ollama & Pull Model

```bash
# Install Ollama
brew install ollama  # macOS
# or visit https://ollama.ai for other platforms

# Start Ollama
ollama serve

# Pull model
ollama pull deepseek-r1:14b
```

### 3. Setup Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download credentials as `credentials.json` in project directory

### 4. Configure

```bash
cp env.example .env
# Edit .env if needed
```

### 5. Authenticate

```bash
python main.py test-llm
# Browser will open - select your Gmail account and grant permissions
```

## Usage

### Generate Draft Responses

```bash
# Generate drafts with custom prompt
python main.py generate "Reply professionally and decline the meeting" -n 10

# Generate for specific sender
python main.py generate "Accept and suggest alternative time" -q "from:colleague@example.com"

# Generate without applying labels
python main.py generate "Reply with enthusiasm" --no-labels

# Save results to file
python main.py generate "Politely decline" -o results.json
```

### Preview Drafts (No Changes)

```bash
# Preview what drafts would look like
python main.py preview "Reply professionally" -n 3

# Preview with context
python main.py preview "Respond as project manager" --context "Project deadline is Friday"

# Preview specific query
python main.py preview "Accept invitation" -q "subject:invitation"
```

### Apply Labels

```bash
# Apply labels based on email content
python main.py apply-labels -n 20

# With custom rules
python main.py apply-labels --rules "Label as 'urgent' if deadline mentioned"

# For specific query
python main.py apply-labels -q "from:newsletter@example.com"
```

### Other Commands

```bash
# Check which account is authenticated
python main.py whoami

# List all labels
python main.py labels

# Test LLM with example
python main.py test-llm --test-generation

# Verbose mode
python main.py -v generate "Reply politely"
```

## Examples

### Accept Meeting Request
```bash
python main.py generate "Accept meeting and suggest Tuesday at 2pm" -q "subject:meeting"
```

### Decline Sales Emails
```bash
python main.py generate "Politely decline, not interested" -q "from:sales@"
```

### Newsletter Responses
```bash
python main.py generate "Thank them and unsubscribe" -q "label:newsletters"
```

### Apply Work Labels
```bash
python main.py apply-labels --rules "Label as 'urgent-work' if from boss or mentions deadline"
```

## Configuration

Edit `.env` file:

```bash
# Gmail API
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json

# Ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=deepseek-r1:14b

# Processing
MAX_EMAILS_PER_RUN=50
PROCESS_UNREAD_ONLY=true

# Logging
LOG_LEVEL=INFO
```

## Switching Gmail Accounts

```bash
# Check current account
python main.py whoami

# Switch accounts
rm token.json
python main.py test-llm  # Will prompt for new account
```

## Troubleshooting

### "Credentials not found"
Download `credentials.json` from Google Cloud Console

### "LLM service unavailable"
```bash
ollama serve  # Start Ollama
ollama pull deepseek-r1:14b  # Pull model
```

### "Authentication error"
```bash
rm token.json
python main.py test-llm  # Re-authenticate
```

## Privacy

- ✅ All AI processing is local
- ✅ No email content sent to external services
- ✅ You control your data

## Project Structure

```
faris/
├── main.py              # CLI interface
├── gmail_client.py      # Gmail API wrapper
├── llm_client.py        # Ollama LLM client
├── email_processor.py   # Draft & label logic
├── config.py            # Configuration
├── requirements.txt     # Dependencies
├── .env                 # Your settings
└── README.md           # This file
```

## Development

```bash
# Activate environment
source venv/bin/activate

# Test changes
python main.py preview "Test prompt" -n 1

# Run with debug logging
python main.py -v generate "Test"
```

## License

MIT License - Use freely
