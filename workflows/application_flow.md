# Application Flow - PDF RAG Assistant

This document shows the complete user journey and system interactions in the PDF RAG Assistant.

## 🚀 Application Startup Flow

```mermaid
flowchart TD
    START([🚀 Application Start]) --> CHECK_ENV{🔍 Check Environment}
    
    CHECK_ENV -->|❌ Missing Config| ERROR_CONFIG[❌ Configuration Error<br/>Missing API Keys]
    CHECK_ENV -->|✅ Config OK| INIT_LOGGING[📝 Initialize Logging System]
    
    INIT_LOGGING --> LOAD_CSS[🎨 Load Custom CSS<br/>static/styles.css]
    LOAD_CSS --> INIT_SESSION[💾 Initialize Session State<br/>messages, rag_system, etc.]
    
    INIT_SESSION --> CHECK_API{🔑 API Key Present?}
    CHECK_API -->|❌ No Key| PROMPT_API[⚠️ Show API Key Input<br/>Sidebar Configuration]
    CHECK_API -->|✅ Has Key| INIT_COMPONENTS[🔧 Initialize Components]
    
    PROMPT_API --> WAIT_API[⏳ Wait for User Input]
    WAIT_API --> VALIDATE_KEY{✅ Valid Key?}
    VALIDATE_KEY -->|❌ Invalid| SHOW_ERROR[❌ Invalid API Key Error]
    VALIDATE_KEY -->|✅ Valid| INIT_COMPONENTS
    SHOW_ERROR --> WAIT_API
    
    INIT_COMPONENTS --> INIT_TS[🔍 Initialize Typesense Client<br/>Connection & Health Check]
    INIT_TS --> INIT_EMB[🔤 Initialize Embeddings<br/>Google Gemini API]
    INIT_EMB --> INIT_LLM[🤖 Initialize LLM<br/>Gemini 2.5 Pro]
    INIT_LLM --> INIT_PROC[📄 Initialize PDF Processor<br/>Doclings Setup]
    
    INIT_PROC --> LOAD_EXISTING[📚 Load Existing Documents<br/>From Typesense]
    LOAD_EXISTING --> SETUP_COMPLETE[✅ System Ready]
    SETUP_COMPLETE --> RENDER_UI[🖥️ Render Main UI<br/>Streamlit Interface]
    
    ERROR_CONFIG --> EXIT[🛑 Exit Application]
    
    classDef startNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef processNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef decisionNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef errorNode fill:#ffebee,stroke:#f44336,stroke-width:2px
    classDef successNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px

    class START,RENDER_UI startNode
    class INIT_LOGGING,LOAD_CSS,INIT_SESSION,INIT_COMPONENTS,INIT_TS,INIT_EMB,INIT_LLM,INIT_PROC,LOAD_EXISTING processNode
    class CHECK_ENV,CHECK_API,VALIDATE_KEY decisionNode
    class ERROR_CONFIG,EXIT,SHOW_ERROR errorNode
    class SETUP_COMPLETE successNode
```

## 📄 Complete Document Upload & Processing Flow

