# Document Processing Pipeline - PDF RAG Assistant

This document details the complete document processing workflow from PDF upload to searchable vector storage.

## 📄 Document Processing Pipeline Overview

```mermaid
graph TB
    subgraph "Input Stage"
        PDF_INPUT[📄 PDF File Upload<br/>Streamlit file_uploader]
        VALIDATION[✅ File Validation<br/>Type: .pdf, Size: <50MB]
        FILENAME_GEN[🏷️ Filename Generation<br/>timestamp_original.pdf]
    end
    
    subgraph "Storage Stage"
        TEMP_SAVE[💾 Save to data/uploads/<br/>Permanent file storage]
        FILE_CHECK[🔍 File Integrity Check<br/>PDF readable validation]
        METADATA_EXTRACT[📊 Extract File Metadata<br/>Size, creation date, pages]
    end
    
    subgraph "Text Extraction Stage"
        DOCLING_PROC[🔍 Doclings Processor<br/>Extract text content]
        CLEAN_TEXT[🧹 Text Cleaning<br/>Remove artifacts, normalize]
        STRUCTURE_DETECT[📋 Structure Detection<br/>Headers, paragraphs, tables]
    end
    
    subgraph "Chunking Stage"
        TEXT_SPLIT[✂️ Text Splitting<br/>RecursiveCharacterTextSplitter]
        CHUNK_CONFIG[⚙️ Chunk Configuration<br/>Size: 1000, Overlap: 200]
        CHUNK_META[📝 Chunk Metadata<br/>Document ID, chunk index]
    end
    
    subgraph "Embedding Stage"
        EMBED_PREP[🔤 Embedding Preparation<br/>Batch chunks for API]
        GEMINI_API[🌟 Gemini Embeddings API<br/>models/embedding-001]
        VECTOR_GEN[🔢 Vector Generation<br/>768-dimensional embeddings]
    end
    
    subgraph "Indexing Stage"
        TS_PREP[🔍 Typesense Preparation<br/>Format for indexing]
        TS_INDEX[📚 Typesense Indexing<br/>Store vectors + metadata]
        VERIFY_INDEX[✅ Index Verification<br/>Confirm successful storage]
    end
    
    %% Flow connections
    PDF_INPUT --> VALIDATION
    VALIDATION --> FILENAME_GEN
    FILENAME_GEN --> TEMP_SAVE
    
    TEMP_SAVE --> FILE_CHECK
    FILE_CHECK --> METADATA_EXTRACT
    METADATA_EXTRACT --> DOCLING_PROC
    
    DOCLING_PROC --> CLEAN_TEXT
    CLEAN_TEXT --> STRUCTURE_DETECT
    STRUCTURE_DETECT --> TEXT_SPLIT
    
    TEXT_SPLIT --> CHUNK_CONFIG
    CHUNK_CONFIG --> CHUNK_META
    CHUNK_META --> EMBED_PREP
    
    EMBED_PREP --> GEMINI_API
    GEMINI_API --> VECTOR_GEN
    VECTOR_GEN --> TS_PREP
    
    TS_PREP --> TS_INDEX
    TS_INDEX --> VERIFY_INDEX
    
    classDef inputStage fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef storageStage fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef extractStage fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef chunkStage fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef embedStage fill:#fce4ec,stroke:#e91e63,stroke-width:2px
    classDef indexStage fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class PDF_INPUT,VALIDATION,FILENAME_GEN inputStage
    class TEMP_SAVE,FILE_CHECK,METADATA_EXTRACT storageStage
    class DOCLING_PROC,CLEAN_TEXT,STRUCTURE_DETECT extractStage
    class TEXT_SPLIT,CHUNK_CONFIG,CHUNK_META chunkStage
    class EMBED_PREP,GEMINI_API,VECTOR_GEN embedStage
    class TS_PREP,TS_INDEX,VERIFY_INDEX indexStage
```

## 🔍 Detailed Text Extraction Process

