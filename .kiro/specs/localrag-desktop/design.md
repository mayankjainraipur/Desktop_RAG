# Design Document: LocalRAG Desktop

## Overview

LocalRAG Desktop is a privacy-first desktop application that enables users to chat with their local documents using Retrieval-Augmented Generation (RAG). The application is built on a multi-layer architecture combining Tauri v2 for the desktop shell, React/TypeScript for the frontend, Python FastAPI for the backend API, ChromaDB for vector storage, and Ollama for local AI inference. The system operates entirely offline by default, ensuring no documents leave the user's machine unless explicitly configured to use cloud fallback providers.

The architecture follows a clear separation of concerns: the Tauri layer handles native OS integration and IPC, the React frontend provides the user interface, the FastAPI backend orchestrates document processing and RAG operations, ChromaDB manages vector embeddings, and Ollama provides local LLM and embedding capabilities. The application supports PDF, DOCX, TXT, and Markdown files, with automatic folder watching, conversation persistence, and citation tracking.

## Architecture

```mermaid
graph TD
    A[Tauri Desktop Shell] --> B[React/TypeScript Frontend]
    B --> C[Tauri IPC Bridge]
    C --> D[Python FastAPI Backend]
    D --> E[ChromaDB Vector Store]
    D --> F[Ollama Local AI]
    D --> G[SQLite Metadata DB]
    D --> H[Document Processors]
    H --> I[PDF Parser]
    H --> J[DOCX Parser]
    H --> K[Text Parser]
    D --> L[File Watcher Service]
    D --> M[Indexing Queue]
    D --> N[Cloud Fallback Optional]
    N --> O[OpenAI]
    N --> P[Anthropic]
    N --> Q[Google]
```


## Main Workflow Sequence Diagrams

### Document Indexing Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend API
    participant Q as Indexing Queue
    participant P as Document Parser
    participant O as Ollama
    participant C as ChromaDB
    participant S as SQLite

    U->>F: Add folder
    F->>B: POST /api/folders
    B->>S: Store folder metadata
    B->>Q: Enqueue folder scan
    Q->>P: Process files
    P->>P: Extract text & chunk
    P->>O: Generate embeddings
    O-->>P: Return embeddings
    P->>C: Store vectors
    P->>S: Store document metadata
    Q-->>B: Progress updates
    B-->>F: WebSocket progress
    F-->>U: Show progress UI
```


### Chat Query Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend API
    participant O as Ollama
    participant C as ChromaDB
    participant S as SQLite

    U->>F: Submit question
    F->>B: POST /api/chat
    B->>O: Generate query embedding
    O-->>B: Return embedding
    B->>C: Vector similarity search
    C-->>B: Return top K chunks
    B->>B: Build context prompt
    B->>O: Generate answer (streaming)
    O-->>B: Stream tokens
    B-->>F: Stream response
    F-->>U: Display answer
    B->>S: Store message
    B->>F: Send citations
    F-->>U: Display sources
```


## Components and Interfaces

### Component 1: Tauri Desktop Shell

**Purpose**: Provides native OS integration, window management, and IPC bridge between frontend and backend

**Interface**:
```typescript
interface TauriCommands {
  startBackend(): Promise<BackendStatus>
  stopBackend(): Promise<void>
  getBackendHealth(): Promise<HealthStatus>
  openFileExplorer(path: string): Promise<void>
  openSourceFile(filePath: string, page?: number): Promise<void>
}

interface BackendStatus {
  running: boolean
  port: number
  pid: number
}

interface HealthStatus {
  status: 'healthy' | 'unhealthy'
  ollamaConnected: boolean
  chromaConnected: boolean
}
```

**Responsibilities**:
- Launch and manage Python backend process
- Handle window lifecycle events
- Provide native file system access
- Manage application updates
- Handle system tray integration


### Component 2: React Frontend

**Purpose**: Provides user interface for chat, folder management, settings, and conversation history

**Interface**:
```typescript
interface ChatService {
  sendMessage(conversationId: string, message: string): AsyncGenerator<ChatResponse>
  getConversations(): Promise<Conversation[]>
  createConversation(title: string): Promise<Conversation>
  deleteConversation(id: string): Promise<void>
}

interface FolderService {
  getFolders(): Promise<Folder[]>
  addFolder(path: string, autoWatch: boolean): Promise<Folder>
  removeFolder(id: string): Promise<void>
  reindexFolder(id: string): Promise<void>
}

interface SettingsService {
  getSettings(): Promise<Settings>
  updateSettings(settings: Partial<Settings>): Promise<Settings>
}

interface ChatResponse {
  type: 'token' | 'sources' | 'done' | 'error'
  content?: string
  sources?: Source[]
  error?: string
}
```

**Responsibilities**:
- Render chat interface with streaming responses
- Manage folder list and indexing progress
- Display settings configuration
- Handle conversation history navigation
- Show source citations and context viewer


### Component 3: FastAPI Backend

**Purpose**: Orchestrates RAG operations, document processing, and data persistence

**Interface**:
```python
from fastapi import FastAPI, WebSocket
from pydantic import BaseModel
from typing import List, Optional, AsyncGenerator

class ChatRequest(BaseModel):
    conversation_id: str
    message: str
    top_k: int = 5

class ChatResponse(BaseModel):
    type: str  # 'token' | 'sources' | 'done' | 'error'
    content: Optional[str] = None
    sources: Optional[List[Source]] = None
    error: Optional[str] = None

class RAGService:
    async def process_query(self, query: str, top_k: int) -> AsyncGenerator[ChatResponse, None]:
        """Generate streaming response with citations"""
        pass
    
    async def retrieve_context(self, query_embedding: List[float], top_k: int) -> List[Chunk]:
        """Retrieve relevant chunks from vector store"""
        pass

class DocumentProcessor:
    async def process_file(self, file_path: str) -> List[Chunk]:
        """Parse, chunk, and embed document"""
        pass
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings via Ollama"""
        pass
```

