#!/usr/bin/env python3
"""
Master test runner to execute all tests
"""
import sys
import os
import subprocess
from pathlib import Path

def run_test_script(script_path: Path) -> bool:
    """Run a test script and return success status"""
    try:
        print(f"🚀 Running {script_path.name}...")
        print("=" * 80)
        
        result = subprocess.run([sys.executable, str(script_path)], 
                              capture_output=False, 
                              text=True)
        
        print("=" * 80)
        if result.returncode == 0:
            print(f"✅ {script_path.name} PASSED\n")
            return True
        else:
            print(f"❌ {script_path.name} FAILED (exit code: {result.returncode})\n")
            return False
            
    except Exception as e:
        print(f"💥 Error running {script_path.name}: {str(e)}\n")
        return False

def main():
    print("🧪 TYPESENSE RAG TEST SUITE")
    print("=" * 80)
    print("Running comprehensive tests for the PDF RAG Assistant")
    print("=" * 80)
    
    # Get tests directory
    tests_dir = Path(__file__).parent
    
    # Define test scripts in execution order
    test_scripts = [
        "test_typesense_connection.py",
        "test_document_indexing.py", 
        "test_search_functionality.py"
    ]
    
    # Check if all test files exist
    missing_files = []
    for script_name in test_scripts:
        script_path = tests_dir / script_name
        if not script_path.exists():
            missing_files.append(script_name)
    
    if missing_files:
        print(f"❌ Missing test files: {', '.join(missing_files)}")
        return False
    
    # Run all tests
    results = []
    for script_name in test_scripts:
        script_path = tests_dir / script_name
        success = run_test_script(script_path)
        results.append((script_name, success))
    
    # Print final summary
    print("=" * 80)
    print("📊 FINAL TEST SUMMARY")
    print("=" * 80)
    
    passed = 0
    failed = 0
    
    for script_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{script_name:30} {status}")
        
        if success:
            passed += 1
        else:
            failed += 1
    
    print("=" * 80)
    print(f"Total Tests: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! Your PDF RAG Assistant is working perfectly!")
        print("\n✅ You can now run the Streamlit application with confidence:")
        print("   python run_app.py")
        return True
    else:
        print(f"\n💥 {failed} TEST(S) FAILED! Please check the output above for details.")
        print("\n🔧 Recommended next steps:")
        print("1. Check Typesense server is running (docker ps)")
        print("2. Verify your .env file has correct API keys")
        print("3. Check network connectivity to Typesense")
        print("4. Review the error logs for specific issues")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)