```mermaid
flowchart TD
    PDF_START([📄 PDF File Ready]) --> DOCLING_INIT[🔧 Initialize Doclings<br/>PDF processor setup]
    
    DOCLING_INIT --> READ_PDF[📖 Read PDF Structure<br/>Pages, fonts, layout]
    READ_PDF --> EXTRACT_METHODS{🔀 Extraction Method}
    
    %% Different extraction paths
    EXTRACT_METHODS -->|📝 Text-based PDF| TEXT_EXTRACTION[📝 Direct Text Extraction<br/>Native text content]
    EXTRACT_METHODS -->|🖼️ Image-based PDF| OCR_EXTRACTION[👁️ OCR Processing<br/>Image to text conversion]
    EXTRACT_METHODS -->|📊 Mixed Content| HYBRID_EXTRACTION[🔀 Hybrid Extraction<br/>Text + OCR combination]
    
    TEXT_EXTRACTION --> TEXT_PROCESSING[🧹 Text Processing]
    OCR_EXTRACTION --> TEXT_PROCESSING
    HYBRID_EXTRACTION --> TEXT_PROCESSING
    
    TEXT_PROCESSING --> REMOVE_ARTIFACTS[🧹 Remove Artifacts<br/>Headers, footers, page numbers]
    REMOVE_ARTIFACTS --> NORMALIZE_WHITESPACE[📏 Normalize Whitespace<br/>Consistent spacing]
    NORMALIZE_WHITESPACE --> HANDLE_UNICODE[🔤 Handle Unicode<br/>Character normalization]
    
    HANDLE_UNICODE --> DETECT_LANGUAGE[🌍 Language Detection<br/>Optimize processing]
    DETECT_LANGUAGE --> STRUCTURE_ANALYSIS[📋 Structure Analysis<br/>Paragraphs, sections, lists]
    
    STRUCTURE_ANALYSIS --> PRESERVE_CONTEXT[🔗 Preserve Context<br/>Maintain document flow]
    PRESERVE_CONTEXT --> QUALITY_CHECK[✅ Quality Assessment<br/>Extraction completeness]
    
    QUALITY_CHECK --> EXTRACTION_COMPLETE[✅ Text Extraction Complete]
    
    classDef pdfNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef processNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef extractNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef cleanNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef completeNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class PDF_START,READ_PDF pdfNode
    class DOCLING_INIT,TEXT_PROCESSING,REMOVE_ARTIFACTS,NORMALIZE_WHITESPACE,HANDLE_UNICODE processNode
    class TEXT_EXTRACTION,OCR_EXTRACTION,HYBRID_EXTRACTION extractNode
    class DETECT_LANGUAGE,STRUCTURE_ANALYSIS,PRESERVE_CONTEXT,QUALITY_CHECK cleanNode
    class EXTRACTION_COMPLETE completeNode
```

## ✂️ Advanced Text Chunking Strategy

```mermaid
flowchart TD
    TEXT_INPUT([📝 Extracted Text]) --> ANALYZE_STRUCTURE[📋 Analyze Document Structure<br/>Headers, paragraphs, sections]
    
    ANALYZE_STRUCTURE --> CHUNKING_STRATEGY{🔀 Choose Chunking Strategy}
    
    %% Different chunking approaches
    CHUNKING_STRATEGY -->|📄 Simple Document| BASIC_CHUNKING[✂️ Basic Character Chunking<br/>Fixed size: 1000 chars]
    CHUNKING_STRATEGY -->|📚 Structured Document| SEMANTIC_CHUNKING[🧠 Semantic Chunking<br/>Respect paragraphs/sections]
    CHUNKING_STRATEGY -->|📊 Mixed Content| ADAPTIVE_CHUNKING[🔄 Adaptive Chunking<br/>Dynamic size adjustment]
    
    BASIC_CHUNKING --> CONFIGURE_SPLITTER[⚙️ Configure Text Splitter<br/>LangChain RecursiveCharacterTextSplitter]
    SEMANTIC_CHUNKING --> CONFIGURE_SPLITTER
    ADAPTIVE_CHUNKING --> CONFIGURE_SPLITTER
    
    CONFIGURE_SPLITTER --> SET_CHUNK_SIZE[📏 Set Chunk Size<br/>Default: 1000 characters]
    SET_CHUNK_SIZE --> SET_OVERLAP[🔗 Set Overlap<br/>Default: 200 characters]
    
    SET_OVERLAP --> SPLIT_SEPARATORS[📋 Define Separators<br/>["\\n\\n", "\\n", " ", ""]]
    SPLIT_SEPARATORS --> EXECUTE_SPLIT[✂️ Execute Text Splitting<br/>Create chunk boundaries]
    
    EXECUTE_SPLIT --> CHUNK_VALIDATION{✅ Validate Chunks}
    CHUNK_VALIDATION -->|❌ Too Small/Large| ADJUST_PARAMETERS[🔧 Adjust Parameters<br/>Resize or re-split]
    ADJUST_PARAMETERS --> EXECUTE_SPLIT
    
    CHUNK_VALIDATION -->|✅ Valid Size| GENERATE_METADATA[📊 Generate Chunk Metadata]
    
    GENERATE_METADATA --> ADD_DOCUMENT_ID[🆔 Add Document ID<br/>MD5 hash of filename]
    ADD_DOCUMENT_ID --> ADD_CHUNK_INDEX[📍 Add Chunk Index<br/>Sequential numbering]
    ADD_CHUNK_INDEX --> ADD_TOTAL_CHUNKS[📊 Add Total Chunks<br/>Chunk X of Y]
    ADD_TOTAL_CHUNKS --> ADD_TIMESTAMPS[⏰ Add Timestamps<br/>Processing time]
    
    ADD_TIMESTAMPS --> PRESERVE_CONTEXT[🔗 Preserve Context<br/>Maintain document flow]
    PRESERVE_CONTEXT --> CHUNK_QUALITY[✅ Quality Assessment<br/>Readability check]
    
    CHUNK_QUALITY --> CHUNKING_COMPLETE[✅ Chunking Complete<br/>Ready for embedding]
    
    classDef inputNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef strategyNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef configNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef processNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef metaNode fill:#fce4ec,stroke:#e91e63,stroke-width:2px
    classDef completeNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class TEXT_INPUT,ANALYZE_STRUCTURE inputNode
    class CHUNKING_STRATEGY,BASIC_CHUNKING,SEMANTIC_CHUNKING,ADAPTIVE_CHUNKING,CHUNK_VALIDATION strategyNode
    class CONFIGURE_SPLITTER,SET_CHUNK_SIZE,SET_OVERLAP,SPLIT_SEPARATORS,ADJUST_PARAMETERS configNode
    class EXECUTE_SPLIT,PRESERVE_CONTEXT,CHUNK_QUALITY processNode
    class GENERATE_METADATA,ADD_DOCUMENT_ID,ADD_CHUNK_INDEX,ADD_TOTAL_CHUNKS,ADD_TIMESTAMPS metaNode
    class CHUNKING_COMPLETE completeNode
```