```mermaid
flowchart TD
    UPLOAD_START([📤 User Uploads Files]) --> VALIDATE_FILES{✅ Validate Files<br/>PDF format, size limits}
    
    VALIDATE_FILES -->|❌ Invalid| SHOW_VALIDATION_ERROR[❌ Show Validation Error<br/>File type/size requirements]
    VALIDATE_FILES -->|✅ Valid| CREATE_UPLOADS_DIR[📁 Ensure uploads/ Directory<br/>data/uploads/]
    
    CREATE_UPLOADS_DIR --> PROCESS_LOOP{📄 Process Each File}
    
    PROCESS_LOOP --> GENERATE_FILENAME[🏷️ Generate Safe Filename<br/>timestamp_originalname.pdf]
    GENERATE_FILENAME --> SAVE_TO_UPLOADS[💾 Save to data/uploads/<br/>Permanent storage]
    
    SAVE_TO_UPLOADS --> VALIDATE_PDF{✅ Validate PDF File<br/>Readable & not corrupted}
    VALIDATE_PDF -->|❌ Invalid| DELETE_INVALID[🗑️ Delete Invalid File]
    VALIDATE_PDF -->|✅ Valid| EXTRACT_TEXT[🔍 Extract Text<br/>Doclings processor]
    
    DELETE_INVALID --> SHOW_FILE_ERROR[❌ Show File Error]
    EXTRACT_TEXT --> GENERATE_META[📊 Generate Metadata<br/>filename, size, dates]
    
    GENERATE_META --> CHUNK_TEXT[✂️ Chunk Text<br/>LangChain RecursiveCharacterTextSplitter<br/>size: 1000, overlap: 200]
    
    CHUNK_TEXT --> CHUNK_COMPLETE{📋 All Files Chunked?}
    CHUNK_COMPLETE -->|❌ No| PROCESS_LOOP
    CHUNK_COMPLETE -->|✅ Yes| BATCH_EMBED[📦 Batch Process Chunks<br/>Prepare for embedding]
    
    BATCH_EMBED --> EMBED_LOOP{🔤 Generate Embeddings}
    EMBED_LOOP --> CALL_GEMINI[🌟 Call Gemini Embeddings API<br/>models/embedding-001]
    
    CALL_GEMINI --> EMBED_RESPONSE{📨 API Response OK?}
    EMBED_RESPONSE -->|❌ Error| RETRY_EMBED{🔄 Retry Embedding?<br/>Rate limits, timeouts}
    
    RETRY_EMBED -->|✅ Yes| WAIT_RETRY[⏳ Wait & Retry]
    RETRY_EMBED -->|❌ No| EMBED_ERROR[❌ Embedding Generation Failed]
    WAIT_RETRY --> CALL_GEMINI
    
    EMBED_RESPONSE -->|✅ Success| STORE_TYPESENSE[🔍 Store in Typesense<br/>Documents + Embeddings]
    
    STORE_TYPESENSE --> INDEX_SUCCESS{✅ Indexing Successful?}
    INDEX_SUCCESS -->|❌ Error| INDEX_ERROR[❌ Indexing Failed<br/>Typesense connection error]
    INDEX_SUCCESS -->|✅ Success| UPDATE_SESSION[💾 Update Session State<br/>indexed_documents dictionary]
    
    UPDATE_SESSION --> INDEX_COMPLETE{📋 All Batches Indexed?}
    INDEX_COMPLETE -->|❌ No| EMBED_LOOP
    INDEX_COMPLETE -->|✅ Yes| SUCCESS_MESSAGE[✅ Show Success Message<br/>Documents indexed successfully]
    
    SUCCESS_MESSAGE --> UPDATE_UI[🖥️ Update UI<br/>Show indexed documents list]
    UPDATE_UI --> PROCESSING_COMPLETE([✅ Processing Complete])
    
    %% Error paths
    SHOW_VALIDATION_ERROR --> END([🔚 End])
    SHOW_FILE_ERROR --> CONTINUE_NEXT{📄 More files?}
    EMBED_ERROR --> CLEANUP_FAILED[🧹 Cleanup Failed Files]
    INDEX_ERROR --> CLEANUP_FAILED
    CLEANUP_FAILED --> ERROR_MESSAGE[❌ Show Error Message]
    ERROR_MESSAGE --> END
    
    CONTINUE_NEXT -->|✅ Yes| PROCESS_LOOP
    CONTINUE_NEXT -->|❌ No| PARTIAL_SUCCESS[⚠️ Partial Success Message]
    PARTIAL_SUCCESS --> END
    
    classDef uploadNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef processNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef decisionNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef errorNode fill:#ffebee,stroke:#f44336,stroke-width:2px
    classDef successNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    classDef endNode fill:#e8eaf6,stroke:#3f51b5,stroke-width:2px

    class UPLOAD_START,UPDATE_UI uploadNode
    class CREATE_UPLOADS_DIR,GENERATE_FILENAME,SAVE_TO_UPLOADS,EXTRACT_TEXT,GENERATE_META,CHUNK_TEXT,BATCH_EMBED,CALL_GEMINI,STORE_TYPESENSE,UPDATE_SESSION processNode
    class VALIDATE_FILES,PROCESS_LOOP,VALIDATE_PDF,CHUNK_COMPLETE,EMBED_LOOP,EMBED_RESPONSE,RETRY_EMBED,INDEX_SUCCESS,INDEX_COMPLETE,CONTINUE_NEXT decisionNode
    class SHOW_VALIDATION_ERROR,DELETE_INVALID,SHOW_FILE_ERROR,EMBED_ERROR,INDEX_ERROR,CLEANUP_FAILED,ERROR_MESSAGE errorNode
    class SUCCESS_MESSAGE,PARTIAL_SUCCESS successNode
    class PROCESSING_COMPLETE,END endNode
```