**Responsibilities**:
- Handle HTTP API endpoints
- Manage WebSocket connections for streaming
- Coordinate document indexing pipeline
- Interface with Ollama for embeddings and LLM
- Manage ChromaDB and SQLite operations
- Run background indexing queue


### Component 4: Document Parser Pipeline

**Purpose**: Extract text from various file formats, chunk content, and prepare for embedding

**Interface**:
```python
from abc import ABC, abstractmethod
from typing import List

class DocumentParser(ABC):
    @abstractmethod
    def parse(self, file_path: str) -> str:
        """Extract text from document"""
        pass
    
    @abstractmethod
    def supports(self, file_path: str) -> bool:
        """Check if parser supports file type"""
        pass

class PDFParser(DocumentParser):
    def parse(self, file_path: str) -> str:
        """Extract text from PDF using pypdf"""
        pass

class DOCXParser(DocumentParser):
    def parse(self, file_path: str) -> str:
        """Extract text from DOCX using python-docx"""
        pass

class TextChunker:
    def chunk(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """Split text into overlapping chunks"""
        pass
```

**Responsibilities**:
- Detect file type from extension
- Extract raw text from documents
- Clean and normalize text
- Split text into semantic chunks with overlap
- Preserve metadata (page numbers, sections)


### Component 5: Embedding Service

**Purpose**: Abstract embedding generation to support multiple providers

**Interface**:
```python
from abc import ABC, abstractmethod
from typing import List

class EmbeddingProvider(ABC):
    @abstractmethod
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for list of texts"""
        pass
    
    @abstractmethod
    async def embed_query(self, query: str) -> List[float]:
        """Generate embedding for single query"""
        pass

class OllamaEmbedding(EmbeddingProvider):
    def __init__(self, base_url: str, model: str):
        self.base_url = base_url
        self.model = model
    
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Call Ollama embeddings API"""
        pass

class CloudEmbedding(EmbeddingProvider):
    """Future: OpenAI, Cohere, etc."""
    pass
```

**Responsibilities**:
- Provide unified interface for embedding generation
- Handle batching for efficiency
- Manage connection to Ollama
- Support future cloud providers
- Handle rate limiting and retries


### Component 6: Vector Store Service

**Purpose**: Manage vector storage and similarity search using ChromaDB

**Interface**:
```python
from typing import List, Dict, Any

class VectorStore:
    def __init__(self, persist_directory: str):
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection("documents")
    
    async def add_chunks(self, chunks: List[Chunk], embeddings: List[List[float]]) -> None:
        """Store chunks with embeddings"""
        pass
    
    async def search(self, query_embedding: List[float], top_k: int, 
                     filter: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        """Perform similarity search"""
        pass
    
    async def delete_by_folder(self, folder_id: str) -> None:
        """Remove all chunks from a folder"""
        pass
    
    async def delete_by_document(self, document_id: str) -> None:
        """Remove all chunks from a document"""
        pass

class SearchResult:
    chunk_id: str
    content: str
    metadata: Dict[str, Any]
    distance: float
```

**Responsibilities**:
- Initialize and manage ChromaDB collections
- Store document chunks with embeddings
- Perform vector similarity search
- Support metadata filtering
- Handle deletion and updates


### Component 7: File Watcher Service

**Purpose**: Monitor folders for file changes and trigger automatic reindexing

**Interface**:
```python
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from typing import Callable

class DocumentWatcher(FileSystemEventHandler):
    def __init__(self, on_created: Callable, on_modified: Callable, on_deleted: Callable):
        self.on_created_callback = on_created
        self.on_modified_callback = on_modified
        self.on_deleted_callback = on_deleted
    
    def on_created(self, event):
        """Handle file creation"""
        pass
    
    def on_modified(self, event):
        """Handle file modification"""
        pass
    
    def on_deleted(self, event):
        """Handle file deletion"""
        pass

class WatcherService:
    def start_watching(self, folder_path: str) -> None:
        """Start monitoring folder"""
        pass
    
    def stop_watching(self, folder_path: str) -> None:
        """Stop monitoring folder"""
        pass
```

**Responsibilities**:
- Monitor file system events in watched folders
- Debounce rapid changes
- Queue indexing jobs for new/modified files
- Remove embeddings for deleted files
- Handle folder renames and moves


### Component 8: Indexing Queue

**Purpose**: Manage background document processing without blocking UI

**Interface**:
```python
from asyncio import Queue
from typing import Optional
from enum import Enum

class JobType(Enum):
    INDEX_FILE = "index_file"
    INDEX_FOLDER = "index_folder"
    DELETE_FILE = "delete_file"
    REINDEX_FOLDER = "reindex_folder"

class IndexingJob:
    job_id: str
    job_type: JobType
    file_path: Optional[str]
    folder_id: Optional[str]
    priority: int

class IndexingQueue:
    def __init__(self, num_workers: int = 2):
        self.queue: Queue[IndexingJob] = Queue()
        self.workers: List[Worker] = []
    
    async def enqueue(self, job: IndexingJob) -> str:
        """Add job to queue"""
        pass
    
    async def get_progress(self) -> QueueProgress:
        """Get current queue status"""
        pass
    
    async def cancel_job(self, job_id: str) -> None:
        """Cancel pending job"""
        pass

class QueueProgress:
    total_jobs: int
    completed_jobs: int
    current_job: Optional[IndexingJob]
    estimated_time_remaining: Optional[int]
```

