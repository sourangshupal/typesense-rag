import hashlib
import logging
import sys
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import Config

logger = logging.getLogger(__name__)

class PDFProcessor:
    def __init__(self):
        self.converter = DocumentConverter()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=Config.CHUNK_SIZE,
            chunk_overlap=Config.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def extract_text_from_pdf(self, file_path: str) -> Dict[str, Any]:
        try:
            logger.info(f"Processing PDF: {file_path}")
            
            # Convert document
            result = self.converter.convert(file_path)
            
            # Extract text content
            full_text = result.document.export_to_markdown()
            
            # Get document metadata
            metadata = {
                "filename": Path(file_path).name,
                "file_path": file_path,
                "file_size": Path(file_path).stat().st_size,
                "processed_at": datetime.now().isoformat(),
                "total_pages": getattr(result.document, 'page_count', 0),
                "document_id": self._generate_document_id(file_path)
            }
            
            logger.info(f"Successfully extracted {len(full_text)} characters from {metadata['filename']}")
            
            return {
                "text": full_text,
                "metadata": metadata
            }
            
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {str(e)}")
            raise
    
    def chunk_text(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        try:
            logger.info(f"Chunking text for document: {metadata['filename']}")
            
            # Split text into chunks
            chunks = self.text_splitter.split_text(text)
            
            # Create chunk documents with metadata
            chunk_documents = []
            for i, chunk in enumerate(chunks):
                chunk_metadata = metadata.copy()
                chunk_metadata.update({
                    "chunk_id": f"{metadata['document_id']}_chunk_{i}",
                    "chunk_index": i,
                    "chunk_size": len(chunk),
                    "total_chunks": len(chunks)
                })
                
                chunk_documents.append({
                    "text": chunk,
                    "metadata": chunk_metadata
                })
            
            logger.info(f"Created {len(chunk_documents)} chunks for {metadata['filename']}")
            return chunk_documents
            
        except Exception as e:
            logger.error(f"Error chunking text: {str(e)}")
            raise
    
    def process_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        # Extract text from PDF
        extraction_result = self.extract_text_from_pdf(file_path)
        
        # Chunk the text
        chunks = self.chunk_text(
            extraction_result["text"],
            extraction_result["metadata"]
        )
        
        return chunks
    
    def process_multiple_pdfs(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        all_chunks = []
        
        for file_path in file_paths:
            try:
                chunks = self.process_pdf(file_path)
                all_chunks.extend(chunks)
                logger.info(f"Processed {len(chunks)} chunks from {Path(file_path).name}")
            except Exception as e:
                logger.error(f"Failed to process {file_path}: {str(e)}")
                continue
        
        return all_chunks
    
    def _generate_document_id(self, file_path: str) -> str:
        file_stats = Path(file_path).stat()
        unique_string = f"{file_path}_{file_stats.st_size}_{file_stats.st_mtime}"
        return hashlib.md5(unique_string.encode()).hexdigest()
    
    def validate_file(self, file_path: str) -> bool:
        try:
            path = Path(file_path)
            
            # Check if file exists
            if not path.exists():
                logger.error(f"File does not exist: {file_path}")
                return False
            
            # Check file size
            file_size_mb = path.stat().st_size / (1024 * 1024)
            if file_size_mb > Config.MAX_FILE_SIZE_MB:
                logger.error(f"File too large: {file_size_mb:.2f}MB > {Config.MAX_FILE_SIZE_MB}MB")
                return False
            
            # Check file extension
            if path.suffix.lower() not in ['.pdf']:
                logger.error(f"Unsupported file type: {path.suffix}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating file {file_path}: {str(e)}")
            return False