## 🔤 Embedding Generation Process

```mermaid
flowchart TD
    CHUNKS_READY([📋 Text Chunks Ready]) --> BATCH_PREPARATION[📦 Batch Preparation<br/>Group chunks for API efficiency]
    
    BATCH_PREPARATION --> BATCH_SIZE_CONFIG[⚙️ Configure Batch Size<br/>Optimize for API limits]
    BATCH_SIZE_CONFIG --> EMBEDDING_LOOP{🔄 Process Each Batch}
    
    EMBEDDING_LOOP --> PREPARE_REQUEST[📨 Prepare API Request<br/>Format for Gemini API]
    PREPARE_REQUEST --> CALL_GEMINI_EMBED[🌟 Call Gemini Embeddings<br/>models/embedding-001]
    
    CALL_GEMINI_EMBED --> API_RESPONSE{📨 API Response}
    API_RESPONSE -->|❌ Error| ERROR_HANDLING[❌ Handle API Error<br/>Rate limits, timeouts]
    
    ERROR_HANDLING --> RETRY_STRATEGY{🔄 Retry Strategy}
    RETRY_STRATEGY -->|🔄 Retry| WAIT_BACKOFF[⏳ Exponential Backoff<br/>Wait before retry]
    RETRY_STRATEGY -->|❌ Fail| EMBEDDING_ERROR[❌ Embedding Failed<br/>Log error & skip batch]
    
    WAIT_BACKOFF --> CALL_GEMINI_EMBED
    
    API_RESPONSE -->|✅ Success| EXTRACT_EMBEDDINGS[🔢 Extract Embeddings<br/>Parse 768-dimensional vectors]
    EXTRACT_EMBEDDINGS --> VALIDATE_EMBEDDINGS[✅ Validate Embeddings<br/>Check dimensions & values]
    
    VALIDATE_EMBEDDINGS --> STORE_EMBEDDINGS[💾 Store Embeddings<br/>Associate with chunks]
    STORE_EMBEDDINGS --> UPDATE_PROGRESS[📊 Update Progress<br/>Batch completion status]
    
    UPDATE_PROGRESS --> MORE_BATCHES{📦 More Batches?}
    MORE_BATCHES -->|✅ Yes| EMBEDDING_LOOP
    MORE_BATCHES -->|❌ No| EMBEDDING_COMPLETE[✅ All Embeddings Generated]
    
    EMBEDDING_ERROR --> MORE_BATCHES
    
    classDef inputNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef configNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef processNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef apiNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef errorNode fill:#ffebee,stroke:#f44336,stroke-width:2px
    classDef completeNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class CHUNKS_READY,BATCH_PREPARATION inputNode
    class BATCH_SIZE_CONFIG,PREPARE_REQUEST configNode
    class EXTRACT_EMBEDDINGS,VALIDATE_EMBEDDINGS,STORE_EMBEDDINGS,UPDATE_PROGRESS processNode
    class CALL_GEMINI_EMBED,API_RESPONSE apiNode
    class ERROR_HANDLING,RETRY_STRATEGY,WAIT_BACKOFF,EMBEDDING_ERROR errorNode
    class EMBEDDING_COMPLETE completeNode
```

