"""Configuration management for the Gmail AI Assistant."""

from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    # Gmail API Configuration
    gmail_credentials_path: str = "credentials.json"
    gmail_token_path: str = "token.json"
    gmail_scopes: str = "https://www.googleapis.com/auth/gmail.modify"
    
    # Ollama Configuration
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "deepseek-r1:14b"
    
    # Email Processing Configuration
    max_emails_per_run: int = 50
    process_unread_only: bool = True
    
    # Logging
    log_level: str = "INFO"
    
    @property
    def gmail_scopes_list(self) -> List[str]:
        """Convert comma-separated scopes to list."""
        return [scope.strip() for scope in self.gmail_scopes.split(",")]
    
    @property
    def credentials_path(self) -> Path:
        """Get Path object for credentials."""
        return Path(self.gmail_credentials_path)
    
    @property
    def token_path(self) -> Path:
        """Get Path object for token."""
        return Path(self.gmail_token_path)


# Global settings instance
settings = Settings()

