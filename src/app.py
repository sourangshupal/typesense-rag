import streamlit as st
import logging
import tempfile
import os
import sys
import time
from pathlib import Path
from typing import List, Dict, Any

# Fix asyncio event loop issue for Streamlit
import nest_asyncio
nest_asyncio.apply()

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import Config
from src.pdf_processor import PDFProcessor
from src.typesense_rag import TypesenseRAG
from src.utils import (
    setup_logging, load_css, format_file_size, display_message,
    display_processing_status, display_success_message, display_error_message,
    display_warning_message, display_info_message, format_timestamp,
    validate_api_key, get_conversation_summary
)

# Page configuration
st.set_page_config(
    page_title=Config.APP_TITLE,
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Setup logging
setup_logging(Config.LOG_LEVEL)
logger = logging.getLogger(__name__)

# Load custom CSS
load_css("static/styles.css")

# Initialize session state
def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "rag_system" not in st.session_state:
        st.session_state.rag_system = None
    if "pdf_processor" not in st.session_state:
        st.session_state.pdf_processor = None
    if "indexed_documents" not in st.session_state:
        st.session_state.indexed_documents = {}

def initialize_system():
    try:
        # Validate configuration
        Config.validate()
        
        # Initialize components
        if st.session_state.rag_system is None:
            with st.spinner("Initializing RAG system..."):
                st.session_state.rag_system = TypesenseRAG()
                st.session_state.pdf_processor = PDFProcessor()
                
                # Load existing documents from Typesense
                logger.info("Loading existing documents from Typesense...")
                existing_docs = st.session_state.rag_system.get_existing_documents()
                logger.info(f"Found {len(existing_docs)} existing documents")
                
                if existing_docs:
                    st.session_state.indexed_documents.update(existing_docs)
                    display_success_message(f"System initialized! Found {len(existing_docs)} existing documents.")
                    logger.info(f"Updated session state with {len(st.session_state.indexed_documents)} documents")
                else:
                    display_success_message("System initialized successfully!")
                    logger.info("No existing documents found")
            
    except ValueError as e:
        display_error_message(f"Configuration error: {str(e)}")
        st.stop()
    except Exception as e:
        display_error_message(f"Failed to initialize system: {str(e)}")
        st.stop()

def process_uploaded_files(uploaded_files: List) -> bool:
    if not uploaded_files:
        return False
    
    try:
        all_chunks = []
        
        # Create uploads directory if it doesn't exist
        uploads_dir = Path(project_root) / "data" / "uploads"
        uploads_dir.mkdir(parents=True, exist_ok=True)
        
        for uploaded_file in uploaded_files:
            # Save file to permanent uploads directory
            safe_filename = f"{int(time.time())}_{uploaded_file.name}"
            file_path = uploads_dir / safe_filename
            
            with open(file_path, "wb") as f:
                f.write(uploaded_file.read())
            
            try:
                # Validate file
                if not st.session_state.pdf_processor.validate_file(str(file_path)):
                    display_error_message(f"Invalid file: {uploaded_file.name}")
                    # Remove invalid file
                    file_path.unlink()
                    continue
                
                # Process PDF
                display_processing_status(f"Processing {uploaded_file.name}...")
                chunks = st.session_state.pdf_processor.process_pdf(str(file_path))
                
                if chunks:
                    all_chunks.extend(chunks)
                    st.session_state.indexed_documents[chunks[0]['metadata']['document_id']] = {
                        'filename': uploaded_file.name,
                        'original_filename': uploaded_file.name,
                        'saved_filename': safe_filename,
                        'file_path': str(file_path),
                        'chunks_count': len(chunks),
                        'processed_at': chunks[0]['metadata']['processed_at']
                    }
                    display_success_message(f"Processed {uploaded_file.name}: {len(chunks)} chunks")
                    logger.info(f"Saved file to: {file_path}")
                else:
                    # Remove file if processing failed
                    file_path.unlink()
                    display_warning_message(f"Failed to process {uploaded_file.name}")
                    
            except Exception as e:
                # Remove file if processing failed
                if file_path.exists():
                    file_path.unlink()
                display_error_message(f"Error processing {uploaded_file.name}: {str(e)}")
                logger.error(f"Error processing {uploaded_file.name}: {str(e)}")
        
        if all_chunks:
            # Index documents
            display_processing_status("Indexing documents...")
            success = st.session_state.rag_system.index_documents(all_chunks)
            
            if success:
                display_success_message(f"Successfully indexed {len(all_chunks)} chunks from {len(uploaded_files)} files")
                return True
            else:
                display_error_message("Failed to index documents")
                return False
        else:
            display_warning_message("No valid documents to process")
            return False
            
    except Exception as e:
        display_error_message(f"Error processing files: {str(e)}")
        return False

def handle_chat_input():
    user_input = st.session_state.get("chat_input", "").strip()
    
    if user_input:
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Generate response
        search_mode = st.session_state.get("search_mode", "hybrid")
        with st.spinner(f"Thinking... (using {search_mode} search)"):
            try:
                response = st.session_state.rag_system.ask_question(user_input, search_mode=search_mode)
                
                # Add assistant message to chat history
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": response['answer'],
                    "sources": response.get('sources', [])
                })
                
            except Exception as e:
                error_msg = f"Error generating response: {str(e)}"
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": error_msg,
                    "sources": []
                })
        
        # Clear input
        st.session_state.chat_input = ""

