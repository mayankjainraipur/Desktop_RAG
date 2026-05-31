"""
Configuration Management for LocalRAG Backend

Handles application settings with environment variable support and validation.
"""

import os
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings with validation.
    
    Settings can be overridden via environment variables with APP_ prefix.
    Example: APP_DEBUG=true, APP_PORT=8001
    """
    
    # Server configuration
    host: str = Field(default="127.0.0.1", description="Server host")
    port: int = Field(default=8000, description="Server port")
    debug: bool = Field(default=False, description="Debug mode")
    
    # Database configuration
    database_url: str = Field(
        default="sqlite:///./data/localrag.db",
        description="SQLite database URL"
    )
    
    # Vector store configuration
    chroma_persist_directory: str = Field(
        default="./data/chroma",
        description="ChromaDB persistence directory"
    )
    chroma_collection_name: str = Field(
        default="documents",
        description="ChromaDB collection name"
    )
    
    # Ollama configuration
    ollama_url: str = Field(
        default="http://localhost:11434",
        description="Ollama API URL"
    )
    ollama_embedding_model: str = Field(
        default="nomic-embed-text",
        description="Ollama embedding model"
    )
    ollama_chat_model: str = Field(
        default="llama3",
        description="Ollama chat model"
    )
    ollama_timeout: int = Field(
        default=120,
        description="Ollama request timeout in seconds"
    )
    
    # Chunking configuration
    chunk_size: int = Field(
        default=1000,
        ge=100,
        le=5000,
        description="Text chunk size in characters"
    )
    chunk_overlap: int = Field(
        default=200,
        ge=0,
        description="Chunk overlap in characters"
    )
    
    # Retrieval configuration
    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of chunks to retrieve"
    )
    similarity_threshold: float = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description="Minimum similarity score"
    )
    
    # Indexing configuration
    indexing_workers: int = Field(
        default=2,
        ge=1,
        le=8,
        description="Number of parallel indexing workers"
    )
    
    # Logging configuration
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )
    log_file: Optional[str] = Field(
        default="./logs/backend.log",
        description="Log file path"
    )
    
    # Cloud fallback configuration (optional)
    cloud_fallback_enabled: bool = Field(
        default=False,
        description="Enable cloud fallback providers"
    )
    cloud_provider: Optional[str] = Field(
        default=None,
        description="Cloud provider: openai, anthropic, google"
    )
    cloud_api_key: Optional[str] = Field(
        default=None,
        description="Cloud provider API key (encrypted)"
    )
    cloud_model: Optional[str] = Field(
        default=None,
        description="Cloud provider model name"
    )
    
    model_config = SettingsConfigDict(
        env_prefix="APP_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    @field_validator("chunk_overlap")
    @classmethod
    def validate_chunk_overlap(cls, v: int, info) -> int:
        """Ensure chunk overlap is less than chunk size."""
        chunk_size = info.data.get("chunk_size", 1000)
        if v >= chunk_size:
            raise ValueError(f"chunk_overlap ({v}) must be less than chunk_size ({chunk_size})")
        return v
    
    @field_validator("ollama_url")
    @classmethod
    def validate_ollama_url(cls, v: str) -> str:
        """Ensure Ollama URL is valid."""
        if not v.startswith(("http://", "https://")):
            raise ValueError("ollama_url must start with http:// or https://")
        return v.rstrip("/")
    
    def get_data_dir(self) -> Path:
        """Get the data directory path."""
        return Path("./data")
    
    def get_logs_dir(self) -> Path:
        """Get the logs directory path."""
        return Path("./logs")
    
    def ensure_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        self.get_data_dir().mkdir(parents=True, exist_ok=True)
        self.get_logs_dir().mkdir(parents=True, exist_ok=True)
        Path(self.chroma_persist_directory).mkdir(parents=True, exist_ok=True)


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Uses lru_cache to ensure settings are loaded only once.
    """
    settings = Settings()
    settings.ensure_directories()
    return settings
