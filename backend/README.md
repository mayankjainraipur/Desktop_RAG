# LocalRAG Desktop - FastAPI Backend

Privacy-first RAG backend for local document chat using FastAPI, ChromaDB, and Ollama.

## Project Structure

```
backend/
├── app/
│   ├── __init__.py                    # Package initialization (v0.1.0)
│   │
│   ├── api/                           # API layer
│   │   ├── __init__.py
│   │   └── routes/                    # HTTP endpoints
│   │       ├── __init__.py
│   │       ├── health.py              # Health check endpoint
│   │       ├── folders.py             # Folder management
│   │       ├── chat.py                # Chat interactions
│   │       ├── conversations.py       # Conversation management
│   │       ├── settings.py            # Settings configuration
│   │       └── sources.py             # Source document retrieval
│   │
│   ├── core/                          # Core utilities
│   │   ├── __init__.py
│   │   ├── config.py                  # Configuration management
│   │   └── logging_config.py          # Logging setup
│   │
│   ├── models/                        # Data models
│   │   ├── __init__.py
│   │   ├── conversation.py            # Conversation models
│   │   └── folder.py                  # Folder models
│   │
│   └── services/                      # Business logic
│       ├── __init__.py
│       ├── database.py                # Database service
│       ├── vector_store.py            # ChromaDB integration
│       ├── ollama.py                  # Ollama API client
│       ├── indexing_queue.py          # Background processing
│       ├── folder_service.py          # Folder management
│       └── rag_service.py             # RAG operations
│
├── main.py                            # Application entry point
├── requirements.txt                   # Production dependencies
├── requirements-dev.txt               # Development dependencies
└── README.md                          # This file
```

## Quick Start

### Prerequisites

- Python 3.10+
- Ollama installed and running (http://localhost:11434)

### Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install -r requirements-dev.txt
```

### Running the Backend

```bash
# Run with Python
python main.py

# Or with uvicorn directly (with auto-reload)
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

The backend will be available at: http://127.0.0.1:8000

### API Documentation

Once running, visit:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Configuration

Configuration is managed via environment variables or `.env` file.

### Environment Variables

All settings can be overridden with `APP_` prefix:

```bash
# Server
APP_HOST=127.0.0.1
APP_PORT=8000
APP_DEBUG=false

# Database
APP_DATABASE_URL=sqlite:///./data/localrag.db

# Vector Store
APP_CHROMA_PERSIST_DIRECTORY=./data/chroma
APP_CHROMA_COLLECTION_NAME=documents

# Ollama
APP_OLLAMA_URL=http://localhost:11434
APP_OLLAMA_EMBEDDING_MODEL=nomic-embed-text
APP_OLLAMA_CHAT_MODEL=llama3
APP_OLLAMA_TIMEOUT=120

# Chunking
APP_CHUNK_SIZE=1000
APP_CHUNK_OVERLAP=200

# Retrieval
APP_TOP_K=5
APP_SIMILARITY_THRESHOLD=0.7

# Indexing
APP_INDEXING_WORKERS=2

# Logging
APP_LOG_LEVEL=INFO
APP_LOG_FILE=./logs/backend.log
```

### Default Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `host` | 127.0.0.1 | Server host |
| `port` | 8000 | Server port |
| `debug` | false | Debug mode |
| `database_url` | sqlite:///./data/localrag.db | SQLite database path |
| `chroma_persist_directory` | ./data/chroma | ChromaDB storage |
| `ollama_url` | http://localhost:11434 | Ollama API URL |
| `ollama_embedding_model` | nomic-embed-text | Embedding model |
| `ollama_chat_model` | llama3 | Chat model |
| `chunk_size` | 1000 | Text chunk size (chars) |
| `chunk_overlap` | 200 | Chunk overlap (chars) |
| `top_k` | 5 | Number of results to retrieve |
| `similarity_threshold` | 0.7 | Minimum similarity score |
| `indexing_workers` | 2 | Parallel indexing workers |

## API Endpoints

### Health Check
- `GET /api/health` - System health status

### Folders
- `GET /api/folders` - List all folders
- `POST /api/folders` - Add new folder
- `DELETE /api/folders/{id}` - Remove folder
- `POST /api/folders/{id}/reindex` - Reindex folder

### Chat
- `POST /api/chat` - Send chat message (streaming)

### Conversations
- `GET /api/conversations` - List conversations
- `POST /api/conversations` - Create conversation
- `GET /api/conversations/{id}` - Get conversation details
- `DELETE /api/conversations/{id}` - Delete conversation

### Settings
- `GET /api/settings` - Get current settings
- `POST /api/settings` - Update settings

### Sources
- `GET /api/sources/{id}` - Get source document details

## Architecture

### Components

1. **FastAPI Application** (`main.py`)
   - Application initialization
   - Middleware configuration (CORS)
   - Router registration
   - Lifespan management

2. **Configuration** (`app/core/config.py`)
   - Pydantic-based settings
   - Environment variable support
   - Validation rules
   - Directory management

3. **Logging** (`app/core/logging_config.py`)
   - Structured logging
   - Privacy filters (no content/queries logged)
   - File rotation (10MB max, 5 backups)
   - Console and file handlers

4. **API Routes** (`app/api/routes/`)
   - RESTful endpoints
   - Request/response models
   - Error handling

5. **Services** (`app/services/`)
   - Database operations
   - Vector store management
   - Ollama integration
   - Background processing

6. **Models** (`app/models/`)
   - Pydantic data models
   - Validation logic

### Data Flow

```
User Request
    ↓
FastAPI Router
    ↓
Service Layer
    ↓
├─→ Database (SQLite)
├─→ Vector Store (ChromaDB)
└─→ Ollama (Embeddings/LLM)
    ↓
Response
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_config.py
```

### Code Style

This project follows:
- PEP 8 style guide
- Type hints for all functions
- Docstrings for all modules, classes, and functions

### Adding New Endpoints

1. Create route file in `app/api/routes/`
2. Define router and endpoints
3. Register router in `main.py`
4. Add tests in `tests/`

Example:

```python
# app/api/routes/example.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/example")
async def example_endpoint():
    return {"message": "Hello World"}
```

```python
# main.py
from app.api.routes import example

app.include_router(example.router, prefix="/api", tags=["example"])
```

## Privacy & Security

### Local-First
- All operations run locally by default
- No external network requests (except Ollama)
- No telemetry or analytics

### Privacy-Safe Logging
- Document content NOT logged
- User queries NOT logged (production)
- API keys redacted
- File paths partially redacted

### Secure Storage
- API keys encrypted using OS keyring
- SQLite database for metadata
- ChromaDB for vector embeddings

## Troubleshooting

### Ollama Connection Failed

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama
ollama serve
```

### Import Errors

```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### Port Already in Use

```bash
# Change port via environment variable
APP_PORT=8001 python main.py
```

## License

See main project LICENSE file.

## Contributing

See main project CONTRIBUTING.md file.
