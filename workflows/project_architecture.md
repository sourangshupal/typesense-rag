# Project Architecture - Typesense PDF RAG Assistant

This document contains the complete architectural overview of the PDF RAG Assistant built with Typesense.

## 🏗️ High-Level System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI[🖥️ Streamlit Web App]
        UPLOAD[📤 File Upload Interface]
        CHAT[💬 Chat Interface]
        CONFIG[⚙️ Configuration Panel]
    end
    
    subgraph "Application Layer"
        APP[📱 Main App Controller]
        PROC[📄 PDF Processor]
        RAG[🔍 RAG System]
        UTILS[🛠️ Utilities]
    end
    
    subgraph "Storage Layer"
        UPLOADS[📁 PDF Storage<br/>data/uploads/]
        TSDATA[🗃️ Typesense Data<br/>data/typesense-data/]
    end
    
    subgraph "External Services"
        GEMINI[🌟 Google Gemini API<br/>Embeddings + LLM]
        TS[🔍 Typesense Server<br/>Docker Container]
    end
    
    subgraph "Infrastructure"
        DOCKER[🐳 Docker Compose]
        SCRIPTS[📜 Setup Scripts]
    end
    
    %% User Interface Connections
    UI --> UPLOAD
    UI --> CHAT
    UI --> CONFIG
    
    %% Application Layer Connections
    UPLOAD --> APP
    CHAT --> APP
    CONFIG --> APP
    APP --> PROC
    APP --> RAG
    APP --> UTILS
    
    %% Storage Connections
    PROC --> UPLOADS
    RAG --> TSDATA
    
    %% External Service Connections
    RAG --> GEMINI
    RAG --> TS
    DOCKER --> TS
    
    %% Infrastructure Connections
    SCRIPTS --> DOCKER
    
    %% Styling
    classDef uiLayer fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    classDef appLayer fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef storageLayer fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef externalLayer fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef infraLayer fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    
    class UI,UPLOAD,CHAT,CONFIG uiLayer
    class APP,PROC,RAG,UTILS appLayer
    class UPLOADS,TSDATA storageLayer
    class GEMINI,TS externalLayer
    class DOCKER,SCRIPTS infraLayer
```

## 🧩 Component Architecture

```mermaid
graph LR
    subgraph "src/ - Core Components"
        subgraph "app.py - Main Application"
            MAIN[🚀 Main App Entry]
            SESSION[💾 Session Management]
            UIRENDER[🖥️ UI Rendering]
        end
        
        subgraph "typesense_rag.py - RAG Engine"
            CLIENT[🔌 Typesense Client]
            EMBED[🔤 Embedding Generator]
            SEARCH[🔍 Search Engine]
            CONTEXT[📝 Context Builder]
        end
        
        subgraph "pdf_processor.py - Document Handler"
            EXTRACT[📄 Text Extraction]
            CHUNK[✂️ Text Chunking]
            META[📊 Metadata Generation]
        end
        
        subgraph "config.py - Configuration"
            ENV[🔧 Environment Variables]
            VALIDATION[✅ Config Validation]
        end
        
        subgraph "utils.py - Utilities"
            DISPLAY[🎨 Display Functions]
            LOGGING[📝 Logging Setup]
            HELPERS[🛠️ Helper Functions]
        end
    end
    
    %% Internal Dependencies
    MAIN --> SESSION
    MAIN --> UIRENDER
    UIRENDER --> DISPLAY
    MAIN --> CLIENT
    CLIENT --> EMBED
    CLIENT --> SEARCH
    SEARCH --> CONTEXT
    MAIN --> EXTRACT
    EXTRACT --> CHUNK
    CHUNK --> META
    MAIN --> ENV
    ENV --> VALIDATION
    MAIN --> LOGGING
    LOGGING --> HELPERS
    
    %% Styling
    classDef mainComp fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    classDef ragComp fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef pdfComp fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef configComp fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef utilComp fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    
    class MAIN,SESSION,UIRENDER mainComp
    class CLIENT,EMBED,SEARCH,CONTEXT ragComp
    class EXTRACT,CHUNK,META pdfComp
    class ENV,VALIDATION configComp
    class DISPLAY,LOGGING,HELPERS utilComp