**Responsibilities**:
- Queue document processing jobs
- Manage worker pool for parallel processing
- Track progress and provide status updates
- Handle job cancellation
- Prioritize jobs (user-initiated vs automatic)


## Data Models

### Model 1: Folder

```typescript
interface Folder {
  id: string
  path: string
  name: string
  autoWatch: boolean
  createdAt: Date
  lastIndexedAt: Date | null
  documentCount: number
  status: 'idle' | 'indexing' | 'error'
}
```

**Validation Rules**:
- `path` must be absolute and exist on filesystem
- `path` must be unique across all folders
- `name` defaults to folder basename
- `autoWatch` defaults to false

### Model 2: Document

```python
class Document(BaseModel):
    id: str
    folder_id: str
    file_path: str
    file_name: str
    file_type: str  # 'pdf', 'docx', 'txt', 'md'
    file_size: int
    file_hash: str  # SHA256 for change detection
    created_at: datetime
    modified_at: datetime
    indexed_at: datetime
    chunk_count: int
```

**Validation Rules**:
- `file_path` must be absolute
- `file_type` must be in supported types
- `file_hash` must be SHA256 hex string
- `chunk_count` must be positive integer


### Model 3: Chunk

```python
class Chunk(BaseModel):
    id: str
    document_id: str
    folder_id: str
    content: str
    chunk_index: int  # Position in document
    start_char: int
    end_char: int
    metadata: Dict[str, Any]  # page_number, section, etc.
    created_at: datetime
```

**Validation Rules**:
- `content` must not be empty
- `chunk_index` must be non-negative
- `start_char` < `end_char`
- `metadata` may contain optional fields: page_number, section_title

### Model 4: Conversation

```typescript
interface Conversation {
  id: string
  title: string
  createdAt: Date
  updatedAt: Date
  messageCount: number
}

interface Message {
  id: string
  conversationId: string
  role: 'user' | 'assistant'
  content: string
  sources: Source[]
  timestamp: Date
}

interface Source {
  chunkId: string
  documentId: string
  fileName: string
  filePath: string
  content: string
  metadata: Record<string, any>
  relevanceScore: number
}
```

**Validation Rules**:
- `title` defaults to first 50 chars of first message
- `role` must be 'user' or 'assistant'
- `sources` only present for assistant messages
- `relevanceScore` between 0 and 1


### Model 5: Settings

```python
class OllamaSettings(BaseModel):
    url: str = "http://localhost:11434"
    embedding_model: str = "nomic-embed-text"
    chat_model: str = "llama3"
    timeout: int = 120

class CloudFallbackSettings(BaseModel):
    enabled: bool = False
    provider: Optional[str] = None  # 'openai', 'anthropic', 'google'
    api_key: Optional[str] = None  # Encrypted
    model: Optional[str] = None

class ChunkingSettings(BaseModel):
    chunk_size: int = 1000
    chunk_overlap: int = 200

class RetrievalSettings(BaseModel):
    top_k: int = 5
    similarity_threshold: float = 0.7

class Settings(BaseModel):
    ollama: OllamaSettings
    cloud_fallback: CloudFallbackSettings
    chunking: ChunkingSettings
    retrieval: RetrievalSettings
```

**Validation Rules**:
- `ollama.url` must be valid HTTP/HTTPS URL
- `chunking.chunk_size` must be between 100 and 5000
- `chunking.chunk_overlap` must be less than chunk_size
- `retrieval.top_k` must be between 1 and 20
- `retrieval.similarity_threshold` must be between 0 and 1
- `cloud_fallback.api_key` encrypted at rest using OS keyring


## Algorithmic Pseudocode

### Main Document Processing Algorithm

```python
async def process_document(file_path: str, folder_id: str) -> Document:
    """
    Process a document: parse, chunk, embed, and store.
    
    Preconditions:
    - file_path exists and is readable
    - folder_id exists in database
    - file type is supported
    
    Postconditions:
    - Document record created in database
    - All chunks stored in vector database
    - Returns complete Document object
    
    Loop Invariants:
    - All processed chunks have valid embeddings
    - Chunk indices are sequential and start from 0
    """
    # Step 1: Validate file and compute hash
    assert os.path.exists(file_path), "File must exist"
    file_hash = compute_sha256(file_path)
    
    # Check if already indexed with same hash
    existing_doc = await db.get_document_by_path(file_path)
    if existing_doc and existing_doc.file_hash == file_hash:
        return existing_doc  # No changes, skip reprocessing
    
    # Step 2: Parse document
    parser = get_parser_for_file(file_path)
    assert parser is not None, "File type must be supported"
    
    raw_text = parser.parse(file_path)
    assert len(raw_text) > 0, "Extracted text must not be empty"
    
    # Step 3: Chunk text
    settings = await get_settings()
    chunker = TextChunker(
        chunk_size=settings.chunking.chunk_size,
        overlap=settings.chunking.chunk_overlap
    )
    chunks = chunker.chunk(raw_text)
    assert len(chunks) > 0, "Must produce at least one chunk"
    
    # Step 4: Generate embeddings with loop invariant
    embeddings = []
    for i, chunk_text in enumerate(chunks):
        # Invariant: all previous chunks have embeddings
        assert len(embeddings) == i, "Embeddings match processed chunks"
        
        embedding = await embedding_service.embed_query(chunk_text)
        assert len(embedding) > 0, "Embedding must not be empty"
        embeddings.append(embedding)
    
    assert len(embeddings) == len(chunks), "All chunks must have embeddings"
    
    # Step 5: Store in database
    document = await db.create_document(
        folder_id=folder_id,
        file_path=file_path,
        file_hash=file_hash,
        chunk_count=len(chunks)
    )
    
    await vector_store.add_chunks(
        document_id=document.id,
        chunks=chunks,
        embeddings=embeddings
    )
    
    assert document.chunk_count == len(chunks), "Document chunk count must match"
    return document
```


