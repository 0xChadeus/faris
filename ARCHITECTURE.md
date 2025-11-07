# Architecture Documentation

## Overview

The Gmail AI Assistant is designed as a modular, privacy-focused email organization system that uses local LLM inference to categorize and tag emails automatically.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         User                                 │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                    main.py (CLI)                             │
│  - Command-line interface                                    │
│  - Argument parsing                                          │
│  - Command orchestration                                     │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              email_processor.py                              │
│  - Orchestrates Gmail and LLM clients                        │
│  - Batch processing logic                                    │
│  - Label management                                          │
│  - Summary generation                                        │
└────────┬────────────────────────────────────────┬───────────┘
         │                                        │
         ▼                                        ▼
┌────────────────────────┐          ┌────────────────────────┐
│   gmail_client.py      │          │    llm_client.py       │
│  - OAuth2 auth         │          │  - Ollama integration  │
│  - Gmail API calls     │          │  - Email analysis      │
│  - Email parsing       │          │  - JSON formatting     │
│  - Label operations    │          │  - Error handling      │
└────────┬───────────────┘          └────────┬───────────────┘
         │                                    │
         ▼                                    ▼
┌────────────────────────┐          ┌────────────────────────┐
│   Gmail API            │          │   Ollama API           │
│  (Google Cloud)        │          │   (Local Service)      │
└────────────────────────┘          └────────────────────────┘
```

## Components

### 1. Configuration (`config.py`)

**Purpose**: Centralized configuration management using Pydantic

**Key Features**:
- Environment variable loading from `.env`
- Type validation
- Default values
- Path resolution

**Settings**:
- Gmail API credentials paths
- Ollama host and model
- Processing parameters
- Logging configuration

### 2. Gmail Client (`gmail_client.py`)

**Purpose**: Interface with Gmail API for email operations

**Key Responsibilities**:
- OAuth2 authentication flow
- Token management (refresh/persist)
- Email retrieval and parsing
- Label creation and application
- Message modification

**Methods**:
- `authenticate()`: Handle OAuth2 flow
- `get_messages()`: Fetch emails with filters
- `parse_message()`: Extract structured data
- `add_labels()`: Apply labels to messages
- `create_label()`: Create new Gmail labels
- `mark_as_read()`: Mark messages as read

**Data Flow**:
```
Gmail API → Raw Message → Parse → Structured Dict
{
  'id': str,
  'subject': str,
  'from': str,
  'to': str,
  'body': str,
  'labels': List[str],
  'snippet': str
}
```

### 3. LLM Client (`llm_client.py`)

**Purpose**: Interface with local LLM via Ollama for email analysis

**Key Responsibilities**:
- Ollama service communication
- Prompt engineering
- Response parsing and validation
- Error handling with fallbacks

**Methods**:
- `analyze_email()`: Analyze single email
- `batch_analyze_emails()`: Process multiple emails
- `check_availability()`: Verify Ollama service
- `suggest_custom_tags()`: Generate tag suggestions

**Analysis Output**:
```json
{
  "tags": ["tag1", "tag2"],
  "category": "Work",
  "priority": "high",
  "summary": "Brief summary",
  "reasoning": "Explanation"
}
```

**Prompt Strategy**:
- System prompt defines output format
- User prompt includes email metadata and content
- JSON format enforcement
- Temperature control for consistency

### 4. Email Processor (`email_processor.py`)

**Purpose**: Orchestrate email analysis and labeling

**Key Responsibilities**:
- Coordinate Gmail and LLM clients
- Manage label cache
- Apply analysis results as labels
- Generate processing summaries

**Processing Flow**:
```
1. Fetch emails from Gmail
2. For each email:
   a. Parse email content
   b. Send to LLM for analysis
   c. Create/get label IDs
   d. Apply labels to email
   e. Optionally mark as read
3. Generate summary statistics
```

**Label Hierarchy**:
```
AI/
├── [Category]/
│   ├── Work
│   ├── Personal
│   ├── Finance
│   └── ...
├── Priority/
│   ├── High
│   ├── Medium
│   └── Low
└── Tag/
    ├── invoice
    ├── meeting
    └── ...
```

### 5. Main Application (`main.py`)

**Purpose**: CLI interface and command orchestration

**Commands**:
- `process`: Analyze and tag emails
- `preview`: Preview analysis without changes
- `test-llm`: Verify LLM connectivity
- `labels`: List Gmail labels

**Features**:
- Argument parsing
- Logging setup
- Credential verification
- Error handling
- Summary reporting

## Data Flow

### Complete Processing Flow

```
1. User runs: python main.py process
                    ↓
2. main.py validates credentials
                    ↓