## 💬 Chat Question & Answer Flow

```mermaid
flowchart TD
    CHAT_START([💭 User Asks Question]) --> VALIDATE_INPUT{✅ Valid Input?<br/>Non-empty, reasonable length}
    
    VALIDATE_INPUT -->|❌ Invalid| SHOW_INPUT_ERROR[❌ Input Validation Error<br/>Empty or too long]
    VALIDATE_INPUT -->|✅ Valid| CHECK_DOCS{📚 Documents Available?<br/>indexed_documents not empty}
    
    CHECK_DOCS -->|❌ No Docs| SHOW_NO_DOCS[⚠️ No Documents Available<br/>Upload PDFs first]
    CHECK_DOCS -->|✅ Has Docs| ADD_USER_MSG[💾 Add User Message<br/>to chat history]
    
    ADD_USER_MSG --> GET_SEARCH_MODE[🔍 Get Search Mode<br/>text/vector/hybrid from UI]
    GET_SEARCH_MODE --> SEARCH_BRANCH{🔀 Search Mode?}
    
    %% Text Search Path
    SEARCH_BRANCH -->|📝 Text| TEXT_SEARCH[📝 Text Search<br/>BM25 keyword matching]
    TEXT_SEARCH --> TEXT_RESULTS[📋 Text Search Results]
    
    %% Vector Search Path  
    SEARCH_BRANCH -->|🔢 Vector| EMBED_QUERY[🔤 Generate Query Embedding<br/>Gemini embeddings API]
    EMBED_QUERY --> VECTOR_SEARCH[🔢 Vector Search<br/>Cosine similarity in Typesense]
    VECTOR_SEARCH --> VECTOR_RESULTS[📋 Vector Search Results]
    
    %% Hybrid Search Path
    SEARCH_BRANCH -->|⚡ Hybrid| PARALLEL_SEARCH[🔀 Parallel Search<br/>Text + Vector simultaneously]
    PARALLEL_SEARCH --> EMBED_QUERY
    PARALLEL_SEARCH --> HYBRID_TEXT[📝 Text Component<br/>BM25 scoring]
    
    EMBED_QUERY --> HYBRID_VECTOR[🔢 Vector Component<br/>Semantic similarity]
    HYBRID_TEXT --> COMBINE_SCORES[⚖️ Combine Scores<br/>Alpha weighting (α=0.7)]
    HYBRID_VECTOR --> COMBINE_SCORES
    COMBINE_SCORES --> HYBRID_RESULTS[📋 Hybrid Search Results]
    
    %% Results Processing
    TEXT_RESULTS --> CHECK_RESULTS{📊 Results Found?}
    VECTOR_RESULTS --> CHECK_RESULTS
    HYBRID_RESULTS --> CHECK_RESULTS
    
    CHECK_RESULTS -->|❌ No Results| NO_RESULTS[❌ No Relevant Documents<br/>Try different keywords]
    CHECK_RESULTS -->|✅ Has Results| PREPARE_CONTEXT[📝 Prepare Context<br/>Extract text from top results]
    
    PREPARE_CONTEXT --> BUILD_PROMPT[🔨 Build LLM Prompt<br/>System prompt + context + question]
    BUILD_PROMPT --> CALL_LLM[🤖 Call Gemini LLM<br/>gemini-2.5-pro]
    
    CALL_LLM --> LLM_RESPONSE{📨 LLM Response OK?}
    LLM_RESPONSE -->|❌ Error| RETRY_LLM{🔄 Retry LLM Call?<br/>Rate limits, API errors}
    
    RETRY_LLM -->|✅ Yes| WAIT_LLM_RETRY[⏳ Wait & Retry LLM]
    RETRY_LLM -->|❌ No| LLM_ERROR[❌ LLM Generation Error<br/>Show error message]
    WAIT_LLM_RETRY --> CALL_LLM
    
    LLM_RESPONSE -->|✅ Success| EXTRACT_ANSWER[📖 Extract Answer<br/>Parse LLM response]
    EXTRACT_ANSWER --> PREPARE_SOURCES[📚 Prepare Source Citations<br/>Format document references]
    
    PREPARE_SOURCES --> ADD_ASSISTANT_MSG[💾 Add Assistant Message<br/>Answer + sources to history]
    ADD_ASSISTANT_MSG --> DISPLAY_RESPONSE[🖥️ Display Response<br/>Answer + expandable sources]
    
    DISPLAY_RESPONSE --> UPDATE_METRICS[📊 Update Chat Metrics<br/>Message count, etc.]
    UPDATE_METRICS --> CHAT_COMPLETE([✅ Chat Response Complete])
    
    %% Error Handling
    SHOW_INPUT_ERROR --> CHAT_END([🔚 End])
    SHOW_NO_DOCS --> CHAT_END
    NO_RESULTS --> FALLBACK_RESPONSE[🤖 Generate Fallback Response<br/>"I couldn't find relevant information"]
    FALLBACK_RESPONSE --> ADD_ASSISTANT_MSG
    LLM_ERROR --> ERROR_MSG[❌ Add Error Message<br/>to chat history]
    ERROR_MSG --> DISPLAY_RESPONSE
    
    classDef chatNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef searchNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef processNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef decisionNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef errorNode fill:#ffebee,stroke:#f44336,stroke-width:2px
    classDef successNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    classDef endNode fill:#e8eaf6,stroke:#3f51b5,stroke-width:2px

    class CHAT_START,ADD_USER_MSG,ADD_ASSISTANT_MSG,DISPLAY_RESPONSE chatNode
    class TEXT_SEARCH,VECTOR_SEARCH,PARALLEL_SEARCH,HYBRID_TEXT,HYBRID_VECTOR,COMBINE_SCORES searchNode
    class GET_SEARCH_MODE,EMBED_QUERY,PREPARE_CONTEXT,BUILD_PROMPT,CALL_LLM,EXTRACT_ANSWER,PREPARE_SOURCES,UPDATE_METRICS processNode
    class VALIDATE_INPUT,CHECK_DOCS,SEARCH_BRANCH,CHECK_RESULTS,LLM_RESPONSE,RETRY_LLM decisionNode
    class SHOW_INPUT_ERROR,SHOW_NO_DOCS,NO_RESULTS,LLM_ERROR,ERROR_MSG errorNode
    class FALLBACK_RESPONSE successNode
    class CHAT_COMPLETE,CHAT_END endNode
```

