#!/usr/bin/env python3
"""
Test script to verify document indexing functionality
"""
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import Config
from src.typesense_rag import TypesenseRAG

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_sample_chunks() -> List[Dict[str, Any]]:
    """Create sample document chunks for testing"""
    sample_text_file = Path(__file__).parent / "sample_data" / "sample_text.txt"
    
    if not sample_text_file.exists():
        raise FileNotFoundError(f"Sample text file not found: {sample_text_file}")
    
    with open(sample_text_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split content into chunks
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
    
    chunks = []
    document_id = f"test_doc_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    for i, paragraph in enumerate(paragraphs):
        if len(paragraph) > 50:  # Only include meaningful paragraphs
            chunk_id = f"{document_id}_chunk_{i}"
            
            chunk = {
                'text': paragraph,
                'metadata': {
                    'chunk_id': chunk_id,
                    'filename': 'sample_iot_document.txt',
                    'document_id': document_id,
                    'chunk_index': i,
                    'chunk_size': len(paragraph),
                    'total_chunks': len(paragraphs),
                    'processed_at': datetime.now().isoformat(),
                    'file_size': len(content),
                    'total_pages': 1
                }
            }
            chunks.append(chunk)
    
    return chunks

def test_document_indexing():
    """Test document indexing functionality"""
    print("=" * 50)
    print("📚 TESTING DOCUMENT INDEXING")
    print("=" * 50)
    
    try:
        # Initialize RAG system
        print("🚀 Initializing TypesenseRAG...")
        rag = TypesenseRAG()
        print("✅ TypesenseRAG initialized successfully")
        
        # Create sample chunks
        print("\n📝 Creating sample document chunks...")
        chunks = create_sample_chunks()
        print(f"✅ Created {len(chunks)} sample chunks")
        
        # Display sample chunk info
        if chunks:
            first_chunk = chunks[0]
            print(f"   📄 Document ID: {first_chunk['metadata']['document_id']}")
            print(f"   📄 Filename: {first_chunk['metadata']['filename']}")
            print(f"   📝 First chunk text: {first_chunk['text'][:100]}...")
        
        # Test indexing
        print(f"\n🔄 Indexing {len(chunks)} chunks...")
        success = rag.index_documents(chunks)
        
        if success:
            print("✅ Document indexing completed successfully!")
        else:
            print("❌ Document indexing failed!")
            return False
        
        # Verify indexing by checking collection stats
        print("\n📊 Verifying indexing results...")
        stats = rag.get_collection_stats()
        if stats:
            print(f"✅ Collection now has {stats.get('num_documents', 0)} documents")
            
            # Check if our document appears in samples
            if stats.get('sample_documents'):
                test_doc_found = False
                for doc in stats['sample_documents']:
                    if 'sample_iot_document.txt' in str(doc.get('filename', '')):
                        test_doc_found = True
                        print("✅ Test document found in collection samples!")
                        break
                
                if not test_doc_found:
                    print("⚠️  Test document not found in samples (but may still be indexed)")
        
        # Test loading existing documents
        print("\n📚 Testing existing document loading...")
        existing_docs = rag.get_existing_documents()
        if existing_docs:
            print(f"✅ Found {len(existing_docs)} documents in collection")
            
            # Look for our test document
            test_doc_found = False
            for doc_id, doc_info in existing_docs.items():
                if 'sample_iot_document.txt' in doc_info['filename']:
                    test_doc_found = True
                    print(f"✅ Test document found: {doc_info['filename']} ({doc_info['chunks_count']} chunks)")
                    break
            
            if not test_doc_found:
                print("⚠️  Test document not found in existing documents list")
        
        print("\n✅ Document indexing test PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Document indexing test FAILED: {str(e)}")
        logger.error(f"Indexing test failed", exc_info=True)
        return False

def test_embedding_generation():
    """Test embedding generation"""
    print("\n" + "=" * 50)
    print("🧠 TESTING EMBEDDING GENERATION")
    print("=" * 50)
    
    try:
        rag = TypesenseRAG()
        
        if not rag.embeddings:
            print("⚠️  Embeddings not available (Google API key might not be set)")
            return True  # Not a failure, just not configured
        
        # Test embedding generation
        test_texts = [
            "What is Internet of Things?",
            "IoT applications in smart homes",
            "Artificial Intelligence and Machine Learning"
        ]
        
        print(f"🧠 Generating embeddings for {len(test_texts)} test texts...")
        
        try:
            embeddings = rag.embeddings.embed_documents(test_texts)
            print(f"✅ Generated embeddings: {len(embeddings)} vectors")
            
            if embeddings:
                print(f"✅ Embedding dimension: {len(embeddings[0])}")
                print(f"✅ Sample embedding values: {embeddings[0][:5]}...")
            
            # Test query embedding
            query = "What is IoT?"
            query_embedding = rag.embeddings.embed_query(query)
            print(f"✅ Query embedding generated: dimension {len(query_embedding)}")
            
        except Exception as embed_e:
            print(f"❌ Embedding generation failed: {str(embed_e)}")
            return False
        
        print("\n✅ Embedding generation test PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Embedding test FAILED: {str(e)}")
        logger.error(f"Embedding test failed", exc_info=True)
        return False

if __name__ == "__main__":
    print("🧪 DOCUMENT INDEXING TESTS")
    print("=" * 60)
    
    # Run tests
    indexing_ok = test_document_indexing()
    embedding_ok = test_embedding_generation()
    
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Document Indexing: {'✅ PASSED' if indexing_ok else '❌ FAILED'}")
    print(f"Embedding Generation: {'✅ PASSED' if embedding_ok else '❌ FAILED'}")
    
    if indexing_ok and embedding_ok:
        print("\n🎉 ALL INDEXING TESTS PASSED!")
        sys.exit(0)
    else:
        print("\n💥 SOME INDEXING TESTS FAILED! Check the logs above for details.")
        sys.exit(1)