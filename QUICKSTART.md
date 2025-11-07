# Quick Start - Gmail Draft Generator

Get auto-generating email drafts in 5 minutes!

## Step 1: Install Dependencies

```bash
./setup.sh
source venv/bin/activate
```

## Step 2: Install Ollama

```bash
# macOS
brew install ollama

# Start Ollama
ollama serve

# Pull model (in new terminal)
ollama pull deepseek-r1:14b
```

## Step 3: Setup Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project and enable Gmail API
3. Create OAuth 2.0 credentials (Desktop app)
4. Download as `credentials.json`

## Step 4: Authenticate

```bash
python main.py test-llm
# Select your Gmail account when browser opens
```

## Step 5: Generate Your First Drafts

```bash
# Preview what drafts would look like (no changes)
python main.py preview "Reply professionally and accept" -n 3

# Actually generate drafts
python main.py generate "Reply professionally and accept" -n 10

# Check Gmail - you'll see draft responses!
```

## Common Commands

```bash
# Generate drafts with custom prompt
python main.py generate "Decline politely" -n 10

# Preview first
python main.py preview "Accept meeting, suggest Tuesday" -n 5

# Apply labels automatically
python main.py apply-labels -n 20

# Check your account
python main.py whoami
```

## Examples

```bash
# Accept all meeting invites
python main.py generate "Accept meeting enthusiastically" -q "subject:meeting invitation"

# Decline sales emails
python main.py generate "Not interested, unsubscribe" -q "from:sales@"

# Label newsletters
python main.py apply-labels -q "from:newsletter" --rules "Label as newsletter"
```

## Troubleshooting

**LLM not working?**
```bash
ollama serve
ollama pull deepseek-r1:14b
```

**Wrong Gmail account?**
```bash
rm token.json
python main.py test-llm  # Re-authenticate
```

**Need help?**
```bash
python main.py generate --help
```

That's it! 🎉