### RAG Query Processing Algorithm

```python
async def process_rag_query(
    conversation_id: str, 
    query: str, 
    top_k: int = 5
) -> AsyncGenerator[ChatResponse, None]:
    """
    Process RAG query with streaming response.
    
    Preconditions:
    - conversation_id exists in database
    - query is non-empty string
    - top_k is positive integer
    - Ollama service is available
    
    Postconditions:
    - User message stored in database
    - Assistant message stored with sources
    - Yields streaming tokens and final sources
    
    Loop Invariants:
    - All yielded tokens are non-empty strings
    - Sources are only yielded once at the end
    """
    assert len(query.strip()) > 0, "Query must not be empty"
    assert top_k > 0, "top_k must be positive"
    
    # Step 1: Store user message
    user_message = await db.create_message(
        conversation_id=conversation_id,
        role="user",
        content=query
    )
    
    # Step 2: Generate query embedding
    query_embedding = await embedding_service.embed_query(query)
    assert len(query_embedding) > 0, "Query embedding must not be empty"
    
    # Step 3: Retrieve relevant chunks
    search_results = await vector_store.search(
        query_embedding=query_embedding,
        top_k=top_k
    )
    assert len(search_results) <= top_k, "Results must not exceed top_k"
    
    # Step 4: Build context prompt
    context = build_context_from_chunks(search_results)
    prompt = build_rag_prompt(query, context)
    
    # Step 5: Stream LLM response with loop invariant
    response_tokens = []
    async for token in ollama_service.generate_stream(prompt):
        # Invariant: all previous tokens were non-empty
        assert len(token) > 0, "Token must not be empty"
        response_tokens.append(token)
        
        yield ChatResponse(type="token", content=token)
    
    # Step 6: Prepare sources
    full_response = "".join(response_tokens)
    sources = [
        Source(
            chunk_id=result.chunk_id,
            document_id=result.metadata["document_id"],
            file_name=result.metadata["file_name"],
            file_path=result.metadata["file_path"],
            content=result.content,
            metadata=result.metadata,
            relevance_score=1.0 - result.distance
        )
        for result in search_results
    ]
    
    # Step 7: Store assistant message
    await db.create_message(
        conversation_id=conversation_id,
        role="assistant",
        content=full_response,
        sources=sources
    )
    
    # Step 8: Yield sources and completion
    yield ChatResponse(type="sources", sources=sources)
    yield ChatResponse(type="done")
```


### Text Chunking Algorithm

```python
def chunk_text(
    text: str, 
    chunk_size: int, 
    overlap: int
) -> List[str]:
    """
    Split text into overlapping chunks using recursive character splitting.
    
    Preconditions:
    - text is non-empty string
    - chunk_size > overlap
    - overlap >= 0
    - chunk_size > 0
    
    Postconditions:
    - Returns list of non-empty chunks
    - Each chunk length <= chunk_size (except last chunk may be smaller)
    - Adjacent chunks overlap by approximately 'overlap' characters
    - All text content is preserved across chunks
    
    Loop Invariants:
    - All chunks in result list are non-empty
    - Current position never exceeds text length
    """
    assert len(text) > 0, "Text must not be empty"
    assert chunk_size > overlap, "Chunk size must exceed overlap"
    assert overlap >= 0, "Overlap must be non-negative"
    
    chunks = []
    position = 0
    text_length = len(text)
    
    while position < text_length:
        # Invariant: all chunks so far are non-empty
        assert all(len(c) > 0 for c in chunks), "All chunks must be non-empty"
        assert position >= 0, "Position must be non-negative"
        
        # Calculate chunk end position
        end_position = min(position + chunk_size, text_length)
        
        # Extract chunk
        chunk = text[position:end_position]
        
        # Try to break at sentence boundary if not at end
        if end_position < text_length:
            # Look for sentence endings in last 20% of chunk
            search_start = max(0, len(chunk) - chunk_size // 5)
            sentence_end = find_sentence_boundary(chunk[search_start:])
            
            if sentence_end != -1:
                chunk = chunk[:search_start + sentence_end + 1]
                end_position = position + len(chunk)
        
        assert len(chunk) > 0, "Chunk must not be empty"
        chunks.append(chunk.strip())
        
        # Move position forward by (chunk_size - overlap)
        position = end_position - overlap
        
        # Ensure we make progress
        if position <= end_position - chunk_size + overlap:
            position = end_position
    
    assert len(chunks) > 0, "Must produce at least one chunk"
    assert all(len(c) > 0 for c in chunks), "All chunks must be non-empty"
    
    return chunks
```


### Folder Scanning Algorithm

