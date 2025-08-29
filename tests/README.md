# Test Suite for PDF RAG Assistant

This test suite provides comprehensive testing for the PDF RAG Assistant to ensure all components are working correctly.

## Test Files

### 1. `test_typesense_connection.py`
- **Purpose**: Verify Typesense connection and basic operations
- **Tests**:
  - Connection to Typesense server
  - Collection access and schema validation
  - Basic document retrieval operations
  - Configuration validation

### 2. `test_document_indexing.py`
- **Purpose**: Test document indexing functionality
- **Tests**:
  - Document chunk creation
  - Embedding generation (if Google API key is set)
  - Document indexing in Typesense
  - Collection statistics after indexing
  - Document retrieval from collection

### 3. `test_search_functionality.py`
- **Purpose**: Test all search modes and question-answering
- **Tests**:
  - Text search functionality
  - Vector search (if embeddings available)
  - Hybrid search functionality
  - Full question-answering pipeline
  - Debug functionality
  - Edge cases and error handling

### 4. `run_all_tests.py`
- **Purpose**: Master test runner that executes all tests
- **Features**:
  - Runs tests in proper order
  - Provides comprehensive summary
  - Returns appropriate exit codes

### 5. Additional Test Files
- **`test_all_search_modes.py`**: Comprehensive test of all three search modes (text, vector, hybrid)
- **`test_ask_question.py`**: Test the end-to-end question answering functionality
- **`test_hybrid_debug.py`**: Debug specific hybrid search issues
- **`test_ui_query.py`**: Test specific UI queries that were failing
- **`simple_test.py`**: Simple isolated test for quick verification
- **`recreate_collection.py`**: Utility to recreate Typesense collection with proper schema

## Sample Data

### `sample_data/sample_text.txt`
Contains sample content about:
- Internet of Things (IoT) overview
- IoT applications and benefits
- AI integration with IoT
- Narrow AI vs General AI concepts
- Future trends in IoT

## How to Run Tests

### Prerequisites
1. **Activate Virtual Environment**:
   ```bash
   source .venv/bin/activate
   ```

2. **Ensure Typesense is Running**:
   ```bash
   docker ps  # Should show typesense container running
   ```

3. **Set Environment Variables**:
   - Create `.env` file with required API keys
   - Or export them in your shell:
     ```bash
     export GOOGLE_API_KEY="your_google_api_key"
     export TYPESENSE_API_KEY="xyz"  # or your custom key
     ```

### Running Individual Tests

```bash
# Test Typesense connection
python tests/test_typesense_connection.py

# Test document indexing
python tests/test_document_indexing.py

# Test search functionality
python tests/test_search_functionality.py
```

### Running All Tests

```bash
# Run complete test suite
python tests/run_all_tests.py
```

## Expected Output

### Successful Run
- All tests show ✅ PASSED status
- Sample documents are indexed successfully
- Search queries return relevant results
- Q&A pipeline generates appropriate answers

### Common Issues and Solutions

#### 1. Connection Errors
- **Error**: Cannot connect to Typesense
- **Solution**: Ensure Typesense Docker container is running
  ```bash
  docker run -d -p 8108:8108 -v/tmp/data:/data typesense/typesense:27.1 \
    --data-dir /data --api-key=xyz --enable-cors
  ```

#### 2. Google API Errors
- **Error**: Google API key not found or invalid
- **Solution**: Set GOOGLE_API_KEY in .env file or environment

#### 3. No Search Results
- **Error**: Search returns 0 results despite indexing
- **Solution**: 
  - Check collection schema compatibility
  - Verify documents are actually indexed
  - Use debug functionality to investigate

#### 4. Embedding Errors
- **Error**: Embedding generation fails
- **Solution**: 
  - Verify Google API key is valid
  - Check internet connectivity
  - Ensure correct model names are used

## Interpreting Results

### Test Status Meanings
- **✅ PASSED**: Test completed successfully
- **❌ FAILED**: Test failed with errors
- **⚠️ WARNING**: Non-critical issue detected
- **💥 ERROR**: Unexpected exception occurred

### Performance Indicators
- **Document Count**: Should match indexed documents
- **Search Results**: Should return relevant matches
- **Response Times**: Should be reasonable (< 5 seconds)
- **Embedding Dimensions**: Should match model specs (3072 for gemini-embedding-001)

## Debugging Tips

1. **Enable Verbose Logging**:
   - Tests use INFO level logging by default
   - Check terminal output for detailed information

2. **Check Individual Components**:
   - Run tests individually to isolate issues
   - Use the debug functionality in search tests

3. **Verify Configuration**:
   - Ensure all required environment variables are set
   - Check Typesense server accessibility
   - Validate API key permissions

4. **Monitor Resources**:
   - Check Docker container status
   - Monitor memory usage during large indexing operations
   - Ensure sufficient disk space for Typesense data

## Test Data Cleanup

The tests create sample documents with timestamp-based IDs. To clean up:

```python
# In Python shell or script
from src.typesense_rag import TypesenseRAG
rag = TypesenseRAG()
rag.clear_collection()  # Removes all test data
```

## Integration with CI/CD

These tests can be integrated into CI/CD pipelines:

```bash
#!/bin/bash
# CI test script
source .venv/bin/activate
python tests/run_all_tests.py
exit_code=$?
exit $exit_code
```