#!/usr/bin/env python3
"""
Test all three search modes: text, vector, and hybrid
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    print("🔍 TESTING ALL SEARCH MODES")
    print("=" * 60)
    
    try:
        from src.config import Config
        from src.typesense_rag import TypesenseRAG
        
        # Check configuration
        print("📋 Configuration:")
        print(f"   Model: {Config.EMBEDDING_MODEL}")
        print(f"   Dimensions: {Config.EMBEDDING_DIMENSIONS}")
        print(f"   Collection: {Config.TYPESENSE_COLLECTION_NAME}")
        print(f"   API Key: {'✅ Set' if Config.GOOGLE_API_KEY else '❌ Missing'}")
        
        if not Config.GOOGLE_API_KEY:
            print("\n❌ Please set GOOGLE_API_KEY in your .env file")
            return
        
        # Initialize RAG system
        print("\n🚀 Initializing RAG system...")
        rag = TypesenseRAG()
        
        # Check collection status
        stats = rag.get_collection_stats()
        print(f"📊 Collection status: {stats.get('num_documents', 0)} documents")
        
        if stats.get('num_documents', 0) == 0:
            print("❌ No documents in collection. Please upload PDFs first.")
            return
        
        # Test queries
        test_queries = [
            "What preprocessing steps were applied to MRI images?",
            "IoT devices and sensors",
            "transfer learning"
        ]
        
        search_modes = ["text", "vector", "hybrid"]
        
        for query in test_queries:
            print(f"\n" + "="*60)
            print(f"🔍 Testing Query: '{query}'")
            print("="*60)
            
            for mode in search_modes:
                print(f"\n📝 {mode.upper()} SEARCH:")
                print("-" * 30)
                
                try:
                    results = rag.search_documents(query, num_results=3, search_mode=mode)
                    
                    if results:
                        print(f"✅ SUCCESS: Found {len(results)} results")
                        for i, result in enumerate(results[:2], 1):
                            score = result.get('score', 'N/A')
                            filename = result.get('filename', 'N/A')
                            text_preview = result.get('text', '')[:100] + "..."
                            print(f"   {i}. {filename} (score: {score})")
                            print(f"      Text: {text_preview}")
                    else:
                        print("❌ FAILED: No results returned")
                        
                except Exception as e:
                    print(f"❌ ERROR: {str(e)}")
            
            print("\n" + "-"*60)
        
        # Summary test - ask question and get answer
        print(f"\n" + "="*60)
        print("🤖 TESTING END-TO-END QUESTION ANSWERING")
        print("="*60)
        
        test_question = "What are the main characteristics of IoT?"
        
        for mode in search_modes:
            print(f"\n🔍 Testing {mode} mode with ask_question():")
            try:
                response = rag.ask_question(test_question, search_mode=mode)
                
                answer = response.get('answer', '')
                sources = response.get('sources', [])
                
                if "couldn't find any relevant information" in answer.lower():
                    print(f"❌ {mode.upper()}: No relevant information found")
                else:
                    print(f"✅ {mode.upper()}: Generated answer ({len(answer)} chars)")
                    print(f"   Sources: {len(sources)}")
                    print(f"   Answer preview: {answer[:150]}...")
                    
            except Exception as e:
                print(f"❌ {mode.upper()}: Error - {str(e)}")
        
        print(f"\n" + "="*60)
        print("✅ SEARCH MODE TESTING COMPLETE")
        print("="*60)
        
    except ImportError as e:
        print(f"❌ Import error: {str(e)}")
        print("Please make sure you're in the virtual environment:")
        print("source .venv/bin/activate")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()