```python
async def scan_folder(folder_id: str, folder_path: str) -> List[str]:
    """
    Recursively scan folder for supported documents.
    
    Preconditions:
    - folder_path exists and is a directory
    - folder_id exists in database
    - User has read permissions on folder
    
    Postconditions:
    - Returns list of absolute file paths
    - All returned paths are supported file types
    - All returned paths are readable
    
    Loop Invariants:
    - All files in result list are supported types
    - All files in result list exist
    """
    assert os.path.isdir(folder_path), "Path must be directory"
    assert os.access(folder_path, os.R_OK), "Must have read permission"
    
    supported_extensions = {'.pdf', '.docx', '.txt', '.md'}
    discovered_files = []
    
    # Walk directory tree
    for root, dirs, files in os.walk(folder_path):
        # Invariant: all discovered files so far are supported types
        assert all(
            os.path.splitext(f)[1].lower() in supported_extensions 
            for f in discovered_files
        ), "All discovered files must be supported types"
        
        # Filter hidden directories
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        
        for filename in files:
            # Skip hidden files
            if filename.startswith('.'):
                continue
            
            file_path = os.path.join(root, filename)
            extension = os.path.splitext(filename)[1].lower()
            
            # Check if supported type
            if extension in supported_extensions:
                # Verify file is readable
                if os.access(file_path, os.R_OK):
                    discovered_files.append(file_path)
    
    assert all(os.path.exists(f) for f in discovered_files), "All files must exist"
    return discovered_files
```


## Key Functions with Formal Specifications

### Function 1: compute_sha256()

```python
def compute_sha256(file_path: str) -> str:
    """Compute SHA256 hash of file for change detection"""
    pass
```

**Preconditions:**
- `file_path` exists and is a regular file
- File is readable
- File size is reasonable (< 1GB for memory efficiency)

**Postconditions:**
- Returns 64-character hexadecimal string
- Same file content always produces same hash
- Different content produces different hash (with high probability)
- No side effects on file or filesystem

**Loop Invariants:** 
- For chunk-based reading: All processed chunks contribute to hash state

### Function 2: get_parser_for_file()

```python
def get_parser_for_file(file_path: str) -> Optional[DocumentParser]:
    """Select appropriate parser based on file extension"""
    pass
```

**Preconditions:**
- `file_path` is non-empty string
- File extension is extractable

**Postconditions:**
- Returns DocumentParser instance if file type supported
- Returns None if file type not supported
- Parser's supports() method returns True for the file
- No filesystem access or side effects

**Loop Invariants:** N/A (no loops)


### Function 3: build_rag_prompt()

```python
def build_rag_prompt(query: str, context: str) -> str:
    """Construct prompt for LLM with retrieved context"""
    pass
```

**Preconditions:**
- `query` is non-empty string
- `context` is string (may be empty if no results)

**Postconditions:**
- Returns formatted prompt string
- Prompt includes system instructions
- Prompt includes context section
- Prompt includes user query
- Prompt instructs model to cite sources
- Total prompt length is reasonable for model context window

**Loop Invariants:** N/A (no loops)

### Function 4: find_sentence_boundary()

```python
def find_sentence_boundary(text: str) -> int:
    """Find last sentence ending in text for clean chunk breaks"""
    pass
```

**Preconditions:**
- `text` is string (may be empty)

**Postconditions:**
- Returns index of sentence boundary character (., !, ?)
- Returns -1 if no sentence boundary found
- Returned index is within text bounds if found
- Prefers later boundaries over earlier ones

**Loop Invariants:**
- For search loop: Best boundary found so far is valid index or -1


### Function 5: validate_settings()

```python
def validate_settings(settings: Settings) -> List[str]:
    """Validate settings configuration and return error messages"""
    pass
```

**Preconditions:**
- `settings` is Settings object (may contain invalid values)

**Postconditions:**
- Returns empty list if all settings valid
- Returns list of error messages if validation fails
- Each error message describes specific validation failure
- No side effects on settings object
- Checks all validation rules from Settings model

**Loop Invariants:**
- For validation checks: All accumulated errors are valid error messages

### Function 6: encrypt_api_key()

```python
def encrypt_api_key(api_key: str) -> str:
    """Encrypt API key using OS keyring"""
    pass
```

**Preconditions:**
- `api_key` is non-empty string
- OS keyring is available

**Postconditions:**
- Returns encrypted string
- Encrypted value can be decrypted to original
- Same input produces different output (with IV/salt)
- Original key not recoverable without decryption

**Loop Invariants:** N/A (no loops)


## Example Usage

### Example 1: Adding and Indexing a Folder

```typescript
// Frontend: User adds folder
const folderService = new FolderService()

// Add folder with auto-watch enabled
const folder = await folderService.addFolder(
  '/Users/john/Documents/work',
  true  // autoWatch
)

console.log(`Added folder: ${folder.name}`)
console.log(`Status: ${folder.status}`)

// Listen for indexing progress
const ws = new WebSocket('ws://localhost:8000/ws/progress')
ws.onmessage = (event) => {
  const progress = JSON.parse(event.data)
  console.log(`Progress: ${progress.completed}/${progress.total}`)
}
```

```python
# Backend: Process folder indexing
async def index_folder(folder_id: str, folder_path: str):
    # Scan for files
    files = await scan_folder(folder_id, folder_path)
    
    # Queue indexing jobs
    for file_path in files:
        job = IndexingJob(
            job_type=JobType.INDEX_FILE,
            file_path=file_path,
            folder_id=folder_id
        )
        await indexing_queue.enqueue(job)
    
    # Update folder status
    await db.update_folder(folder_id, status='indexing')
```


### Example 2: Chat Query with Streaming

```typescript
// Frontend: Send chat message with streaming
const chatService = new ChatService()

async function sendMessage(conversationId: string, message: string) {
  let fullResponse = ''
  let sources: Source[] = []
  
  // Stream response
  for await (const chunk of chatService.sendMessage(conversationId, message)) {
    if (chunk.type === 'token') {
      fullResponse += chunk.content
      updateUI(fullResponse)  // Update UI incrementally
    } else if (chunk.type === 'sources') {
      sources = chunk.sources!
      displaySources(sources)
    } else if (chunk.type === 'done') {
      console.log('Response complete')
    }
  }
}
```

