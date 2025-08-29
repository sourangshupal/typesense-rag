#!/usr/bin/env python3
"""
Debug hybrid search with specific failing queries
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    print("🔍 DEBUGGING HYBRID SEARCH FAILURES")
    print("=" * 60)
    
    try:
        from src.config import Config
        from src.typesense_rag import TypesenseRAG
        
        # Initialize RAG system
        print("🚀 Initializing RAG system...")
        rag = TypesenseRAG()
        
        # Check collection status
        stats = rag.get_collection_stats()
        print(f"📊 Collection status: {stats.get('num_documents', 0)} documents")
        
        if stats.get('num_documents', 0) == 0:
            print("❌ No documents in collection. Please upload PDFs first.")
            return
        
        # Test the specific queries that are failing in the UI
        failing_queries = [
            "Why was transfer learning chosen in this study?",
            "Which EfficientNet model performed best?"
        ]
        
        for query in failing_queries:
            print(f"\n" + "="*60)
            print(f"🔍 Testing Failing Query: '{query}'")
            print("="*60)
            
            # Test vector search first to ensure embeddings work
            print("\n📝 VECTOR SEARCH TEST:")
            try:
                vector_results = rag.search_documents(query, num_results=3, search_mode="vector")
                if vector_results:
                    print(f"✅ Vector search: Found {len(vector_results)} results")
                    for i, result in enumerate(vector_results[:2], 1):
                        score = result.get('score', 'N/A')
                        filename = result.get('filename', 'N/A')
                        text_preview = result.get('text', '')[:100] + "..."
                        print(f"   {i}. {filename} (score: {score})")
                        print(f"      Text: {text_preview}")
                else:
                    print("❌ Vector search: No results")
            except Exception as e:
                print(f"❌ Vector search error: {str(e)}")
            
            # Test hybrid search
            print("\n📝 HYBRID SEARCH TEST:")
            try:
                hybrid_results = rag.search_documents(query, num_results=3, search_mode="hybrid")
                if hybrid_results:
                    print(f"✅ Hybrid search: Found {len(hybrid_results)} results")
                    for i, result in enumerate(hybrid_results[:2], 1):
                        score = result.get('score', 'N/A')
                        filename = result.get('filename', 'N/A')
                        text_preview = result.get('text', '')[:100] + "..."
                        print(f"   {i}. {filename} (score: {score})")
                        print(f"      Text: {text_preview}")
                else:
                    print("❌ Hybrid search: No results")
            except Exception as e:
                print(f"❌ Hybrid search error: {str(e)}")
        
        print(f"\n" + "="*60)
        print("✅ HYBRID SEARCH DEBUG COMPLETE")
        print("="*60)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()