## 🔍 Typesense Indexing Process

```mermaid
flowchart TD
    EMBEDDINGS_READY([🔢 Embeddings Generated]) --> CHECK_COLLECTION[🔍 Check Collection Exists<br/>pdf-rag-documents]
    
    CHECK_COLLECTION --> COLLECTION_EXISTS{📚 Collection Status}
    COLLECTION_EXISTS -->|❌ Not Found| CREATE_COLLECTION[🏗️ Create Collection<br/>Define schema & settings]
    COLLECTION_EXISTS -->|✅ Exists| VALIDATE_SCHEMA[✅ Validate Schema<br/>Check compatibility]
    
    CREATE_COLLECTION --> DEFINE_SCHEMA[📋 Define Schema<br/>text, embedding, metadata fields]
    DEFINE_SCHEMA --> SET_EMBEDDING_CONFIG[🔤 Configure Embeddings<br/>768 dimensions, float type]
    SET_EMBEDDING_CONFIG --> SCHEMA_COMPLETE[✅ Schema Ready]
    
    VALIDATE_SCHEMA --> SCHEMA_COMPATIBLE{✅ Schema Compatible?}
    SCHEMA_COMPATIBLE -->|❌ Incompatible| UPDATE_SCHEMA[🔄 Update Schema<br/>Modify field definitions]
    SCHEMA_COMPATIBLE -->|✅ Compatible| SCHEMA_COMPLETE
    UPDATE_SCHEMA --> SCHEMA_COMPLETE
    
    SCHEMA_COMPLETE --> PREPARE_DOCUMENTS[📄 Prepare Documents<br/>Format for Typesense]
    PREPARE_DOCUMENTS --> BATCH_INDEXING[📦 Batch Indexing<br/>Process in chunks of 10]
    
    BATCH_INDEXING --> INDEX_BATCH{🔄 Index Each Batch}
    INDEX_BATCH --> FORMAT_BATCH[📋 Format Batch<br/>JSON structure for API]
    FORMAT_BATCH --> SEND_TO_TYPESENSE[📨 Send to Typesense<br/>Index documents API]
    
    SEND_TO_TYPESENSE --> INDEX_RESPONSE{📨 Index Response}
    INDEX_RESPONSE -->|❌ Error| INDEX_ERROR_HANDLING[❌ Handle Index Error<br/>Connection/format issues]
    
    INDEX_ERROR_HANDLING --> INDEX_RETRY{🔄 Retry Index?}
    INDEX_RETRY -->|🔄 Retry| WAIT_INDEX_RETRY[⏳ Wait Before Retry<br/>Avoid overwhelming server]
    INDEX_RETRY -->|❌ Skip| LOG_INDEX_ERROR[📝 Log Index Failure<br/>Continue with next batch]
    
    WAIT_INDEX_RETRY --> SEND_TO_TYPESENSE
    
    INDEX_RESPONSE -->|✅ Success| VERIFY_INDEXED[✅ Verify Indexed<br/>Confirm documents stored]
    VERIFY_INDEXED --> UPDATE_INDEX_PROGRESS[📊 Update Progress<br/>Track completion]
    
    UPDATE_INDEX_PROGRESS --> MORE_INDEX_BATCHES{📦 More Batches?}
    MORE_INDEX_BATCHES -->|✅ Yes| INDEX_BATCH
    MORE_INDEX_BATCHES -->|❌ No| INDEXING_COMPLETE[✅ Indexing Complete]
    
    LOG_INDEX_ERROR --> MORE_INDEX_BATCHES
    
    INDEXING_COMPLETE --> COLLECTION_STATS[📊 Get Collection Stats<br/>Document count, status]
    COLLECTION_STATS --> UPDATE_UI_STATE[🖥️ Update UI State<br/>Show indexed documents]
    UPDATE_UI_STATE --> PROCESSING_FINISHED[🎉 Processing Finished<br/>Ready for queries]
    
    classDef inputNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef collectionNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef schemaNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef indexNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef errorNode fill:#ffebee,stroke:#f44336,stroke-width:2px
    classDef completeNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class EMBEDDINGS_READY,CHECK_COLLECTION inputNode
    class COLLECTION_EXISTS,CREATE_COLLECTION,VALIDATE_SCHEMA collectionNode
    class DEFINE_SCHEMA,SET_EMBEDDING_CONFIG,UPDATE_SCHEMA schemaNode
    class PREPARE_DOCUMENTS,BATCH_INDEXING,FORMAT_BATCH,SEND_TO_TYPESENSE,VERIFY_INDEXED,UPDATE_INDEX_PROGRESS indexNode
    class INDEX_ERROR_HANDLING,INDEX_RETRY,WAIT_INDEX_RETRY,LOG_INDEX_ERROR errorNode
    class SCHEMA_COMPLETE,INDEXING_COMPLETE,COLLECTION_STATS,UPDATE_UI_STATE,PROCESSING_FINISHED completeNode
```