## 🗑️ Document Management Flow

```mermaid
flowchart TD
    MGMT_START([⚙️ Document Management Action]) --> ACTION_TYPE{🔀 Action Type?}
    
    %% Individual Document Removal
    ACTION_TYPE -->|🗑️ Remove Document| CONFIRM_REMOVE{❓ Confirm Removal?<br/>User clicks remove button}
    CONFIRM_REMOVE -->|❌ Cancel| MGMT_END([🔚 End])
    CONFIRM_REMOVE -->|✅ Confirm| DELETE_FROM_TS[🔍 Delete from Typesense<br/>Remove document chunks]
    
    DELETE_FROM_TS --> TS_DELETE_SUCCESS{✅ Typesense Deletion OK?}
    TS_DELETE_SUCCESS -->|❌ Error| SHOW_DELETE_ERROR[❌ Show Deletion Error<br/>Typesense connection issue]
    TS_DELETE_SUCCESS -->|✅ Success| DELETE_PDF_FILE[🗑️ Delete PDF File<br/>Remove from data/uploads/]
    
    DELETE_PDF_FILE --> FILE_DELETE_SUCCESS{✅ File Deletion OK?}
    FILE_DELETE_SUCCESS -->|❌ Error| LOG_FILE_ERROR[📝 Log File Deletion Warning<br/>Continue anyway]
    FILE_DELETE_SUCCESS -->|✅ Success| LOG_FILE_SUCCESS[📝 Log Successful File Deletion]
    
    LOG_FILE_ERROR --> REMOVE_FROM_SESSION[💾 Remove from Session State<br/>indexed_documents]
    LOG_FILE_SUCCESS --> REMOVE_FROM_SESSION
    
    REMOVE_FROM_SESSION --> SHOW_REMOVE_SUCCESS[✅ Show Success Message<br/>Document removed]
    SHOW_REMOVE_SUCCESS --> REFRESH_UI[🔄 Refresh UI<br/>Update document list]
    
    %% Clear All Data
    ACTION_TYPE -->|🗑️ Clear All Data| CONFIRM_CLEAR{❓ Confirm Clear All?<br/>User clicks clear button}
    CONFIRM_CLEAR -->|❌ Cancel| MGMT_END
    CONFIRM_CLEAR -->|✅ Confirm| CLEAR_COLLECTION[🔍 Clear Typesense Collection<br/>Remove all documents]
    
    CLEAR_COLLECTION --> COLLECTION_CLEAR_SUCCESS{✅ Collection Clear OK?}
    COLLECTION_CLEAR_SUCCESS -->|❌ Error| SHOW_CLEAR_ERROR[❌ Show Clear Error<br/>Collection couldn't be cleared]
    COLLECTION_CLEAR_SUCCESS -->|✅ Success| CLEAR_ALL_FILES[🗑️ Clear All PDF Files<br/>Delete data/uploads/*.pdf]
    
    CLEAR_ALL_FILES --> ITERATE_FILES{📄 Process Each PDF File}
    ITERATE_FILES --> DELETE_EACH_FILE[🗑️ Delete Individual File]
    DELETE_EACH_FILE --> LOG_EACH_DELETE[📝 Log Each Deletion]
    LOG_EACH_DELETE --> MORE_FILES{📄 More Files?}
    MORE_FILES -->|✅ Yes| ITERATE_FILES
    MORE_FILES -->|❌ No| CLEAR_SESSION_STATE[💾 Clear Session State<br/>indexed_documents + messages]
    
    CLEAR_SESSION_STATE --> SHOW_CLEAR_SUCCESS[✅ Show Clear Success<br/>All data cleared]
    SHOW_CLEAR_SUCCESS --> REFRESH_UI
    
    %% Reset Chat History
    ACTION_TYPE -->|🔄 Reset Chat| CLEAR_CHAT_HISTORY[💾 Clear Chat Messages<br/>session_state.messages = []]
    CLEAR_CHAT_HISTORY --> SHOW_CHAT_RESET[✅ Show Chat Reset Message]
    SHOW_CHAT_RESET --> REFRESH_UI
    
    %% Load Existing Documents
    ACTION_TYPE -->|📚 Load Existing| FETCH_EXISTING[🔍 Fetch from Typesense<br/>Get existing documents]
    FETCH_EXISTING --> EXISTING_FOUND{📚 Documents Found?}
    EXISTING_FOUND -->|❌ None| SHOW_NO_EXISTING[⚠️ No Existing Documents<br/>Collection is empty]
    EXISTING_FOUND -->|✅ Found| UPDATE_SESSION_WITH_EXISTING[💾 Update Session State<br/>Load document metadata]
    
    UPDATE_SESSION_WITH_EXISTING --> SHOW_LOAD_SUCCESS[✅ Show Load Success<br/>X documents loaded]
    SHOW_LOAD_SUCCESS --> REFRESH_UI
    
    %% End Points
    REFRESH_UI --> MGMT_END
    SHOW_DELETE_ERROR --> MGMT_END
    SHOW_CLEAR_ERROR --> MGMT_END
    SHOW_NO_EXISTING --> MGMT_END
    
    classDef mgmtNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef deleteNode fill:#ffebee,stroke:#f44336,stroke-width:2px
    classDef processNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef decisionNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef successNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    classDef endNode fill:#e8eaf6,stroke:#3f51b5,stroke-width:2px

    class MGMT_START,REFRESH_UI mgmtNode
    class DELETE_FROM_TS,DELETE_PDF_FILE,CLEAR_COLLECTION,CLEAR_ALL_FILES,DELETE_EACH_FILE,CLEAR_CHAT_HISTORY deleteNode
    class LOG_FILE_ERROR,LOG_FILE_SUCCESS,LOG_EACH_DELETE,REMOVE_FROM_SESSION,CLEAR_SESSION_STATE,FETCH_EXISTING,UPDATE_SESSION_WITH_EXISTING processNode
    class ACTION_TYPE,CONFIRM_REMOVE,TS_DELETE_SUCCESS,FILE_DELETE_SUCCESS,CONFIRM_CLEAR,COLLECTION_CLEAR_SUCCESS,ITERATE_FILES,MORE_FILES,EXISTING_FOUND decisionNode
    class SHOW_REMOVE_SUCCESS,SHOW_CLEAR_SUCCESS,SHOW_CHAT_RESET,SHOW_LOAD_SUCCESS successNode
    class MGMT_END endNode
```

---

**Created by:** Krish Naik  
**Technology:** Typesense PDF RAG Assistant  
**Purpose:** Educational demonstration for YouTube  
**Last Updated:** Current Session