3. EmailProcessor initialized
   - Creates GmailClient
   - Creates LLMClient
   - Loads label cache
                    ↓
4. GmailClient.get_messages()
   - Authenticate via OAuth2
   - Query Gmail API
   - Return raw messages
                    ↓
5. For each message:
   a. GmailClient.parse_message()
      → Structured email dict
                    ↓
   b. LLMClient.analyze_email()
      - Build prompt
      - Call Ollama API
      - Parse JSON response
      → Analysis dict
                    ↓
   c. EmailProcessor.process_email()
      - Get/create label IDs
      - Apply labels via Gmail API
      → Processing result
                    ↓
6. Generate summary statistics
                    ↓
7. Display results to user
```

## Security Considerations

### 1. Authentication
- OAuth2 for Gmail (industry standard)
- Token refresh mechanism
- Secure token storage in `token.json`

### 2. Data Privacy
- All AI processing happens locally
- No email content sent to external services
- Credentials stored locally only

### 3. Sensitive Files
- `credentials.json`: OAuth2 client secrets
- `token.json`: User access tokens
- `.env`: Configuration secrets

**All excluded from version control via `.gitignore`**

## Extensibility

### Adding New Features

#### Custom Categories
Modify prompt in `llm_client.py`:
```python
def _build_analysis_prompt(self, email_data):
    # Add custom categories to prompt
    categories = ["Work", "Personal", "Custom1", "Custom2"]
```

#### New Commands
Add to `main.py`:
```python
def cmd_new_feature(args):
    # Implementation
    pass

# In main():
new_parser = subparsers.add_parser('new-feature')
new_parser.set_defaults(func=cmd_new_feature)
```

#### Different LLM Backends
Implement new client following `LLMClient` interface:
```python
class CustomLLMClient:
    def analyze_email(self, email_data):
        # Custom implementation
        pass
```

## Performance Considerations

### Bottlenecks
1. **Gmail API Rate Limits**: 250 quota units per user per second
2. **LLM Inference Time**: 1-5 seconds per email (model dependent)
3. **Network I/O**: API calls for each operation

### Optimization Strategies
1. **Batch Processing**: Process multiple emails in one run
2. **Label Caching**: Reduce API calls for label operations
3. **Smaller Models**: Use faster LLM models (llama2:7b instead of deepseek-r1:14b)
4. **Query Filtering**: Only fetch unread/relevant emails

## Error Handling

### Layered Approach
```
1. Individual operation errors
   → Log and continue
   
2. Client-level errors
   → Retry with backoff
   
3. Critical errors (auth, config)
   → Fail fast with clear message
```

### Recovery Strategies
- **Token expired**: Automatic refresh
- **LLM unavailable**: Default fallback analysis
- **API rate limit**: Exponential backoff
- **Invalid response**: Use default values

## Testing Strategy

### Manual Testing
```bash
# Unit tests
python main.py test-llm --test-analysis

# Integration tests
python main.py preview -n 1

# End-to-end tests
python main.py process --dry-run -n 5
```

### Future Improvements
- Add unit tests with pytest
- Mock Gmail and Ollama APIs
- CI/CD pipeline
- Integration test suite

## Deployment Considerations

### Local Deployment
- Single-user workstation
- Personal email organization
- Manual or cron execution

### Server Deployment
- Multi-user support would require:
  - User isolation
  - Credential management per user
  - Queue system for processing
  - Resource allocation

### Scaling
- Current: Single-user, single-threaded
- Future: 
  - Multi-threading for batch processing
  - Database for tracking processed emails
  - Web UI for management
  - Webhook support for real-time processing

## Dependencies

### Core Dependencies
- `google-api-python-client`: Gmail API
- `google-auth`: OAuth2 authentication
- `ollama`: LLM integration
- `pydantic`: Configuration management

### Why These Choices?
- **Google APIs**: Official, well-maintained
- **Ollama**: Easy local LLM deployment
- **Pydantic**: Type safety and validation
- **No heavy frameworks**: Keep it lightweight

## Future Enhancements

### Potential Features
1. **Web UI**: Flask/FastAPI dashboard
2. **Rules Engine**: User-defined tagging rules
3. **Multiple Accounts**: Support multiple Gmail accounts
4. **Smart Filters**: Learn from user corrections
5. **Email Templates**: Auto-generate responses
6. **Analytics**: Email pattern insights
7. **Backup/Export**: Email data backup
8. **Mobile App**: Mobile interface

### Technical Debt
- Add comprehensive unit tests
- Implement retry logic with exponential backoff
- Add rate limit handling
- Database for persistent state
- Async processing for better performance

---

**Last Updated**: November 2025

