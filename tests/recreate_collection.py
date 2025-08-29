#!/usr/bin/env python3
"""
Script to recreate Typesense collection with proper schema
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

def recreate_collection():
    """Recreate collection with proper schema"""
    print("=" * 60)
    print("🔄 RECREATING TYPESENSE COLLECTION")
    print("=" * 60)
    
    try:
        # Initialize RAG system
        print("🚀 Initializing TypesenseRAG...")
        rag = TypesenseRAG()
        
        # Delete existing collection
        print(f"🗑️ Deleting existing collection '{Config.TYPESENSE_COLLECTION_NAME}'...")
        try:
            rag.client.collections[Config.TYPESENSE_COLLECTION_NAME].delete()
            print("✅ Collection deleted successfully")
        except Exception as e:
            print(f"⚠️  Collection deletion failed (might not exist): {str(e)}")
        
        # Create new collection with proper schema
        print("🆕 Creating new collection with proper schema...")
        print(f"   📋 Schema: {len(rag.collection_schema['fields'])} fields")
        print(f"   📐 Embedding dimensions: 3072")
        
        rag.client.collections.create(rag.collection_schema)
        print("✅ Collection created successfully!")
        
        # Verify collection
        collection = rag.client.collections[Config.TYPESENSE_COLLECTION_NAME].retrieve()
        print(f"✅ Collection verified: {collection['name']}")
        print(f"✅ Fields: {len(collection['fields'])}")
        
        # Check embedding field
        embedding_field = next((f for f in collection['fields'] if f['name'] == 'embedding'), None)
        if embedding_field:
            print(f"✅ Embedding field: type={embedding_field['type']}, num_dim={embedding_field.get('num_dim', 'NOT SET')}")
        else:
            print("❌ Embedding field not found!")
            return False
        
        print("\n🎉 Collection recreated successfully! You can now index documents.")
        return True
        
    except Exception as e:
        print(f"❌ Failed to recreate collection: {str(e)}")
        return False

if __name__ == "__main__":
    success = recreate_collection()
    sys.exit(0 if success else 1)