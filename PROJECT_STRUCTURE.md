# Project Structure

## Directory Layout

```
faris/
│
├── 📄 Core Application Files
│   ├── main.py                    # Main CLI entry point
│   ├── gmail_client.py            # Gmail API interface
│   ├── llm_client.py              # Ollama LLM interface
│   ├── email_processor.py         # Email processing orchestration
│   └── config.py                  # Configuration management
│
├── 📋 Configuration Files
│   ├── requirements.txt           # Python dependencies
│   ├── .env                       # Environment variables (not in git)
│   ├── env.example                # Example environment file
│   ├── .gitignore                 # Git ignore rules
│   ├── credentials.json           # Gmail OAuth credentials (not in git)
│   └── credentials.json.example   # Example credentials format
│
├── 🔧 Setup & Automation Scripts
│   ├── setup.sh                   # Initial setup script
│   └── run_daily.sh               # Automated processing script
│
├── 📚 Documentation
│   ├── README.md                  # Main documentation
│   ├── QUICKSTART.md              # Quick start guide
│   ├── ARCHITECTURE.md            # Technical architecture
│   ├── CRON_SETUP.md              # Automation guide
│   └── PROJECT_STRUCTURE.md       # This file
│
├── 📜 Legal
│   └── LICENSE                    # MIT License
│
└── 📊 Generated at Runtime
    ├── token.json                 # OAuth token (not in git)
    ├── venv/                      # Virtual environment (not in git)
    └── logs/                      # Processing logs (not in git)
        ├── processing_*.log
        └── results_*.json
```

## File Descriptions

### Core Application

| File | Purpose | Key Features |
|------|---------|-------------|
| `main.py` | CLI entry point | Commands: process, preview, test-llm, labels |
| `gmail_client.py` | Gmail API wrapper | OAuth2, email retrieval, label management |
| `llm_client.py` | LLM integration | Ollama API, email analysis, JSON parsing |
| `email_processor.py` | Processing logic | Orchestration, batch processing, summaries |
| `config.py` | Configuration | Environment variables, validation, defaults |

### Configuration

| File | Purpose | In Git? |
|------|---------|---------|
| `requirements.txt` | Python dependencies | ✅ Yes |
| `.env` | User environment config | ❌ No |
| `env.example` | Environment template | ✅ Yes |
| `.gitignore` | Git exclusions | ✅ Yes |
| `credentials.json` | Gmail OAuth secrets | ❌ No |
| `credentials.json.example` | Credentials template | ✅ Yes |

### Scripts

| Script | Purpose | Executable |
|--------|---------|-----------|
| `setup.sh` | Initial project setup | ✅ Yes |
| `run_daily.sh` | Automated processing | ✅ Yes |

### Documentation

| File | Content | Audience |
|------|---------|----------|
| `README.md` | Complete guide | All users |
| `QUICKSTART.md` | Fast setup | New users |
| `ARCHITECTURE.md` | Technical details | Developers |
| `CRON_SETUP.md` | Automation setup | Advanced users |
| `PROJECT_STRUCTURE.md` | File organization | Contributors |

## Module Dependencies

```
main.py
  ├── imports: email_processor, gmail_client, llm_client, config
  └── calls: All command functions
  
email_processor.py
  ├── imports: gmail_client, llm_client, config
  └── orchestrates: Email analysis and labeling
  
gmail_client.py
  ├── imports: google.auth, googleapiclient, config
  └── manages: Gmail API operations
  
llm_client.py
  ├── imports: ollama, config
  └── manages: LLM inference
  
config.py
  ├── imports: pydantic, pydantic_settings
  └── provides: Application settings
```

## Data Flow

```
User Command (CLI)
      ↓
   main.py
      ↓
email_processor.py
      ↓
   ┌──┴──┐
   ↓     ↓
gmail_client.py   llm_client.py
   ↓                  ↓
Gmail API        Ollama API
   ↓                  ↓
Email Data      AI Analysis
   └──┬──┘
      ↓
   Results → User
```

## Setup Flow

```
1. Clone/Download
   ↓
2. run setup.sh
   ├── Create venv
   ├── Install dependencies
   └── Copy env.example → .env
   ↓
3. Setup Gmail API
   ├── Google Cloud Console
   ├── Enable Gmail API
   └── Download credentials.json
   ↓
4. Setup Ollama
   ├── Install Ollama
   ├── Start service
   └── Pull model
   ↓
5. First Run
   ├── OAuth authentication
   └── Save token.json
   ↓
6. Ready to Use! 🎉
```

