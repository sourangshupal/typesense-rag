import logging
import streamlit as st
from typing import Dict, Any, List
from datetime import datetime

def setup_logging(log_level: str = "INFO"):
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
        ]
    )

def load_css(file_path: str):
    try:
        with open(file_path, "r") as f:
            css = f.read()
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("CSS file not found. Using default styling.")

def format_file_size(size_bytes: int) -> str:
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"

def display_message(role: str, content: str, sources: List[Dict[str, Any]] = None):
    css_class = "user-message" if role == "user" else "assistant-message"
    role_icon = "👤" if role == "user" else "🤖"
    role_name = "You" if role == "user" else "Assistant"
    
    st.markdown(f"""
        <div class="{css_class}">
            <strong>{role_icon} {role_name}:</strong><br>
            {content}
        </div>
    """, unsafe_allow_html=True)
    
    if sources and role == "assistant":
        with st.expander("📚 Sources", expanded=False):
            for i, source in enumerate(sources, 1):
                st.markdown(f"""
                    <div class="source-citation">
                        <div class="source-filename">
                            📄 {source['filename']} (Chunk {source['chunk_index'] + 1}/{source['total_chunks']})
                        </div>
                        <div class="source-preview">
                            {source['text_preview']}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

def display_processing_status(current_step: str, progress: float = None):
    if progress is not None:
        st.progress(progress)
    st.info(f"🔄 {current_step}")

def display_success_message(message: str):
    st.success(f"✅ {message}")

def display_error_message(message: str):
    st.error(f"❌ {message}")

def display_warning_message(message: str):
    st.warning(f"⚠️ {message}")

def display_info_message(message: str):
    st.info(f"ℹ️ {message}")

def format_timestamp(timestamp: str) -> str:
    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return timestamp

def validate_api_key(api_key: str) -> bool:
    return api_key and len(api_key.strip()) > 0

def get_conversation_summary(messages: List[Dict[str, str]], max_length: int = 100) -> str:
    if not messages:
        return "No conversation yet"
    
    first_user_message = next((msg['content'] for msg in messages if msg['role'] == 'user'), "")
    
    if len(first_user_message) <= max_length:
        return first_user_message
    else:
        return first_user_message[:max_length] + "..."

def create_download_link(content: str, filename: str, mime_type: str = "text/plain"):
    import base64
    
    b64 = base64.b64encode(content.encode()).decode()
    href = f'<a href="data:{mime_type};base64,{b64}" download="{filename}">Download {filename}</a>'
    return href