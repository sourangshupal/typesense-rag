import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Google API Configuration
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    
    # Typesense Configuration
    TYPESENSE_HOST = os.getenv("TYPESENSE_HOST", "localhost")
    TYPESENSE_PORT = int(os.getenv("TYPESENSE_PORT", 8108))
    TYPESENSE_PROTOCOL = os.getenv("TYPESENSE_PROTOCOL", "http")
    TYPESENSE_API_KEY = os.getenv("TYPESENSE_API_KEY", "xyz")
    TYPESENSE_COLLECTION_NAME = os.getenv("TYPESENSE_COLLECTION_NAME", "pdf-rag-documents")
    
    # Application Configuration
    APP_TITLE = os.getenv("APP_TITLE", "TYPESENSE PDF RAG Assistant")
    APP_DESCRIPTION = os.getenv("APP_DESCRIPTION", "Ask questions about your PDF documents using AI")
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1000))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 200))
    MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", 50))
    
    # Gemini Model Configuration
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")
    EMBEDDING_DIMENSIONS = int(os.getenv("EMBEDDING_DIMENSIONS", 3072))  # gemini-embedding-001 default dimensions
    LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-pro")
    TEMPERATURE = float(os.getenv("TEMPERATURE", 0.7))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", 8192))
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls):
        if not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY environment variable is required")
        if not cls.TYPESENSE_API_KEY:
            raise ValueError("TYPESENSE_API_KEY environment variable is required")
        return True