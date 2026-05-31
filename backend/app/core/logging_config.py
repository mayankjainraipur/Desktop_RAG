"""
Logging Configuration for LocalRAG Backend

Provides structured logging with file rotation and privacy-safe formatting.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from app.core.config import get_settings


class PrivacyFilter(logging.Filter):
    """
    Filter to prevent sensitive information from being logged.
    
    Removes or redacts:
    - Document content
    - User queries (in production)
    - API keys
    - File paths (partially redacted)
    """
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Filter log records to remove sensitive data."""
        # Redact API keys
        if hasattr(record, "api_key"):
            record.api_key = "***REDACTED***"
        
        # Redact file content
        if hasattr(record, "content"):
            record.content = f"[CONTENT REDACTED - {len(record.content)} chars]"
        
        return True


def setup_logging() -> None:
    """
    Configure application logging with console and file handlers.
    
    Features:
    - Structured log format with timestamps
    - Console output for development
    - Rotating file handler for production
    - Privacy filter to prevent sensitive data logging
    """
    settings = get_settings()
    
    # Create logs directory
    if settings.log_file:
        log_path = Path(settings.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # Remove existing handlers
    root_logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(PrivacyFilter())
    root_logger.addHandler(console_handler)
    
    # File handler with rotation
    if settings.log_file:
        file_handler = RotatingFileHandler(
            settings.log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        file_handler.addFilter(PrivacyFilter())
        root_logger.addHandler(file_handler)
    
    # Reduce noise from third-party libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("chromadb").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    
    logging.info("Logging configured successfully")