## Configuration Hierarchy

```
1. Default Values (in config.py)
   ↓
2. Environment Variables (.env file)
   ↓
3. Command-line Arguments (highest priority)
```

## Security Layers

```
┌─────────────────────────────────────┐
│  .gitignore                         │  ← Prevents committing secrets
├─────────────────────────────────────┤
│  credentials.json (OAuth secrets)   │  ← Google Cloud credentials
│  token.json (User tokens)           │  ← User-specific access
│  .env (Configuration)               │  ← Local settings
├─────────────────────────────────────┤
│  Local Ollama (No external calls)   │  ← Privacy-focused AI
└─────────────────────────────────────┘
```

## Development Workflow

### Making Changes

```bash
# 1. Activate environment
source venv/bin/activate

# 2. Make changes to Python files
nano gmail_client.py  # or your editor

# 3. Test changes
python main.py test-llm
python main.py preview -n 1

# 4. Test with dry run
python main.py process --dry-run -n 5

# 5. If good, process for real
python main.py process -n 10
```

### Adding New Features

1. **New LLM Analysis**: Edit `llm_client.py` → `_build_analysis_prompt()`
2. **New Gmail Operations**: Add methods to `gmail_client.py`
3. **New Processing Logic**: Add methods to `email_processor.py`
4. **New Commands**: Add to `main.py` subparsers
5. **New Config**: Add to `config.py` Settings class

### Testing Strategy

```bash
# Unit testing
python main.py test-llm --test-analysis

# Integration testing
python main.py preview -n 1

# End-to-end testing
python main.py process --dry-run -n 5
```

## Customization Points

### Easy Customizations
1. **LLM Model**: Change `OLLAMA_MODEL` in `.env`
2. **Batch Size**: Change `MAX_EMAILS_PER_RUN` in `.env`
3. **Email Query**: Modify query in `gmail_client.get_messages()`
4. **Schedule**: Edit `run_daily.sh` and cron

### Medium Customizations
1. **Categories**: Edit prompt in `llm_client._build_analysis_prompt()`
2. **Label Structure**: Modify `email_processor.process_email()`
3. **Summary Format**: Change `email_processor.get_processing_summary()`
4. **Commands**: Add new commands in `main.py`

### Advanced Customizations
1. **Different LLM Backend**: Implement new LLM client class
2. **Database Storage**: Add persistence layer
3. **Web Interface**: Add Flask/FastAPI server
4. **Multi-account**: Extend authentication system

## File Size Expectations

| Category | Typical Size |
|----------|-------------|
| Python files | 5-25 KB each |
| Documentation | 5-20 KB each |
| credentials.json | ~1 KB |
| token.json | ~2 KB |
| Log files | 1-10 KB per run |
| Results JSON | 10-100 KB depending on batch size |

## Maintenance

### Regular Tasks
- Review logs in `logs/` directory
- Update dependencies: `pip install -r requirements.txt --upgrade`
- Clean old logs: `find logs/ -mtime +30 -delete`
- Check disk space for logs

### Occasional Tasks
- Refresh OAuth token (automatic, but watch for expiration)
- Update Ollama models: `ollama pull deepseek-r1:14b`
- Review and adjust categories/tags
- Update Gmail API scopes if needed

## Troubleshooting Quick Reference

| Issue | Check File | Solution |
|-------|-----------|----------|
| Import errors | `requirements.txt` | `pip install -r requirements.txt` |
| OAuth issues | `credentials.json` | Re-download from Google Cloud |
| Token expired | `token.json` | Delete and re-authenticate |
| LLM errors | `llm_client.py` + Ollama | Check `ollama serve` is running |
| Config issues | `.env` | Compare with `env.example` |
| Permission denied | Scripts | `chmod +x *.sh` |

---

## Quick Reference Commands

```bash
# Setup
./setup.sh

# Test
python main.py test-llm
python main.py preview

# Run
python main.py process

# Automate
./run_daily.sh
crontab -e  # Add scheduled run

# Debug
python main.py -v process --dry-run
```

---

**For detailed information, see [README.md](README.md)**