```python
# Backend: Handle chat request
@app.post("/api/chat")
async def chat(request: ChatRequest):
    async def generate():
        async for response in rag_service.process_query(
            conversation_id=request.conversation_id,
            query=request.message,
            top_k=request.top_k
        ):
            yield f"data: {response.json()}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")
```


### Example 3: Document Processing Pipeline

```python
# Complete document processing example
async def process_new_document(file_path: str, folder_id: str):
    # Step 1: Parse document
    parser = PDFParser()  # or DOCXParser, TextParser
    raw_text = parser.parse(file_path)
    
    # Step 2: Chunk text
    chunker = TextChunker()
    chunks = chunker.chunk(
        text=raw_text,
        chunk_size=1000,
        overlap=200
    )
    
    # Step 3: Generate embeddings
    embedding_service = OllamaEmbedding(
        base_url="http://localhost:11434",
        model="nomic-embed-text"
    )
    embeddings = await embedding_service.embed_texts(chunks)
    
    # Step 4: Store in vector database
    vector_store = VectorStore(persist_directory="./chroma_db")
    document = await db.create_document(
        folder_id=folder_id,
        file_path=file_path,
        file_hash=compute_sha256(file_path),
        chunk_count=len(chunks)
    )
    
    await vector_store.add_chunks(
        document_id=document.id,
        chunks=chunks,
        embeddings=embeddings
    )
    
    return document
```


### Example 4: File Watching and Auto-Reindex

```python
# Set up file watcher for folder
class DocumentEventHandler(FileSystemEventHandler):
    def __init__(self, folder_id: str, indexing_queue: IndexingQueue):
        self.folder_id = folder_id
        self.queue = indexing_queue
    
    def on_created(self, event):
        if not event.is_directory and self._is_supported(event.src_path):
            job = IndexingJob(
                job_type=JobType.INDEX_FILE,
                file_path=event.src_path,
                folder_id=self.folder_id,
                priority=1  # User-triggered changes get priority
            )
            asyncio.create_task(self.queue.enqueue(job))
    
    def on_modified(self, event):
        if not event.is_directory and self._is_supported(event.src_path):
            # Check if file hash changed
            new_hash = compute_sha256(event.src_path)
            doc = await db.get_document_by_path(event.src_path)
            
            if doc and doc.file_hash != new_hash:
                # File content changed, reindex
                await vector_store.delete_by_document(doc.id)
                job = IndexingJob(
                    job_type=JobType.INDEX_FILE,
                    file_path=event.src_path,
                    folder_id=self.folder_id
                )
                await self.queue.enqueue(job)
    
    def on_deleted(self, event):
        if not event.is_directory:
            doc = await db.get_document_by_path(event.src_path)
            if doc:
                await vector_store.delete_by_document(doc.id)
                await db.delete_document(doc.id)

# Start watching
observer = Observer()
handler = DocumentEventHandler(folder.id, indexing_queue)
observer.schedule(handler, folder.path, recursive=True)
observer.start()
```


## Correctness Properties

### Property 1: Document Integrity
**Universal Quantification**: ∀ document d ∈ Documents, if d is indexed, then all chunks of d exist in vector store AND chunk_count(d) = |chunks_in_vector_store(d.id)|

**Verification Strategy**: After indexing, query vector store for all chunks with document_id and verify count matches document.chunk_count

### Property 2: Embedding Consistency
**Universal Quantification**: ∀ chunk c ∈ Chunks, embedding(c.content) produces deterministic result for same embedding model

**Verification Strategy**: Generate embedding for same text twice and verify vectors are identical

### Property 3: Search Relevance
**Universal Quantification**: ∀ query q, ∀ results R = search(q, top_k), |R| ≤ top_k AND ∀ r1, r2 ∈ R where index(r1) < index(r2), similarity(q, r1) ≥ similarity(q, r2)

**Verification Strategy**: Verify search results are sorted by similarity score in descending order and count does not exceed top_k

### Property 4: Conversation Persistence
**Universal Quantification**: ∀ conversation c, ∀ message m ∈ c.messages, after application restart, m is retrievable with same content and metadata

**Verification Strategy**: Create conversation, add messages, restart application, verify all messages retrieved correctly


### Property 5: Chunk Overlap Correctness
**Universal Quantification**: ∀ adjacent chunks c1, c2 where c2.chunk_index = c1.chunk_index + 1, the last 'overlap' characters of c1 equal the first 'overlap' characters of c2 (approximately, accounting for sentence boundaries)

**Verification Strategy**: For chunked document, verify overlap region similarity between adjacent chunks

### Property 6: File Hash Uniqueness
**Universal Quantification**: ∀ documents d1, d2, if d1.file_path = d2.file_path AND d1.file_hash = d2.file_hash, then content(d1) = content(d2)

**Verification Strategy**: Hash same file multiple times, verify identical hashes; modify file, verify hash changes

### Property 7: Source Citation Completeness
**Universal Quantification**: ∀ assistant message m with sources S, ∀ source s ∈ S, s.chunk_id exists in vector store AND s.document_id exists in database

**Verification Strategy**: For each cited source, verify referenced chunk and document exist and are accessible

### Property 8: Settings Validation
**Universal Quantification**: ∀ settings s, if validate_settings(s) returns empty list, then s satisfies all validation rules

**Verification Strategy**: Test boundary conditions (chunk_size limits, top_k limits, URL formats) and verify validation catches invalid values


### Property 9: Indexing Queue Progress
**Universal Quantification**: ∀ time t during indexing, progress.completed + progress.remaining + progress.active = progress.total

**Verification Strategy**: Monitor queue progress updates and verify job count invariant holds throughout indexing

