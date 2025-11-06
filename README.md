# Gmail AI Assistant Faris 🤖📧

An intelligent email organization assistant that uses a local LLM (via Ollama) to automatically categorize, tag, and prioritize your Gmail emails. All processing happens locally on your machine, ensuring privacy and control over your data.

## Features

- 🏷️ **Automatic Tagging**: AI-powered email tagging based on content analysis
- 📁 **Smart Categorization**: Organize emails into meaningful categories
- ⚡ **Priority Detection**: Identify high, medium, and low priority emails
- 🔒 **Privacy-Focused**: Uses local LLM (Ollama) - no data sent to external services
- 🔄 **Batch Processing**: Process multiple emails efficiently
- 👀 **Preview Mode**: Preview analysis before applying changes
- 📊 **Summary Reports**: Get insights about your email patterns

## Architecture

The project consists of four main components:

1. **Gmail Client** (`gmail_client.py`): Handles Gmail API authentication and operations
2. **LLM Client** (`llm_client.py`): Interfaces with Ollama for local AI analysis
3. **Email Processor** (`email_processor.py`): Orchestrates email analysis and labeling
4. **Main Application** (`main.py`): CLI interface for all operations

## Prerequisites

- Python 3.8 or higher
- [Ollama](https://ollama.ai/) installed and running
- A Google Cloud project with Gmail API enabled
- Gmail API credentials (OAuth 2.0)

## Installation

### 1. Clone or Setup the Repository

```bash
cd /path/to/faris
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or create a virtual environment (recommended):

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Install and Setup Ollama

Install Ollama from [ollama.ai](https://ollama.ai/):

```bash
# On macOS
brew install ollama

# On Linux
curl -fsSL https://ollama.ai/install.sh | sh
```

Start the Ollama service:

```bash
ollama serve
```

Pull a model (in a new terminal):

```bash
# Recommended models:
ollama pull llama2          # Fast, good balance
ollama pull mistral         # Alternative option
ollama pull llama2:13b      # Better quality, slower
```

### 4. Setup Gmail API

#### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Note your project name/ID

#### Step 2: Enable Gmail API

1. In the Cloud Console, go to "APIs & Services" > "Library"
2. Search for "Gmail API"
3. Click on it and press "Enable"

#### Step 3: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. If prompted, configure the OAuth consent screen:
   - Choose "External" (unless you have a Google Workspace)
   - Fill in required fields (app name, user support email, developer email)
   - Add scope: `https://www.googleapis.com/auth/gmail.modify`
   - Add yourself as a test user
4. Choose "Desktop app" as the application type
5. Name it (e.g., "Gmail AI Assistant")
6. Click "Create"
7. Download the credentials JSON file
8. Save it as `credentials.json` in the project directory

### 5. Configure Environment

Copy the example environment file and adjust settings:

```bash
cp env.example .env
```

Edit `.env` with your preferences:

```bash
# Gmail API Configuration
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json
GMAIL_SCOPES=https://www.googleapis.com/auth/gmail.modify

# Ollama Configuration
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama2

# Email Processing Configuration
MAX_EMAILS_PER_RUN=50
PROCESS_UNREAD_ONLY=true

# Logging
LOG_LEVEL=INFO
```

## Usage

### First Run - Authentication

On first run, you'll be prompted to authenticate with Google:

```bash
python main.py test-llm
```

This will:
1. Open your browser for Google authentication
2. Ask you to grant permissions
3. Save the token for future use

### Test LLM Connection

Verify Ollama is working:

```bash
python main.py test-llm

# Test with sample analysis
python main.py test-llm --test-analysis
```

### Preview Email Analysis

Preview how emails will be categorized without making changes:

```bash
# Preview 5 most recent unread emails
python main.py preview

# Preview 10 emails
python main.py preview -n 10

# Preview all emails (not just unread)
python main.py preview --all
```

### Process Emails

Analyze and tag emails:

```bash
# Process unread emails (dry run - no changes)
python main.py process --dry-run

# Process and apply labels
python main.py process

# Process up to 100 emails
python main.py process -n 100

# Process all emails (not just unread)
python main.py process --all

# Mark emails as read after processing
python main.py process --mark-read

# Save detailed results to JSON
python main.py process -o results.json
```

### List Labels

View all Gmail labels:

```bash
# List user and AI-generated labels
python main.py labels

# Include system labels (INBOX, SPAM, etc.)
python main.py labels --show-system
```

### Verbose Output

Enable debug logging for any command:

```bash
python main.py -v process
```

## Label Structure

The assistant creates labels with the following structure:

- `AI/[Category]` - Email categories (e.g., AI/Work, AI/Personal, AI/Finance)
- `AI/Priority/[Level]` - Priority levels (High, Medium, Low)
- `AI/Tag/[Tag]` - Specific tags (e.g., AI/Tag/invoice, AI/Tag/meeting)

## How It Works

1. **Fetch Emails**: The Gmail client retrieves emails using the Gmail API
2. **Parse Content**: Extracts subject, sender, body, and metadata
3. **AI Analysis**: Sends email content to local LLM (Ollama) for analysis
4. **Generate Tags**: LLM suggests categories, tags, and priority levels
5. **Apply Labels**: Creates/applies Gmail labels based on AI suggestions
6. **Summary**: Generates statistics about processed emails

## Customization

### Change LLM Model

Edit `.env`:

```bash
OLLAMA_MODEL=mistral  # or llama2:13b, etc.
```

### Adjust Processing Limits

Edit `.env`:

```bash
MAX_EMAILS_PER_RUN=100
```

### Modify Analysis Prompt

Edit `llm_client.py` and customize the `_build_analysis_prompt` method to change how emails are analyzed.

## Troubleshooting

### "Credentials file not found"

Make sure `credentials.json` exists in the project directory. Download it from Google Cloud Console.

### "LLM service is not available"

1. Check if Ollama is running: `ollama list`
2. Verify the model is installed: `ollama pull llama2`
3. Check the host in `.env`: `OLLAMA_HOST=http://localhost:11434`

### "Invalid authentication credentials"

Delete `token.json` and re-authenticate:

```bash
rm token.json
python main.py test-llm
```

### Rate Limiting

Gmail API has quota limits. If you hit limits:
- Reduce `MAX_EMAILS_PER_RUN` in `.env`
- Wait before processing more emails
- Check your quota in Google Cloud Console

### Slow Processing

- Use a smaller/faster model: `OLLAMA_MODEL=llama2:7b`
- Reduce batch size: `MAX_EMAILS_PER_RUN=10`
- Ensure Ollama has adequate resources (CPU/RAM)

## Development

### Project Structure

```
faris/
├── main.py              # CLI entry point
├── gmail_client.py      # Gmail API wrapper
├── llm_client.py        # Ollama LLM interface
├── email_processor.py   # Email processing logic
├── config.py            # Configuration management
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables (not in git)
├── .gitignore          # Git ignore rules
├── credentials.json     # Gmail API credentials (not in git)
└── README.md           # This file
```

### Running Tests

```bash
# Test LLM
python main.py test-llm --test-analysis

# Preview without changes
python main.py preview -n 1

# Dry run
python main.py process --dry-run -n 5
```

### Adding Custom Categories

The LLM suggests categories based on the prompt in `llm_client.py`. To add custom categories, modify the prompt to include your desired categories.

## Privacy & Security

- ✅ All AI processing happens locally on your machine
- ✅ No email content sent to external services
- ✅ OAuth 2.0 for secure Gmail authentication
- ✅ Credentials stored locally
- ⚠️ `credentials.json` and `token.json` contain sensitive data - keep them secure
- ⚠️ Never commit these files to version control

## License

This project is provided as-is for personal use. Modify and extend as needed.

## Contributing

Feel free to:
- Report issues
- Suggest improvements
- Submit pull requests
- Share your customizations

## Acknowledgments

- Built with [Google Gmail API](https://developers.google.com/gmail/api)
- Powered by [Ollama](https://ollama.ai/) for local LLM inference
- Uses various open-source LLM models

---

**Happy email organizing! 🎉**

