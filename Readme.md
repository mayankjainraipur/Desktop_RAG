# LocalRAG Desktop

## Overview

LocalRAG Desktop is a privacy-first desktop application that allows users to chat with their local documents using Retrieval-Augmented Generation (RAG).

The application runs entirely on the user's machine by default using Ollama for embeddings and LLM inference.

No documents leave the user's computer unless the user explicitly enables a cloud fallback provider.

The application should feel like a polished desktop software product rather than a web demo.

---

# Core Goals

1. Fully local-first
2. Simple installation
3. Point to folders containing documents
4. Automatically index documents
5. Chat with documents
6. Show citations
7. Support multiple local models through Ollama
8. Optional cloud fallback providers
9. Cross-platform
10. Production-quality UI

---

# Technology Stack

## Desktop

* Tauri v2
* React
* TypeScript
* Vite

## Backend

* Python 3.12+
* FastAPI

## Vector Database

* ChromaDB

## Local AI

* Ollama

## Document Processing

* pypdf
* python-docx
* watchdog

---

# Supported File Types

Initial MVP:

* PDF
* DOCX
* TXT
* Markdown

Future:

* XLSX
* PPTX
* HTML
* Email files

---

# Application Structure

frontend/
backend/
src-tauri/

---

# Main Features

## Folder Management

User can:

* Add folders
* Remove folders
* Reindex folders
* Enable auto-watch

Application recursively scans all files.

Folder configuration is persisted.

---

## Settings

Settings page contains:

### Ollama

* URL
* Embedding model
* Chat model

Example:

URL:
http://localhost:11434

Embedding:
nomic-embed-text

Chat:
llama3

### Cloud Fallback

Providers:

* OpenAI
* Anthropic
* Google

Settings:

* Provider
* API key
* Model

Fallback can be disabled.

Default is disabled.

---

## Knowledge Base

Application maintains a local vector database.

Each chunk stores:

* content
* source file
* chunk id
* created date
* modified date
* folder id

---

## Document Parsing

Parser pipeline:

1. Detect file type
2. Extract text
3. Clean text
4. Chunk text
5. Generate embeddings
6. Store in vector database

---

## Chunking

Use recursive chunking.

Defaults:

Chunk Size:
1000 characters

Chunk Overlap:
200 characters

Configurable in settings.

---

## Embeddings

Default:

nomic-embed-text

Use Ollama embeddings API.

Embedding generation must be abstracted behind an interface.

Future providers can be added.

---

## Retrieval

Implement:

### Vector Search

Top K:
5

### Future

Hybrid search:

* BM25
* Vector search

Architecture must support future hybrid retrieval.

---

## Chat

Chat screen contains:

### Left Sidebar

* Conversations
* Knowledge Bases
* Settings

### Main Area

* Messages
* Sources
* Input box

### Right Sidebar

Retrieved context viewer

Optional toggle.

---

## Chat Flow

1. User asks question
2. Generate query embedding
3. Retrieve chunks
4. Build context
5. Generate answer
6. Return answer
7. Show citations

---

## Citations

Every answer must include source references.

Example:

Answer:
Employees receive 20 days annual leave.

Sources:

* EmployeeHandbook.pdf page 12
* HRPolicy.docx section 3

User can click source.

Source viewer opens.

---

## Source Viewer

Displays:

* file path
* file metadata
* chunk text

Future:

Open PDF directly at page.

---

## Conversation History

Persist conversations locally.

Each conversation contains:

* title
* messages
* timestamps

Stored locally.

---

## Folder Watching

Use watchdog.

Monitor:

* create
* modify
* delete

Automatically update embeddings.

No full reindex unless required.

---

## Indexing Queue

Use background worker.

Large folders should not freeze UI.

Queue system required.

Display:

* files processed
* files remaining
* estimated progress

---

## Backend API

### Health

GET /api/health

### Settings

GET /api/settings

POST /api/settings

### Folders

GET /api/folders

POST /api/folders

DELETE /api/folders/{id}

POST /api/folders/{id}/reindex

### Chat

POST /api/chat

### Conversations

GET /api/conversations

POST /api/conversations

GET /api/conversations/{id}

DELETE /api/conversations/{id}

### Sources

GET /api/source/{id}

---

## Database

SQLite

Tables:

settings
folders
conversations
messages
documents

Chroma stores embeddings.

SQLite stores metadata.

---

## Security

Never upload documents automatically.

Cloud fallback must require explicit opt-in.

API keys encrypted locally.

---

## Logging

Structured logging.

Log levels:

* INFO
* WARNING
* ERROR

Logs stored locally.

---

## Packaging

Build installers for:

* Windows
* Linux
* macOS

Single-click installation.

---

## UI Design

Design goals:

* Modern
* Clean
* Fast
* Dark mode
* Light mode

Inspiration:

* VS Code
* Obsidian
* ChatGPT Desktop

---

## MVP Acceptance Criteria

A user can:

1. Install application
2. Configure Ollama
3. Add a folder
4. Index documents
5. Ask questions
6. Receive answers
7. See citations
8. Restart application
9. Keep all data and settings

No cloud services required.

Application must function completely offline using Ollama.
