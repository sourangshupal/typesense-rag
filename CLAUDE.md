# Claude Context Preservation File

This file maintains context and important information about the PDF RAG Assistant project for future Claude Code sessions.

## 🎯 Project Overview

**Project Name**: PDF RAG Assistant with Typesense  
**Creator**: Made with Love by Krish Naik  
**Purpose**: Educational RAG application for YouTube demonstrations showcasing Typesense capabilities  
**Target**: Students learning AI/ML and RAG architectures  
**Complexity Level**: Beginner to Intermediate (kept simple for educational purposes)  
**Special Features**: Typesense logo integration for promotional video content

## 🛠️ Technology Stack & Versions

### Core Technologies (CONFIRMED WORKING VERSIONS)
- **Python**: 3.12+
- **LangChain**: 0.3.24
- **langchain-community**: Latest (no version pinned)
- **langchain-core**: Latest (no version pinned)  
- **langchain-text-splitters**: Latest (no version pinned)
- **langchain-google-genai**: 2.1.9
- **Typesense**: 0.21.0 (Python client) / 27.1 (Server)
- **Streamlit**: 1.47.0
- **Doclings**: 2.16.0 (for PDF processing)

### AI Models
- **Embeddings**: `gemini-embedding-001` (Google Gemini, 3072 dimensions)
- **LLM**: `gemini-2.5-pro` (Google Gemini)
- **API**: Google Gemini API via langchain-google-genai

### Infrastructure
- **Vector DB**: Typesense 27.1 (Docker container)
- **Container**: Docker Compose for Typesense
- **Web Framework**: Streamlit for UI

## 📁 Project Structure

```
typense-rag/
├── src/
│   ├── app.py              # Main Streamlit application
│   ├── config.py           # Environment configuration
│   ├── pdf_processor.py    # PDF processing with Doclings
│   ├── typesense_rag.py    # RAG implementation
│   └── utils.py            # Utility functions
├── static/styles.css       # Minimal custom CSS (simplified per user preference)
├── assets/logo.png         # Typesense logo for branding
├── scripts/
│   ├── setup.sh           # Automated setup
│   └── start_services.sh  # Service startup
├── workflow/              # Mermaid diagrams
├── data/                  # Data directories
├── docker-compose.yml     # Typesense config
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
├── CLAUDE.md             # This file
└── README.md             # Documentation
```

## 🔑 Key Implementation Details

### Configuration Management
- Environment variables managed via `src/config.py`
- Validation for required API keys
- Default values for all configuration options

### PDF Processing Pipeline
- Uses Doclings for PDF text extraction
- LangChain RecursiveCharacterTextSplitter for chunking
- Chunk size: 1000 characters, overlap: 200
- Document metadata and versioning with MD5 hashes

### Typesense Integration (CRITICAL FIXES APPLIED)
- Collection schema with proper embedding dimensions (3072-dim for gemini-embedding-001)
- Direct Typesense client (no LangChain wrapper)
- Three search modes: text, vector, and hybrid search
- Multi-search API for hybrid search implementation (FIXED - proper query_by parameter)
- Document indexing with proper embedding format
- Document persistence across application restarts
- **HYBRID SEARCH FIX**: Use only "text" in query_by, not "text,embedding"

### RAG Implementation
- Google Gemini embeddings via langchain-google-genai
- Vector similarity search through Typesense
- Context-aware answer generation
- Source citation and reference tracking

### User Interface (SIMPLIFIED PER USER FEEDBACK)
- Streamlit web application with minimal custom CSS
- Default Streamlit styling for better visibility
- Typesense logo integration in header and footer
- "Made with Love by Krish Naik" attribution in footer
- Sidebar for configuration and document management
- Chat interface with message history
- Real-time processing indicators with improved contrast
- Source citation display with better visibility
- Compact spacing and reduced header sizes

## ⚙️ Configuration Parameters

### Environment Variables (.env)
```bash
# Required
GOOGLE_API_KEY=your_api_key_here

# Typesense Configuration
TYPESENSE_HOST=localhost
TYPESENSE_PORT=8108
TYPESENSE_PROTOCOL=http
TYPESENSE_API_KEY=xyz
TYPESENSE_COLLECTION_NAME=pdf-rag-documents

# Processing Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_FILE_SIZE_MB=50

# Model Configuration
EMBEDDING_MODEL=gemini-embedding-001
EMBEDDING_DIMENSIONS=3072
LLM_MODEL=gemini-2.5-pro
TEMPERATURE=0.7
MAX_TOKENS=8192
```