def main():
    # Initialize session state
    init_session_state()
    
    # App header with Typesense logo (reduced spacing)
    st.markdown('<div class="main-header">', unsafe_allow_html=True)
    col1, col2 = st.columns([1, 4])
    
    with col1:
        # Display Typesense logo
        logo_path = Path(__file__).parent.parent / "assets" / "logo.png"
        if logo_path.exists():
            st.image(str(logo_path), width=100)
    
    with col2:
        st.markdown(f"# 📚 {Config.APP_TITLE}")
        st.markdown(f"*{Config.APP_DESCRIPTION}*")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Configuration")
        
        # API Key input
        google_api_key = st.text_input(
            "Google API Key",
            type="password",
            value=Config.GOOGLE_API_KEY or "",
            help="Enter your Google API Key for Gemini models"
        )
        
        if google_api_key:
            Config.GOOGLE_API_KEY = google_api_key
            os.environ["GOOGLE_API_KEY"] = google_api_key
            
            # Auto-initialize system if API key is provided and system not initialized
            if st.session_state.rag_system is None:
                initialize_system()
        
        # Search mode selection
        search_mode = st.selectbox(
            "🔍 Search Mode",
            ["hybrid", "vector", "text"],
            help="Choose search strategy: hybrid (best), vector (semantic), or text (keyword)"
        )
        
        # Store search mode in session state
        st.session_state.search_mode = search_mode
        
        st.divider()
        
        # File upload
        st.header("📄 Document Upload")
        uploaded_files = st.file_uploader(
            "Upload PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help=f"Upload PDF files (max {Config.MAX_FILE_SIZE_MB}MB each)"
        )
        
        if uploaded_files:
            if st.button("🔄 Process Files", type="primary"):
                if validate_api_key(google_api_key):
                    initialize_system()
                    success = process_uploaded_files(uploaded_files)
                    if success:
                        st.rerun()
                else:
                    display_error_message("Please enter a valid Google API Key")
        
        st.divider()
        
        # System status
        st.header("📊 System Status")
        
        if st.session_state.rag_system:
            try:
                stats = st.session_state.rag_system.get_collection_stats()
                logger.info(f"UI: Retrieved collection stats: {stats}")
                if stats:
                    doc_count = stats.get('num_documents', 0)
                    st.metric("Documents Indexed", doc_count)
                    st.metric("Collection", stats.get('name', 'N/A'))
                    logger.info(f"UI: Displaying {doc_count} documents")
                else:
                    logger.warning("UI: No collection stats retrieved")
                    st.metric("Documents Indexed", "Error")
                    st.metric("Collection", "Error")
                    
                    # Show sample documents for debugging
                    if stats.get('sample_documents'):
                        with st.expander("🔍 Sample Documents (Debug Info)"):
                            for i, doc in enumerate(stats['sample_documents']):
                                st.write(f"**Document {i+1}:**")
                                st.write(f"- **ID:** {doc['id']}")
                                st.write(f"- **Filename:** {doc['filename']}")
                                st.write(f"- **Text Preview:** {doc['text_preview']}")
                                st.write("---")
                    
                    # Add refresh button if there are documents in Typesense but not in session
                    if stats.get('num_documents', 0) > 0 and not st.session_state.indexed_documents:
                        if st.button("🔄 Load Existing Documents", type="primary"):
                            existing_docs = st.session_state.rag_system.get_existing_documents()
                            if existing_docs:
                                st.session_state.indexed_documents.update(existing_docs)
                                display_success_message(f"Loaded {len(existing_docs)} existing documents!")
                                st.rerun()
                            else:
                                display_warning_message("No documents found to load")
                                
            except Exception as e:
                st.warning(f"Could not fetch system stats: {str(e)}")
        
        # Indexed documents
        if st.session_state.indexed_documents:
            st.subheader("📋 Indexed Documents")
            for doc_id, doc_info in st.session_state.indexed_documents.items():
                with st.expander(f"📄 {doc_info['filename']}"):
                    st.write(f"**Chunks:** {doc_info['chunks_count']}")
                    st.write(f"**Processed:** {format_timestamp(doc_info['processed_at'])}")
                    if 'saved_filename' in doc_info:
                        st.write(f"**Saved as:** {doc_info['saved_filename']}")
                        st.write(f"**Location:** `data/uploads/{doc_info['saved_filename']}`")
                    
                    if st.button(f"🗑️ Remove", key=f"remove_{doc_id}"):
                        if st.session_state.rag_system.delete_document(doc_id):
                            # Also remove the saved PDF file if it exists
                            if 'file_path' in doc_info:
                                try:
                                    file_path = Path(doc_info['file_path'])
                                    if file_path.exists():
                                        file_path.unlink()
                                        logger.info(f"Deleted saved file: {file_path}")
                                except Exception as e:
                                    logger.warning(f"Could not delete saved file: {str(e)}")
                            
                            del st.session_state.indexed_documents[doc_id]
                            display_success_message(f"Removed {doc_info['filename']}")
                            st.rerun()
        
        st.divider()
        
        # System actions
        st.header("⚙️ Actions")
        
        if st.button("🔍 Debug Search Issue", help="Debug why search returns 0 results"):
            if st.session_state.rag_system:
                debug_results = st.session_state.rag_system.debug_search_issue("IoT")
                st.json(debug_results)
        
        if st.button("🗑️ Clear All Data", type="secondary", help="Remove all indexed documents"):
            if st.session_state.rag_system:
                logger.info("UI: User clicked Clear All Data")
                result = st.session_state.rag_system.clear_collection()
                if result:
                    # Clear all saved PDF files
                    uploads_dir = Path(project_root) / "data" / "uploads"
                    if uploads_dir.exists():
                        for pdf_file in uploads_dir.glob("*.pdf"):
                            try:
                                pdf_file.unlink()
                                logger.info(f"Deleted saved file: {pdf_file}")
                            except Exception as e:
                                logger.warning(f"Could not delete saved file {pdf_file}: {str(e)}")
                    
                    # Clear session state
                    st.session_state.indexed_documents = {}
                    st.session_state.messages = []
                    logger.info("UI: Cleared session state data and saved files")
                    display_success_message("All data cleared successfully!")
                    st.rerun()
                else:
                    display_error_message("Failed to clear collection data")
                    logger.error("UI: Failed to clear collection")
        
        if st.button("🔄 Reset Chat", help="Clear conversation history"):
            st.session_state.messages = []
            display_success_message("Chat history cleared")
            st.rerun()
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("💬 Chat with your Documents")
        
        # Display chat messages
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.messages:
                display_message(
                    message["role"], 
                    message["content"], 
                    message.get("sources", [])
                )
        
        # Chat input
        if st.session_state.rag_system and st.session_state.indexed_documents:
            st.text_input(
                "Ask a question about your documents...",
                key="chat_input",
                on_change=handle_chat_input,
                placeholder="e.g., What are the main topics discussed in the documents?"
            )
        else:
            st.info("👈 Please upload and process some PDF documents to start chatting!")
    
    with col2:
        st.header("ℹ️ Help & Tips")
        
        st.markdown("""
        ### How to use:
        1. **Enter your Google API Key** in the sidebar
        2. **Upload PDF files** using the file uploader
        3. **Click "Process Files"** to index your documents
        4. **Ask questions** about your documents in the chat
        
        ### Tips:
        - Ask specific questions for better results
        - Use keywords from your documents
        - Check the sources to verify information
        - Clear old data when switching topics
        
        ### Supported formats:
        - PDF files up to {Config.MAX_FILE_SIZE_MB}MB
        
        ### Example questions:
        - "What are the main conclusions?"
        - "Summarize the key findings"
        - "What does the document say about...?"
        """)
        
        if st.session_state.messages:
            st.header("📊 Conversation Stats")
            st.metric("Messages", len(st.session_state.messages))
            st.metric("Questions Asked", len([m for m in st.session_state.messages if m["role"] == "user"]))
    
    # Footer with Typesense attribution and creator credit
    st.markdown('<div class="footer-section">', unsafe_allow_html=True)
    st.markdown("---")
    
    footer_col1, footer_col2 = st.columns([4, 1])
    
    with footer_col1:
        st.markdown("**Powered by Typesense** - Lightning-fast, typo-tolerant search engine")
        st.markdown("🔗 Learn more at [typesense.org](https://typesense.org)")
        st.markdown("❤️ **Made with Love by Krish Naik**")
    
    with footer_col2:
        # Small logo in footer
        logo_path = Path(__file__).parent.parent / "assets" / "logo.png"
        if logo_path.exists():
            st.image(str(logo_path), width=70)
    
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()