### Property 10: Privacy Guarantee
**Universal Quantification**: ∀ document d, if cloud_fallback.enabled = false, then no network request contains content from d

**Verification Strategy**: Monitor network traffic during local-only operation and verify no document content transmitted

## Error Handling

### Error Scenario 1: Ollama Service Unavailable

**Condition**: Backend cannot connect to Ollama at configured URL
**Response**: 
- Return HTTP 503 Service Unavailable
- Display user-friendly error message in UI
- Suggest checking Ollama installation and URL
- Log detailed error for debugging

**Recovery**: 
- Retry connection with exponential backoff
- Allow user to update Ollama URL in settings
- If cloud fallback enabled, switch to cloud provider


### Error Scenario 2: Document Parsing Failure

**Condition**: Parser cannot extract text from document (corrupted file, unsupported format variant)
**Response**:
- Log error with file path and exception details
- Mark document as failed in database
- Continue processing other documents
- Show error notification in UI with file name

**Recovery**:
- Allow user to manually retry failed documents
- Provide option to skip permanently
- Suggest alternative tools for corrupted files

### Error Scenario 3: Vector Store Full

**Condition**: ChromaDB storage exceeds disk space or configured limits
**Response**:
- Halt indexing operations
- Display storage warning in UI
- Show current storage usage and limits
- Prevent new folder additions

**Recovery**:
- Allow user to delete old folders/documents
- Provide storage cleanup utility
- Suggest increasing disk space
- Resume indexing after space freed

### Error Scenario 4: Embedding Generation Timeout

**Condition**: Ollama embedding request exceeds timeout (large batch, slow model)
**Response**:
- Cancel current request
- Retry with smaller batch size
- Log timeout event
- Update progress UI with retry status

**Recovery**:
- Reduce batch size dynamically
- Increase timeout in settings
- Split large documents into smaller jobs


### Error Scenario 5: File System Permission Denied

**Condition**: Application lacks read permission for folder or file
**Response**:
- Skip inaccessible files during scan
- Log permission errors
- Show warning in UI listing inaccessible paths
- Continue with accessible files

**Recovery**:
- Provide instructions for granting permissions
- Allow user to reindex after permissions fixed
- Suggest running with appropriate privileges

### Error Scenario 6: Database Corruption

**Condition**: SQLite database file corrupted or locked
**Response**:
- Attempt database recovery using SQLite tools
- If recovery fails, offer to reset database
- Warn user that conversation history may be lost
- Vector store remains intact (separate storage)

**Recovery**:
- Create new database from schema
- Rebuild document metadata from vector store
- Preserve folder configurations if possible
- Log corruption event for analysis

## Testing Strategy

### Unit Testing Approach

**Coverage Goals**: 80% code coverage minimum

**Key Test Areas**:
- Document parsers (PDF, DOCX, TXT, Markdown)
- Text chunking with various sizes and overlaps
- Embedding service mocking
- Vector store operations
- Settings validation
- File hash computation
- Prompt building

**Testing Tools**:
- Python: pytest, pytest-asyncio, pytest-cov
- TypeScript: Vitest, React Testing Library
- Mocking: unittest.mock, vitest mocks


**Example Unit Tests**:

```python
# Test text chunking
def test_chunk_text_basic():
    text = "A" * 1000 + "B" * 1000
    chunks = chunk_text(text, chunk_size=500, overlap=100)
    
    assert len(chunks) > 2
    assert all(len(c) <= 500 for c in chunks)
    # Verify overlap
    assert chunks[0][-100:] == chunks[1][:100]

# Test document parsing
def test_pdf_parser():
    parser = PDFParser()
    text = parser.parse("test_files/sample.pdf")
    
    assert len(text) > 0
    assert "expected content" in text

# Test settings validation
def test_settings_validation_chunk_size():
    settings = Settings(
        chunking=ChunkingSettings(chunk_size=50, overlap=100)
    )
    errors = validate_settings(settings)
    
    assert len(errors) > 0
    assert "overlap must be less than chunk_size" in errors[0]
```

### Property-Based Testing Approach

**Property Test Library**: Hypothesis (Python), fast-check (TypeScript)

**Properties to Test**:
1. Chunking preserves all text content
2. Chunk overlap is consistent
3. File hash is deterministic
4. Search results are properly sorted
5. Settings validation catches all invalid inputs


**Example Property Tests**:

```python
from hypothesis import given, strategies as st

@given(
    text=st.text(min_size=100, max_size=10000),
    chunk_size=st.integers(min_value=50, max_value=1000),
    overlap=st.integers(min_value=0, max_value=200)
)
def test_chunking_preserves_content(text, chunk_size, overlap):
    """Property: Chunking preserves all text content"""
    assume(chunk_size > overlap)
    
    chunks = chunk_text(text, chunk_size, overlap)
    reconstructed = "".join(chunks)
    
    # All original content should appear in chunks
    assert all(word in reconstructed for word in text.split())

@given(file_content=st.binary(min_size=1, max_size=1000000))
def test_hash_deterministic(file_content, tmp_path):
    """Property: Same file content produces same hash"""
    file_path = tmp_path / "test.txt"
    file_path.write_bytes(file_content)
    
    hash1 = compute_sha256(str(file_path))
    hash2 = compute_sha256(str(file_path))
    
    assert hash1 == hash2
    assert len(hash1) == 64  # SHA256 hex length

@given(
    query=st.text(min_size=1, max_size=500),
    top_k=st.integers(min_value=1, max_value=20)
)
def test_search_results_sorted(query, top_k):
    """Property: Search results are sorted by relevance"""
    results = vector_store.search(query, top_k)
    
    assert len(results) <= top_k
    
    # Verify descending order by similarity
    for i in range(len(results) - 1):
        assert results[i].relevance_score >= results[i + 1].relevance_score
```