```

## 🗂️ Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Data Input Layer"
        PDF[📄 PDF Files]
        QUERY[💭 User Query]
        CONFIG_DATA[⚙️ Configuration]
    end
    
    subgraph "Processing Layer"
        VALIDATE[✅ File Validation]
        EXTRACT_TEXT[🔍 Text Extraction<br/>Doclings]
        CHUNKING[✂️ Text Chunking<br/>LangChain]
        EMBEDDING[🔤 Generate Embeddings<br/>Gemini API]
    end
    
    subgraph "Storage Layer"
        FILE_STORAGE[📁 File Storage<br/>data/uploads/]
        VECTOR_DB[🗃️ Vector Database<br/>Typesense]
        METADATA[📊 Document Metadata]
    end
    
    subgraph "Retrieval Layer"
        Q_EMBED[🔤 Query Embedding]
        VECTOR_SEARCH[🔍 Vector Search]
        HYBRID_SEARCH[⚡ Hybrid Search]
        RANKING[📈 Result Ranking]
    end
    
    subgraph "Generation Layer"
        CONTEXT_BUILD[📝 Context Building]
        PROMPT_BUILD[🔨 Prompt Construction]
        LLM_CALL[🤖 LLM Generation<br/>Gemini API]
        RESPONSE[💬 Final Response]
    end
    
    %% Data Flow Connections
    PDF --> VALIDATE
    VALIDATE --> EXTRACT_TEXT
    EXTRACT_TEXT --> CHUNKING
    CHUNKING --> EMBEDDING
    EMBEDDING --> VECTOR_DB
    VALIDATE --> FILE_STORAGE
    CHUNKING --> METADATA
    METADATA --> VECTOR_DB
    
    QUERY --> Q_EMBED
    Q_EMBED --> VECTOR_SEARCH
    VECTOR_SEARCH --> HYBRID_SEARCH
    HYBRID_SEARCH --> RANKING
    
    RANKING --> CONTEXT_BUILD
    CONTEXT_BUILD --> PROMPT_BUILD
    PROMPT_BUILD --> LLM_CALL
    LLM_CALL --> RESPONSE
    
    CONFIG_DATA --> VALIDATE
    CONFIG_DATA --> EMBEDDING
    CONFIG_DATA --> LLM_CALL
    
    %% Styling
    classDef inputLayer fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    classDef processLayer fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef storageLayer fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef retrievalLayer fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef generationLayer fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    
    class PDF,QUERY,CONFIG_DATA inputLayer
    class VALIDATE,EXTRACT_TEXT,CHUNKING,EMBEDDING processLayer
    class FILE_STORAGE,VECTOR_DB,METADATA storageLayer
    class Q_EMBED,VECTOR_SEARCH,HYBRID_SEARCH,RANKING retrievalLayer
    class CONTEXT_BUILD,PROMPT_BUILD,LLM_CALL,RESPONSE generationLayer
```

## 🔧 Technology Stack Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        ST[🖥️ Streamlit<br/>v1.47.0]
        CSS[🎨 Custom CSS<br/>Minimal Styling]
        JS[⚡ JavaScript<br/>Built-in Streamlit]
    end
    
    subgraph "Backend Layer"
        PYTHON[🐍 Python 3.12+]
        LC[🔗 LangChain 0.3.24]
        LCG[🌟 langchain-google-genai]
        DOC[📄 Doclings 2.16.0]
    end
    
    subgraph "Database Layer"
        TS_CLIENT[🔌 Typesense Client<br/>v0.21.0]
        TS_SERVER[🗃️ Typesense Server<br/>v27.1]
        EMBEDDINGS[🔢 768-dim Vectors]
    end
    
    subgraph "AI Services"
        GEMINI_EMB[🔤 Gemini Embeddings<br/>embedding-001]
        GEMINI_LLM[🤖 Gemini LLM<br/>gemini-2.5-pro]
    end
    
    subgraph "Infrastructure"
        DOCKER[🐳 Docker<br/>Containerization]
        UV[📦 UV Package Manager<br/>10-100x faster]
        ENV[🔧 Environment Config<br/>python-dotenv]
    end
    
    subgraph "File System"
        UPLOADS[📁 data/uploads/<br/>PDF Storage]
        TSDATA[🗃️ data/typesense-data/<br/>Vector Data]
        LOGS[📝 Logs<br/>Application Logs]
    end
    
    %% Layer Connections
    ST --> PYTHON
    CSS --> ST
    JS --> ST
    
    PYTHON --> LC
    PYTHON --> LCG
    PYTHON --> DOC
    LC --> TS_CLIENT
    
    TS_CLIENT --> TS_SERVER
    TS_SERVER --> EMBEDDINGS
    
    LCG --> GEMINI_EMB
    LCG --> GEMINI_LLM
    
    DOCKER --> TS_SERVER
    UV --> PYTHON
    ENV --> PYTHON
    
    PYTHON --> UPLOADS
    TS_SERVER --> TSDATA
    PYTHON --> LOGS
    
    %% Styling
    classDef frontendLayer fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    classDef backendLayer fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef databaseLayer fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef aiLayer fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef infraLayer fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    classDef fileLayer fill:#f3e5f5,stroke:#424242,stroke-width:2px
    
    class ST,CSS,JS frontendLayer
    class PYTHON,LC,LCG,DOC backendLayer
    class TS_CLIENT,TS_SERVER,EMBEDDINGS databaseLayer
    class GEMINI_EMB,GEMINI_LLM aiLayer
    class DOCKER,UV,ENV infraLayer
    class UPLOADS,TSDATA,LOGS fileLayer
