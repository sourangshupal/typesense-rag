#!/usr/bin/env python3
"""
Test ask_question method directly with hybrid search
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    print("🔍 TESTING ASK_QUESTION WITH HYBRID SEARCH")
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
        
        # Test ask_question with hybrid search
        test_questions = [
            "Why was transfer learning chosen in this study?",
            "Which EfficientNet model performed best?",
            "What are the main characteristics of IoT?"
        ]
        
        for question in test_questions:
            print(f"\n" + "="*60)
            print(f"❓ Question: '{question}'")
            print("="*60)
            
            try:
                response = rag.ask_question(question, search_mode="hybrid")
                
                answer = response.get('answer', '')
                sources = response.get('sources', [])
                
                print(f"✅ Answer generated: {len(answer)} characters")
                print(f"📚 Sources found: {len(sources)}")
                print(f"📝 Answer preview: {answer[:200]}...")
                
                if sources:
                    print(f"📄 Source files:")
                    for i, source in enumerate(sources[:3], 1):
                        filename = source.get('filename', 'Unknown')
                        chunk = source.get('chunk_index', '?')
                        print(f"   {i}. {filename} (chunk {chunk})")
                
            except Exception as e:
                print(f"❌ Error in ask_question: {str(e)}")
                import traceback
                traceback.print_exc()
        
        print(f"\n" + "="*60)
        print("✅ ASK_QUESTION TESTING COMPLETE")
        print("="*60)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()