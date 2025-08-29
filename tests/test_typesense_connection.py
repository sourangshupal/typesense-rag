#!/usr/bin/env python3
"""
Test script to verify Typesense connection and basic functionality
"""
import sys
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import Config
from src.typesense_rag import TypesenseRAG

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_typesense_connection():
    """Test basic Typesense connection"""
    print("=" * 50)
    print("🔍 TESTING TYPESENSE CONNECTION")
    print("=" * 50)
    
    try:
        # Initialize config
        print(f"📊 Typesense Host: {Config.TYPESENSE_HOST}:{Config.TYPESENSE_PORT}")
        print(f"📊 Collection Name: {Config.TYPESENSE_COLLECTION_NAME}")
        print(f"📊 Google API Key: {'✅ Set' if Config.GOOGLE_API_KEY else '❌ Not Set'}")
        
        # Initialize RAG system
        print("\n🚀 Initializing TypesenseRAG...")
        rag = TypesenseRAG()
        print("✅ TypesenseRAG initialized successfully")
        
        # Test collection stats
        print("\n📊 Getting collection stats...")
        stats = rag.get_collection_stats()
        if stats:
            print(f"✅ Collection: {stats.get('name', 'Unknown')}")
            print(f"✅ Documents: {stats.get('num_documents', 0)}")
            print(f"✅ Created: {stats.get('created_at', 'Unknown')}")
            
            if stats.get('sample_documents'):
                print(f"✅ Sample documents available: {len(stats['sample_documents'])}")
                for i, doc in enumerate(stats['sample_documents'][:2]):
                    print(f"   📄 Sample {i+1}: {doc.get('filename', 'Unknown')}")
                    print(f"      🆔 ID: {doc.get('id', 'Unknown')}")
                    print(f"      📝 Text: {doc.get('text_preview', 'No text')[:100]}...")
            else:
                print("⚠️  No sample documents found")
        else:
            print("❌ Failed to get collection stats")
            return False
        
        # Test existing documents loading
        print("\n📚 Loading existing documents...")
        existing_docs = rag.get_existing_documents()
        if existing_docs:
            print(f"✅ Found {len(existing_docs)} existing documents:")
            for doc_id, doc_info in list(existing_docs.items())[:3]:
                print(f"   📄 {doc_info['filename']} ({doc_info['chunks_count']} chunks)")
        else:
            print("⚠️  No existing documents found")
        
        print("\n✅ Typesense connection test PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Typesense connection test FAILED: {str(e)}")
        logger.error(f"Connection test failed", exc_info=True)
        return False

def test_collection_operations():
    """Test basic collection operations"""
    print("\n" + "=" * 50)
    print("🔧 TESTING COLLECTION OPERATIONS")
    print("=" * 50)
    
    try:
        rag = TypesenseRAG()
        
        # Test direct Typesense client operations
        print("\n🔍 Testing direct collection access...")
        collection_name = Config.TYPESENSE_COLLECTION_NAME
        
        # Try to retrieve collection
        collection_info = rag.client.collections[collection_name].retrieve()
        print(f"✅ Collection retrieved: {collection_info['name']}")
        print(f"✅ Schema fields: {len(collection_info.get('fields', []))} fields")
        
        # List all field names
        field_names = [field['name'] for field in collection_info.get('fields', [])]
        print(f"✅ Field names: {', '.join(field_names)}")
        
        # Test basic search operation
        print(f"\n🔍 Testing basic wildcard search...")
        basic_search = rag.client.collections[collection_name].documents.search({
            'q': '*',
            'per_page': 5
        })
        
        hits = basic_search.get('hits', [])
        print(f"✅ Basic search returned {len(hits)} hits")
        
        if hits:
            first_doc = hits[0]['document']
            print(f"✅ First document fields: {list(first_doc.keys())}")
            
            # Check if required fields exist
            required_fields = ['text', 'filename', 'document_id']
            for field in required_fields:
                if field in first_doc:
                    print(f"   ✅ {field}: Present")
                    if field == 'text':
                        print(f"      📝 Text sample: {first_doc[field][:100]}...")
                else:
                    print(f"   ❌ {field}: Missing")
        
        print("\n✅ Collection operations test PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Collection operations test FAILED: {str(e)}")
        logger.error(f"Collection operations test failed", exc_info=True)
        return False

if __name__ == "__main__":
    print("🧪 TYPESENSE CONNECTION TESTS")
    print("=" * 60)
    
    # Run tests
    connection_ok = test_typesense_connection()
    operations_ok = test_collection_operations()
    
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Connection Test: {'✅ PASSED' if connection_ok else '❌ FAILED'}")
    print(f"Operations Test: {'✅ PASSED' if operations_ok else '❌ FAILED'}")
    
    if connection_ok and operations_ok:
        print("\n🎉 ALL TESTS PASSED! Typesense is working correctly.")
        sys.exit(0)
    else:
        print("\n💥 SOME TESTS FAILED! Check the logs above for details.")
        sys.exit(1)