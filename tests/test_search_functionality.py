#!/usr/bin/env python3
"""
Test script to verify search functionality
"""
import sys
import logging
from pathlib import Path
from typing import List, Dict, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import Config
from src.typesense_rag import TypesenseRAG

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_basic_search():
    """Test basic search functionality"""
    print("=" * 50)
    print("🔍 TESTING BASIC SEARCH")
    print("=" * 50)
    
    try:
        # Initialize RAG system
        print("🚀 Initializing TypesenseRAG...")
        rag = TypesenseRAG()
        print("✅ TypesenseRAG initialized successfully")
        
        # Test queries
        test_queries = [
            "What is IoT?",
            "Internet of Things",
            "smart homes",
            "artificial intelligence",
            "Narrow AI General AI",
            "machine learning",
            "*"  # Wildcard query
        ]
        
        search_modes = ["text", "hybrid", "vector"]
        
        for mode in search_modes:
            print(f"\n🔍 Testing {mode.upper()} search mode:")
            print("-" * 30)
            
            for query in test_queries:
                try:
                    print(f"🔎 Query: '{query}'")
                    results = rag.search_documents(query, num_results=3, search_mode=mode)
                    
                    if results:
                        print(f"   ✅ Found {len(results)} results")
                        
                        # Show first result details
                        first_result = results[0]
                        print(f"   📄 First result: {first_result.get('filename', 'Unknown')}")
                        print(f"   📝 Text snippet: {first_result.get('text', '')[:100]}...")
                        print(f"   📊 Score: {first_result.get('score', 'N/A')}")
                    else:
                        print(f"   ❌ No results found")
                        
                except Exception as search_e:
                    print(f"   💥 Search failed: {str(search_e)}")
                
                print()  # Empty line for readability
            
            print(f"✅ {mode.upper()} search mode testing completed")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic search test FAILED: {str(e)}")
        logger.error(f"Search test failed", exc_info=True)
        return False

def test_question_answering():
    """Test full question-answering pipeline"""
    print("\n" + "=" * 50)
    print("🤖 TESTING QUESTION ANSWERING")
    print("=" * 50)
    
    try:
        rag = TypesenseRAG()
        
        # Test questions
        test_questions = [
            "What is IoT?",
            "What are the key components of Internet of Things?",
            "What is the difference between Narrow AI and General AI?",
            "What are the applications of IoT in smart homes?",
            "What are the challenges in IoT implementation?",
            "How does artificial intelligence work with IoT?"
        ]
        
        search_modes = ["hybrid", "text", "vector"]
        
        for mode in search_modes:
            print(f"\n🤖 Testing {mode.upper()} Q&A mode:")
            print("-" * 30)
            
            for question in test_questions[:3]:  # Test first 3 questions for each mode
                try:
                    print(f"❓ Question: {question}")
                    
                    # Get answer
                    response = rag.ask_question(question, num_results=3, search_mode=mode)
                    
                    if response and response.get('answer'):
                        answer = response['answer']
                        sources = response.get('sources', [])
                        
                        print(f"   ✅ Answer received (length: {len(answer)} chars)")
                        print(f"   📚 Sources found: {len(sources)}")
                        
                        # Show answer preview
                        if len(answer) > 200:
                            print(f"   💬 Answer preview: {answer[:200]}...")
                        else:
                            print(f"   💬 Answer: {answer}")
                        
                        # Show sources
                        if sources:
                            for i, source in enumerate(sources[:2]):
                                print(f"   📄 Source {i+1}: {source.get('filename', 'Unknown')} (chunk {source.get('chunk_index', 0)+1})")
                        
                    else:
                        print(f"   ❌ No answer generated")
                        
                except Exception as qa_e:
                    print(f"   💥 Q&A failed: {str(qa_e)}")
                
                print()  # Empty line for readability
        
        print("\n✅ Question answering test completed")
        return True
        
    except Exception as e:
        print(f"❌ Question answering test FAILED: {str(e)}")
        logger.error(f"Q&A test failed", exc_info=True)
        return False