## 📊 Processing Metrics & Monitoring

```mermaid
graph LR
    subgraph "File Processing Metrics"
        FILE_SIZE[📏 File Size<br/>MB processed]
        PAGE_COUNT[📄 Page Count<br/>Total pages]
        PROC_TIME[⏱️ Processing Time<br/>Seconds elapsed]
    end
    
    subgraph "Text Extraction Metrics"
        TEXT_LENGTH[📝 Text Length<br/>Characters extracted]
        EXTRACTION_QUALITY[✅ Extraction Quality<br/>Success rate]
        STRUCTURE_DETECTED[📋 Structure Elements<br/>Headers, paragraphs]
    end
    
    subgraph "Chunking Metrics"
        CHUNK_COUNT[📊 Chunk Count<br/>Total chunks created]
        AVG_CHUNK_SIZE[📏 Average Chunk Size<br/>Characters per chunk]
        OVERLAP_EFFICIENCY[🔗 Overlap Efficiency<br/>Context preservation]
    end
    
    subgraph "Embedding Metrics"
        EMBED_COUNT[🔢 Embeddings Generated<br/>Vector count]
        API_CALLS[📞 API Calls<br/>Gemini requests]
        EMBED_TIME[⏱️ Embedding Time<br/>Generation duration]
    end
    
    subgraph "Indexing Metrics"
        INDEX_SUCCESS[✅ Index Success Rate<br/>% successfully indexed]
        SEARCH_READY[🔍 Search Ready<br/>Searchable documents]
        STORAGE_SIZE[💾 Storage Size<br/>Index size in MB]
    end
    
    %% Metric relationships
    FILE_SIZE --> TEXT_LENGTH
    PAGE_COUNT --> CHUNK_COUNT
    PROC_TIME --> EMBED_TIME
    
    TEXT_LENGTH --> CHUNK_COUNT
    EXTRACTION_QUALITY --> CHUNK_COUNT
    STRUCTURE_DETECTED --> AVG_CHUNK_SIZE
    
    CHUNK_COUNT --> EMBED_COUNT
    AVG_CHUNK_SIZE --> API_CALLS
    OVERLAP_EFFICIENCY --> EMBED_TIME
    
    EMBED_COUNT --> INDEX_SUCCESS
    API_CALLS --> SEARCH_READY
    EMBED_TIME --> STORAGE_SIZE
    
    classDef fileMetrics fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef textMetrics fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef chunkMetrics fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef embedMetrics fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef indexMetrics fill:#fce4ec,stroke:#e91e63,stroke-width:2px
    
    class FILE_SIZE,PAGE_COUNT,PROC_TIME fileMetrics
    class TEXT_LENGTH,EXTRACTION_QUALITY,STRUCTURE_DETECTED textMetrics
    class CHUNK_COUNT,AVG_CHUNK_SIZE,OVERLAP_EFFICIENCY chunkMetrics
    class EMBED_COUNT,API_CALLS,EMBED_TIME embedMetrics
    class INDEX_SUCCESS,SEARCH_READY,STORAGE_SIZE indexMetrics
```

---

**Created by:** Krish Naik  
**Technology:** Typesense PDF RAG Assistant  
**Purpose:** Educational demonstration for YouTube  
**Last Updated:** Current Session