```

## 🔄 Search Types Architecture

```mermaid
graph TD
    subgraph "Query Input"
        USER_Q[💭 User Question]
    end
    
    subgraph "Search Mode Selection"
        MODE_SELECT{🔍 Search Mode}
        TEXT_MODE[📝 Text Search]
        VECTOR_MODE[🔢 Vector Search]
        HYBRID_MODE[⚡ Hybrid Search]
    end
    
    subgraph "Text Search Path"
        KEYWORD[🔤 Keyword Extraction]
        BM25[📊 BM25 Algorithm]
        TEXT_RESULTS[📋 Text Results]
    end
    
    subgraph "Vector Search Path"
        Q_EMBEDDING[🔤 Query Embedding<br/>Gemini API]
        COSINE[📐 Cosine Similarity]
        VECTOR_RESULTS[📋 Vector Results]
    end
    
    subgraph "Hybrid Search Path"
        PARALLEL[🔀 Parallel Search]
        ALPHA_WEIGHT[⚖️ Alpha Weighting<br/>α = 0.7]
        SCORE_COMBINE[🔗 Score Combination]
        HYBRID_RESULTS[📋 Hybrid Results]
    end
    
    subgraph "Result Processing"
        RANKING[📈 Result Ranking]
        FILTERING[🔍 Result Filtering]
        TOP_K[🔝 Top-K Selection]
        FINAL_RESULTS[✅ Final Results]
    end
    
    %% Flow Connections
    USER_Q --> MODE_SELECT
    
    MODE_SELECT --> TEXT_MODE
    MODE_SELECT --> VECTOR_MODE
    MODE_SELECT --> HYBRID_MODE
    
    TEXT_MODE --> KEYWORD
    KEYWORD --> BM25
    BM25 --> TEXT_RESULTS
    
    VECTOR_MODE --> Q_EMBEDDING
    Q_EMBEDDING --> COSINE
    COSINE --> VECTOR_RESULTS
    
    HYBRID_MODE --> PARALLEL
    PARALLEL --> Q_EMBEDDING
    PARALLEL --> KEYWORD
    Q_EMBEDDING --> ALPHA_WEIGHT
    BM25 --> ALPHA_WEIGHT
    ALPHA_WEIGHT --> SCORE_COMBINE
    SCORE_COMBINE --> HYBRID_RESULTS
    
    TEXT_RESULTS --> RANKING
    VECTOR_RESULTS --> RANKING
    HYBRID_RESULTS --> RANKING
    
    RANKING --> FILTERING
    FILTERING --> TOP_K
    TOP_K --> FINAL_RESULTS
    
    %% Styling
    classDef queryLayer fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    classDef modeLayer fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef textLayer fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef vectorLayer fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    classDef hybridLayer fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    classDef resultLayer fill:#e0f2f1,stroke:#00695c,stroke-width:2px
    
    class USER_Q queryLayer
    class MODE_SELECT,TEXT_MODE,VECTOR_MODE,HYBRID_MODE modeLayer
    class KEYWORD,BM25,TEXT_RESULTS textLayer
    class Q_EMBEDDING,COSINE,VECTOR_RESULTS vectorLayer
    class PARALLEL,ALPHA_WEIGHT,SCORE_COMBINE,HYBRID_RESULTS hybridLayer
    class RANKING,FILTERING,TOP_K,FINAL_RESULTS resultLayer
```

---

**Created by:** Krish Naik  
**Technology:** Typesense PDF RAG Assistant  
**Purpose:** Educational demonstration for YouTube  
**Last Updated:** Current Session