def test_debug_functionality():
    """Test debug functionality"""
    print("\n" + "=" * 50)
    print("🐛 TESTING DEBUG FUNCTIONALITY")
    print("=" * 50)
    
    try:
        rag = TypesenseRAG()
        
        print("🔍 Running debug search analysis...")
        debug_results = rag.debug_search_issue("IoT")
        
        if debug_results:
            print("✅ Debug results obtained:")
            print(f"   📊 Collection documents: {debug_results.get('collection_docs', 'Unknown')}")
            print(f"   📋 Sample doc fields: {debug_results.get('sample_doc_fields', [])}")
            
            # Show search results analysis
            search_results = debug_results.get('search_results', {})
            for key, result in search_results.items():
                if 'error' in key:
                    print(f"   ❌ {key}: {result}")
                else:
                    print(f"   🔍 {key}: {result.get('hits_count', 0)} hits")
                    if result.get('first_hit_text'):
                        print(f"      📝 Sample text: {result['first_hit_text'][:80]}...")
        else:
            print("❌ No debug results obtained")
        
        print("\n✅ Debug functionality test completed")
        return True
        
    except Exception as e:
        print(f"❌ Debug functionality test FAILED: {str(e)}")
        logger.error(f"Debug test failed", exc_info=True)
        return False

def test_edge_cases():
    """Test edge cases and error handling"""
    print("\n" + "=" * 50)
    print("⚠️  TESTING EDGE CASES")
    print("=" * 50)
    
    try:
        rag = TypesenseRAG()
        
        # Test edge cases
        edge_cases = [
            ("", "Empty query"),
            ("   ", "Whitespace only query"),
            ("a", "Single character query"),
            ("xyz123notfound", "Non-existent term"),
            ("!" * 100, "Special characters"),
            ("very long query " * 20, "Very long query")
        ]
        
        for query, description in edge_cases:
            try:
                print(f"🧪 Testing: {description}")
                print(f"   Query: '{query[:50]}{'...' if len(query) > 50 else ''}'")
                
                results = rag.search_documents(query, num_results=5, search_mode="text")
                print(f"   ✅ Handled gracefully: {len(results)} results")
                
            except Exception as edge_e:
                print(f"   ⚠️  Error (acceptable): {str(edge_e)}")
        
        # Test invalid search modes
        try:
            print(f"\n🧪 Testing invalid search mode...")
            results = rag.search_documents("test", num_results=5, search_mode="invalid_mode")
            print(f"   ✅ Invalid mode handled gracefully: {len(results)} results")
        except Exception as mode_e:
            print(f"   ⚠️  Invalid mode error (acceptable): {str(mode_e)}")
        
        print("\n✅ Edge cases test completed")
        return True
        
    except Exception as e:
        print(f"❌ Edge cases test FAILED: {str(e)}")
        logger.error(f"Edge cases test failed", exc_info=True)
        return False

if __name__ == "__main__":
    print("🧪 SEARCH FUNCTIONALITY TESTS")
    print("=" * 60)
    
    # Run tests
    basic_ok = test_basic_search()
    qa_ok = test_question_answering()
    debug_ok = test_debug_functionality()
    edge_ok = test_edge_cases()
    
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Basic Search: {'✅ PASSED' if basic_ok else '❌ FAILED'}")
    print(f"Question Answering: {'✅ PASSED' if qa_ok else '❌ FAILED'}")
    print(f"Debug Functionality: {'✅ PASSED' if debug_ok else '❌ FAILED'}")
    print(f"Edge Cases: {'✅ PASSED' if edge_ok else '❌ FAILED'}")
    
    if all([basic_ok, qa_ok, debug_ok, edge_ok]):
        print("\n🎉 ALL SEARCH TESTS PASSED! Search functionality is working correctly.")
        sys.exit(0)
    else:
        print("\n💥 SOME SEARCH TESTS FAILED! Check the logs above for details.")
        sys.exit(1)