### Integration Testing Approach

**Test Scenarios**:
1. End-to-end folder indexing workflow
2. Complete chat query with RAG pipeline
3. File watcher triggers reindexing
4. Settings persistence across restarts
5. Conversation history management
6. Tauri IPC communication
7. Backend startup and health checks

**Testing Environment**:
- Use test fixtures with sample documents
- Mock Ollama API for consistent responses
- Temporary ChromaDB instance
- Temporary SQLite database
- Isolated file system paths

**Example Integration Test**:

```python
@pytest.mark.asyncio
async def test_end_to_end_indexing(test_folder, test_db, test_vector_store):
    """Test complete folder indexing workflow"""
    # Setup
    folder = await db.create_folder(path=test_folder, auto_watch=False)
    
    # Add test documents
    create_test_pdf(test_folder / "doc1.pdf", "Test content 1")
    create_test_txt(test_folder / "doc2.txt", "Test content 2")
    
    # Index folder
    await index_folder(folder.id, str(test_folder))
    
    # Verify documents in database
    documents = await db.get_documents_by_folder(folder.id)
    assert len(documents) == 2
    
    # Verify chunks in vector store
    for doc in documents:
        chunks = await vector_store.get_chunks_by_document(doc.id)
        assert len(chunks) > 0
        assert doc.chunk_count == len(chunks)
    
    # Test search
    results = await vector_store.search("Test content", top_k=5)
    assert len(results) > 0
```


## Performance Considerations

### Indexing Performance

**Optimization Strategies**:
- Parallel document processing using worker pool (2-4 workers)
- Batch embedding generation (10-50 texts per batch)
- Incremental indexing (only process changed files)
- File hash caching to avoid reprocessing
- Async I/O for file operations

**Performance Targets**:
- Small documents (< 10 pages): < 5 seconds
- Medium documents (10-100 pages): < 30 seconds
- Large documents (> 100 pages): < 2 minutes
- Folder with 100 documents: < 10 minutes

### Query Performance

**Optimization Strategies**:
- Vector search with HNSW index (ChromaDB default)
- Query embedding caching for repeated queries
- Streaming response to reduce perceived latency
- Connection pooling for Ollama requests
- Metadata filtering to reduce search space

**Performance Targets**:
- Query embedding generation: < 500ms
- Vector search: < 200ms
- LLM first token: < 1 second
- Complete response (streaming): < 10 seconds


### Memory Management

**Strategies**:
- Stream large files instead of loading entirely
- Limit concurrent indexing jobs
- Clear embedding cache periodically
- Use ChromaDB's built-in memory management
- Monitor Python process memory usage

**Memory Targets**:
- Idle application: < 200MB
- Active indexing: < 1GB
- Active chat: < 500MB

### Storage Optimization

**Strategies**:
- Compress vector embeddings if supported
- Periodic database vacuuming (SQLite)
- Remove orphaned chunks
- Configurable retention policies

**Storage Estimates**:
- 1000 documents (~10MB text): ~500MB vector storage
- Conversation history: ~10MB per 1000 messages
- SQLite metadata: ~50MB per 10,000 documents

## Security Considerations

### Data Privacy

**Measures**:
- All documents processed locally by default
- No telemetry or analytics collection
- Cloud fallback requires explicit opt-in
- API keys encrypted using OS keyring (Windows Credential Manager, macOS Keychain, Linux Secret Service)
- No document content in logs


### Input Validation

**Measures**:
- Validate all file paths to prevent directory traversal
- Sanitize user inputs in chat queries
- Validate settings before applying
- Check file types before processing
- Limit file sizes to prevent DoS

### Network Security

**Measures**:
- HTTPS for cloud provider connections
- Validate SSL certificates
- Timeout all network requests
- No automatic updates without user consent
- Local backend only accessible from localhost

### Code Security

**Measures**:
- Dependency scanning for vulnerabilities
- Regular updates of dependencies
- Principle of least privilege for file access
- Sandboxed document parsing
- Safe deserialization of stored data

## Dependencies

### Frontend Dependencies

**Core**:
- React 18+
- TypeScript 5+
- Vite 5+
- TanStack Query (data fetching)
- Zustand (state management)

**UI Components**:
- Radix UI (accessible components)
- Tailwind CSS (styling)
- Lucide React (icons)


### Backend Dependencies

**Core**:
- Python 3.12+
- FastAPI 0.110+
- Pydantic 2.0+
- uvicorn (ASGI server)

**AI/ML**:
- chromadb 0.4+
- ollama-python (Ollama client)

**Document Processing**:
- pypdf 4.0+
- python-docx 1.1+
- watchdog 4.0+ (file watching)

**Database**:
- SQLAlchemy 2.0+
- aiosqlite (async SQLite)

**Security**:
- keyring (OS credential storage)
- cryptography (encryption)

### Desktop Dependencies

**Tauri**:
- Tauri 2.0+
- Rust 1.75+

**System Requirements**:
- Windows 10+, macOS 11+, or Linux (Ubuntu 20.04+)
- 4GB RAM minimum, 8GB recommended
- 2GB free disk space for application
- Additional space for document storage and vector database

### External Services

**Required**:
- Ollama (local installation required)
  - Minimum version: 0.1.0
  - Models: nomic-embed-text, llama3 (or user choice)

**Optional**:
- OpenAI API (cloud fallback)
- Anthropic API (cloud fallback)
- Google AI API (cloud fallback)