### Docker Configuration
- Typesense 27.1 container
- Port mapping: 8108:8108
- Data persistence: `./data/typesense-data:/data`
- Health checks enabled

## 🚨 Critical Technical Fixes & Implementation Notes

### Major Bug Fixes Applied
1. **Collection Schema Fix**: Updated to `num_dim: 3072` for gemini-embedding-001 model
2. **Search Results Fix**: Corrected embedding format in multi_search API
3. **Module Import Fix**: Added sys.path.insert() and nest-asyncio for Streamlit
4. **Document Persistence**: Implemented get_existing_documents() for session continuity
5. **UI Visibility Fix**: Simplified CSS with better contrast ratios
6. **Asyncio Fix**: Applied nest_asyncio.apply() for event loop compatibility
7. **HYBRID SEARCH FIX**: Fixed query_by parameter - use only "text", not "text,embedding"

### Search Functionality Implementation
```python
# Correct embedding field schema (CRITICAL)
{'name': 'embedding', 'type': 'float[]', 'num_dim': 3072}

# Hybrid search with multi_search API (FIXED)
vector_query = f"embedding:([{','.join([str(x) for x in query_embedding])}], alpha: 0.7)"
search_request = {
    "searches": [{
        "collection": self.config.TYPESENSE_COLLECTION_NAME,
        "q": query,
        "query_by": "text",  # CRITICAL: Only "text", NOT "text,embedding"
        "vector_query": vector_query,
        "per_page": num_results,
        "include_fields": "text,filename,document_id,chunk_index,total_chunks"
    }]
}
```

## 🚨 Previous Implementation Issues (RESOLVED)

### Version Compatibility Issues Resolved
1. **Typesense Version**: Updated from 1.1.1 to 27.1 (server) for better RAG support
2. **LangChain**: Fixed to 0.3.24 with flexible community packages
3. **Google Models**: Uses `embedding-001` and `gemini-2.5-pro`
4. **Dependencies**: Removed `hashlib-compat` as it's not needed

### Architecture Decisions
1. **Simplified RAG**: Uses Typesense built-in capabilities instead of complex custom RAG
2. **Educational Focus**: Code is well-commented and structured for learning
3. **Error Handling**: Comprehensive error handling and user feedback
4. **Scalability**: Designed for single-user educational use, not production scale

### Design Decisions & User Requirements
- Single-user application (educational purpose)
- Local file processing (privacy-focused)
- Memory-based conversation history (simplicity)
- Minimal custom CSS per user feedback ("UI looks very bad. Please use the default Streamlit one")
- Document persistence across sessions (user requirement)
- Three search modes for educational demonstration
- Typesense branding for promotional video content

## 🔄 Development Workflow

### Setup Process (UV Package Manager)
1. Install UV: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. Create virtual environment: `uv venv`
3. Activate environment: `source .venv/bin/activate` (Linux/Mac) or `.venv\Scripts\activate` (Windows)
4. Install dependencies: `uv pip install -r requirements.txt`
5. Set up Typesense: `docker-compose up -d`
6. Configure `.env` with Google API key
7. Run application: `python run_app.py`
8. Access app at `http://localhost:8501`

### Alternative Setup (Traditional)
1. Run `./scripts/setup.sh` for automated setup
2. Configure `.env` with Google API key
3. Start services with `./scripts/start_services.sh`

