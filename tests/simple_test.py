#!/usr/bin/env python3
"""
Simple test to isolate hybrid search issue
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    from src.typesense_rag import TypesenseRAG
    
    # Single test
    rag = TypesenseRAG()
    query = "transfer learning"
    
    print(f"Testing hybrid search with: '{query}'")
    results = rag.search_documents(query, num_results=3, search_mode="hybrid")
    print(f"Results: {len(results) if results else 0}")
    
    print("Done.")

if __name__ == "__main__":
    main()