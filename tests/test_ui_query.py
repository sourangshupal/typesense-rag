#!/usr/bin/env python3
"""
Test the specific query that was failing in the UI
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    from src.typesense_rag import TypesenseRAG
    
    rag = TypesenseRAG()
    
    # Test the exact query from the UI logs
    query = "Which EfficientNet model performed best?"
    print(f"Testing UI query: '{query}'")
    
    # Test hybrid search
    print("\n🔍 HYBRID SEARCH:")
    try:
        results = rag.search_documents(query, num_results=3, search_mode="hybrid")
        print(f"✅ Found {len(results) if results else 0} results")
        if results:
            for i, result in enumerate(results[:2], 1):
                score = result.get('score', 'N/A')
                filename = result.get('filename', 'N/A')
                text_preview = result.get('text', '')[:100] + "..."
                print(f"   {i}. {filename} (score: {score})")
                print(f"      Text: {text_preview}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    # Test ask_question with hybrid mode
    print(f"\n🤖 ASK_QUESTION WITH HYBRID:")
    try:
        response = rag.ask_question(query, search_mode="hybrid")
        answer = response.get('answer', '')
        sources = response.get('sources', [])
        print(f"✅ Answer: {len(answer)} chars, {len(sources)} sources")
        print(f"📝 Answer preview: {answer[:200]}...")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()