### Import Path Solution
- **Problem**: Python can't find `src` module when running `streamlit run src/app.py`
- **Solution**: Created `run_app.py` launcher that properly sets up Python path
- **Alternative**: Use `PYTHONPATH=. streamlit run src/app.py`
- **Files Modified**: Added sys.path.insert() to all src/*.py files for robustness

### Testing Approach
- Manual testing with sample PDFs
- Health checks for Typesense connectivity
- Validation for file uploads and processing
- Error scenario testing

### Code Quality
- Black code formatting
- Flake8 linting
- Comprehensive logging
- Type hints where appropriate

## 📝 Future Enhancement Ideas

### Immediate Improvements
- Add proper logging configuration
- Implement progress bars for batch processing
- Add conversation export functionality
- Create sample dataset for testing

### Advanced Features (Future)
- Multi-user support with authentication
- Cloud deployment configurations
- Advanced chunking strategies
- Document update and versioning
- Analytics and usage tracking

## 🐛 Common Issues & Solutions

### Setup Issues
1. **Python Version**: Ensure Python 3.12+ is available
2. **Docker**: Verify Docker and Docker Compose are installed
3. **API Keys**: Google API key must have Gemini access
4. **Permissions**: Scripts need execute permissions (`chmod +x`)

### Runtime Issues
1. **Typesense Connection**: Check if container is running (`docker-compose ps`)
2. **Memory Issues**: Large PDFs may need memory adjustment
3. **Processing Failures**: Verify PDF files are not corrupted
4. **Search Issues**: Check collection exists and has documents

## 📊 Performance Considerations

### Optimizations Implemented
- Batch document indexing (size: 10)
- Lazy loading of AI models
- Efficient text chunking strategy
- Connection pooling for Typesense

### Resource Requirements
- RAM: 2GB minimum, 4GB recommended
- Storage: 1GB for application, additional for documents
- CPU: 2 cores minimum for concurrent processing

## 🔐 Security Considerations

### Current Security Measures
- Environment variable for API keys
- No sensitive data in version control
- Input validation for file uploads
- File size limitations

### Production Security Needs
- HTTPS implementation
- Authentication and authorization
- API rate limiting
- Input sanitization
- Audit logging

## 🌟 Typesense Benefits (Educational Focus)

### Why Typesense for RAG Applications
1. **Lightning-Fast Performance**
   - Built in Rust for maximum speed
   - Sub-50ms search latencies even with millions of documents
   - Memory-efficient indexing and retrieval

2. **Developer-Friendly Features**
   - Simple REST API
   - Built-in typo tolerance
   - Auto-complete and faceting
   - Real-time indexing

3. **Production-Ready Capabilities**
   - High availability clustering
   - Horizontal scaling
   - RAFT consensus for consistency
   - Comprehensive monitoring

### Search Types Implemented
1. **Text Search**: Traditional keyword-based search using BM25 algorithm
2. **Vector Search**: Semantic similarity using 3072-dimensional embeddings from gemini-embedding-001
3. **Hybrid Search**: Combines text and vector search with alpha weighting (FIXED - now working correctly)

### UV Package Manager Benefits
- **Speed**: 10-100x faster than pip for dependency resolution
- **Reliability**: Built in Rust with better dependency resolution
- **Compatibility**: Drop-in replacement for pip with better caching

## 📚 Educational Value

### Learning Outcomes
1. **RAG Architecture**: Understanding modern retrieval systems
2. **Vector Databases**: Hands-on Typesense experience
3. **LLM Integration**: Google Gemini API usage
4. **Full-Stack Development**: Python, Docker, web interfaces
5. **Production Patterns**: Error handling, logging, configuration

### Teaching Points
- Importance of chunking strategies
- Vector search vs. keyword search
- LLM context management
- Real-world AI application development
- Docker containerization benefits

## 🔧 Recent Critical Fixes (Latest Session)

### Hybrid Search Complete Fix
**Issue**: Hybrid search was failing with "Vector field `embedding` is not an auto-embedding field" error
**Root Cause**: Including `embedding` field in `query_by` parameter
**Solution Applied**:
```python
# WRONG (was causing errors):
"query_by": "text,embedding"

# CORRECT (working solution):
"query_by": "text"  # Only text field for keyword search
"vector_query": vector_query  # Separate parameter for vector search
```

### Updated Configuration
- **Embedding Model**: Changed from `models/embedding-001` to `gemini-embedding-001`
- **Embedding Dimensions**: Updated from 768 to 3072 dimensions
- **Collection Schema**: Updated to support 3072 dimensions
- **Documentation**: Updated README.md and CLAUDE.md with correct configuration

### Test Files Organization
- Moved all test files from root to `tests/` folder:
  - `simple_test.py` → `tests/simple_test.py`
  - `test_all_search_modes.py` → `tests/test_all_search_modes.py`
  - `test_ask_question.py` → `tests/test_ask_question.py`
  - `test_hybrid_debug.py` → `tests/test_hybrid_debug.py`
  - `test_ui_query.py` → `tests/test_ui_query.py`

### Verification Results
✅ **All three search modes now working correctly**:
- Text search: ✅ Working
- Vector search: ✅ Working  
- Hybrid search: ✅ **FIXED** - now properly combining text and vector results

✅ **UI queries working**: "Which EfficientNet model performed best?" now returns proper answers

✅ **Documentation updated**: README.md and CLAUDE.md reflect current working configuration

---

**Last Updated**: Current session - Hybrid search fix completed
**Next Session Tasks**: All major functionality working - system ready for use
**Important**: Always validate dependencies and versions before making changes
**CRITICAL**: Hybrid search fix - use only "text" in query_by, not "text,embedding"