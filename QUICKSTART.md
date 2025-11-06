# Quick Start Guide

Get up and running with Gmail AI Assistant in 5 minutes!

## Prerequisites Check

- ✅ Python 3.8+ installed
- ✅ Ollama installed and running
- ✅ Gmail account

## Step-by-Step Setup

### 1. Install Dependencies

```bash
# Run the setup script
./setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Setup Ollama

```bash
# Install Ollama (if not already installed)
# macOS:
brew install ollama

# Linux:
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama service (in a separate terminal)
ollama serve

# Pull a model
ollama pull llama2
```

### 3. Setup Gmail API

#### Quick Method:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download as `credentials.json` and place in project root

#### Detailed Instructions:

See [README.md](README.md#4-setup-gmail-api) for step-by-step guide.

### 4. Configure Environment

```bash
cp env.example .env
# Edit .env if you want to change any settings
```

### 5. Test Everything

```bash
# Activate virtual environment (if not already)
source venv/bin/activate

# Test LLM connection
python main.py test-llm

# This will open a browser for Gmail authentication on first run
# Grant the necessary permissions

# Test email preview (no changes made)
python main.py preview -n 5
```

### 6. Process Your First Emails

```bash
# Dry run (analyze without applying labels)
python main.py process --dry-run -n 10

# If it looks good, apply labels
python main.py process -n 10

# View results in Gmail!
```

## Common Commands

```bash
# Preview 5 unread emails
python main.py preview

# Process 50 unread emails
python main.py process

# Process all emails (not just unread)
python main.py process --all -n 100

# View all labels
python main.py labels

# Verbose mode for debugging
python main.py -v process
```

## Troubleshooting

### "Credentials file not found"

Download `credentials.json` from Google Cloud Console and place in project directory.

### "LLM service is not available"

```bash
# Check if Ollama is running
ollama list

# Start Ollama if needed
ollama serve

# Pull model if missing
ollama pull llama2
```

### Import Errors

```bash
# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## What Labels Will Be Created?

The assistant creates labels like:

- `AI/Work` - Work-related emails
- `AI/Personal` - Personal emails
- `AI/Finance` - Financial emails
- `AI/Priority/High` - High priority
- `AI/Priority/Medium` - Medium priority
- `AI/Priority/Low` - Low priority
- `AI/Tag/invoice` - Contains invoice
- `AI/Tag/meeting` - Meeting requests
- And many more based on content!

## Next Steps

- Read [README.md](README.md) for detailed documentation
- Customize the LLM prompts in `llm_client.py`
- Adjust settings in `.env`
- Set up a cron job for automatic processing
- Explore the code and extend functionality!

---

**Need Help?** Check the full [README.md](README.md) for detailed troubleshooting and configuration options.

