import logging
import sys
import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional
import typesense
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain.schema import Document

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import Config

# Fix asyncio event loop issue for Streamlit
def get_or_create_eventloop():
    try:
        return asyncio.get_event_loop()
    except RuntimeError as ex:
        if "There is no current event loop in thread" in str(ex):
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return asyncio.get_event_loop()

logger = logging.getLogger(__name__)

class TypesenseRAG:
    def __init__(self):
        self.config = Config()
        
        # Fix asyncio event loop for Streamlit
        get_or_create_eventloop()
        
        # Initialize Typesense client (synchronous)
        self.client = typesense.Client({
            'nodes': [{
                'host': self.config.TYPESENSE_HOST,
                'port': str(self.config.TYPESENSE_PORT),
                'protocol': self.config.TYPESENSE_PROTOCOL,
            }],
            'api_key': self.config.TYPESENSE_API_KEY,
            'connection_timeout_seconds': 10
        })
        
        # Initialize components safely
        self.embeddings = None
        self.llm = None
        self.vector_store = None
        
        # Initialize AI components with proper error handling
        self._initialize_ai_components()
        
        # Collection schema
        self.collection_schema = {
            'name': self.config.TYPESENSE_COLLECTION_NAME,
            'fields': [
                {'name': 'id', 'type': 'string'},
                {'name': 'text', 'type': 'string'},
                {'name': 'filename', 'type': 'string', 'facet': True},
                {'name': 'document_id', 'type': 'string', 'facet': True},
                {'name': 'chunk_index', 'type': 'int32', 'facet': True},
                {'name': 'chunk_size', 'type': 'int32'},
                {'name': 'total_chunks', 'type': 'int32'},
                {'name': 'processed_at', 'type': 'string'},
                {'name': 'file_size', 'type': 'int64'},
                {'name': 'total_pages', 'type': 'int32'},
                {'name': 'embedding', 'type': 'float[]', 'num_dim': self.config.EMBEDDING_DIMENSIONS}
            ]
        }
        
        # Setup collection after AI components
        self._setup_collection()
    
    def _initialize_ai_components(self):
        """Initialize AI components with proper asyncio handling"""
        try:
            logger.info("Initializing Google Gemini components...")
            
            # Initialize embeddings with error handling
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model=self.config.EMBEDDING_MODEL,
                google_api_key=self.config.GOOGLE_API_KEY
            )
            logger.info("Embeddings initialized successfully")
            
            # Initialize LLM with error handling
            self.llm = ChatGoogleGenerativeAI(
                model=self.config.LLM_MODEL,
                google_api_key=self.config.GOOGLE_API_KEY,
                temperature=self.config.TEMPERATURE,
                max_tokens=self.config.MAX_TOKENS
            )
            logger.info("LLM initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing AI components: {str(e)}")
            # Create fallback components for basic functionality
            self.embeddings = None
            self.llm = None
            raise
    
    def _setup_collection(self):
        try:
            # Check if collection exists
            try:
                collection = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].retrieve()
                logger.info(f"Collection '{self.config.TYPESENSE_COLLECTION_NAME}' already exists")
            except typesense.exceptions.ObjectNotFound:
                # Create collection
                logger.info(f"Creating collection '{self.config.TYPESENSE_COLLECTION_NAME}'")
                self.client.collections.create(self.collection_schema)
                logger.info("Collection created successfully")
            
            # Skip LangChain vector store wrapper for now - use direct Typesense
            logger.info("Using direct Typesense client (skipping LangChain wrapper)")
            
        except Exception as e:
            logger.error(f"Error setting up collection: {str(e)}")
            raise
    
    def _initialize_vector_store(self):
        try:
            # Initialize Typesense vector store with the existing client
            self.vector_store = Typesense(
                typesense_client=self.client,
                embedding=self.embeddings,
                typesense_collection_name=self.config.TYPESENSE_COLLECTION_NAME,
                text_key="text"
            )
            logger.info("Vector store initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing vector store: {str(e)}")
            # For now, we'll continue without the vector store for direct Typesense operations
            self.vector_store = None
            logger.warning("Continuing without LangChain vector store wrapper")
    
    def index_documents(self, chunks: List[Dict[str, Any]]) -> bool:
        try:
            logger.info(f"Indexing {len(chunks)} document chunks")
            
            documents = []
            
            # Generate embeddings for chunks if embeddings are available
            if self.embeddings:
                logger.info("Generating embeddings for chunks...")
                texts = [chunk['text'] for chunk in chunks]
                try:
                    embeddings = self.embeddings.embed_documents(texts)
                    logger.info(f"Generated embeddings for {len(texts)} chunks")
                except Exception as e:
                    logger.error(f"Error generating embeddings: {str(e)}")
                    embeddings = None
            else:
                embeddings = None
            
            for i, chunk in enumerate(chunks):
                # Prepare document for indexing
                doc_data = {
                    'id': chunk['metadata']['chunk_id'],
                    'text': chunk['text'],
                    'filename': chunk['metadata']['filename'],
                    'document_id': chunk['metadata']['document_id'],
                    'chunk_index': chunk['metadata']['chunk_index'],
                    'chunk_size': chunk['metadata']['chunk_size'],
                    'total_chunks': chunk['metadata']['total_chunks'],
                    'processed_at': chunk['metadata']['processed_at'],
                    'file_size': chunk['metadata']['file_size'],
                    'total_pages': chunk['metadata'].get('total_pages', 0)
                }
                
                # Add embedding if available
                if embeddings and i < len(embeddings):
                    # Convert embedding to proper format for Typesense
                    embedding = embeddings[i]
                    if isinstance(embedding, list):
                        # Ensure all values are float type and properly formatted
                        doc_data['embedding'] = [float(x) for x in embedding]
                    else:
                        # Convert numpy array or other format to list
                        doc_data['embedding'] = [float(x) for x in list(embedding)]
                
                documents.append(doc_data)
            
            # Index documents in batches with proper error handling
            batch_size = 10
            total_indexed = 0
            failed_batches = 0
            
            for i in range(0, len(documents), batch_size):
                batch = documents[i:i + batch_size]
                try:
                    # Use import with action=upsert to handle duplicates
                    result = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents.import_(
                        batch, 
                        {'action': 'upsert'}
                    )
                    
                    # Check import results
                    if isinstance(result, list):
                        # Count successful imports
                        successful = sum(1 for item in result if item.get('success', False))
                        total_indexed += successful
                        
                        # Log any failures
                        failures = [item for item in result if not item.get('success', False)]
                        if failures:
                            logger.warning(f"Batch {i//batch_size + 1} had {len(failures)} failures")
                            for failure in failures[:3]:  # Log first 3 failures
                                logger.warning(f"Import error: {failure.get('error', 'Unknown error')}")
                    else:
                        # Assume success if result is not a list
                        total_indexed += len(batch)
                    
                    logger.info(f"Indexed batch {i//batch_size + 1}/{(len(documents)-1)//batch_size + 1}")
                    
                except Exception as e:
                    logger.error(f"Error indexing batch {i//batch_size + 1}: {str(e)}")
                    failed_batches += 1
                    continue
            
            # Verify indexing by checking collection stats
            try:
                collection = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].retrieve()
                actual_doc_count = collection['num_documents']
                logger.info(f"Collection now has {actual_doc_count} documents (expected {len(documents)})")
                
                if actual_doc_count == 0:
                    logger.error("CRITICAL: No documents found in collection after indexing!")
                    return False
                    
            except Exception as verify_e:
                logger.error(f"Error verifying indexing: {str(verify_e)}")
                return False
            
            logger.info(f"Successfully indexed {len(documents)} documents")
            return True
            
        except Exception as e:
            logger.error(f"Error indexing documents: {str(e)}")
            return False
    
    def search_documents(self, query: str, num_results: int = 5, search_mode: str = "hybrid") -> List[Dict[str, Any]]:
        try:
            logger.info(f"Searching for: {query}")
            
            # Choose search strategy based on mode and availability
            if self.embeddings and search_mode in ["vector", "hybrid"]:
                try:
                    logger.info(f"Attempting {search_mode} search...")
                    
                    # First check if documents have embeddings
                    try:
                        sample_check = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents.search({
                            'q': '*',
                            'per_page': 1,
                            'include_fields': 'embedding'
                        })
                        
                        if sample_check.get('hits') and len(sample_check['hits']) > 0:
                            sample_doc = sample_check['hits'][0]['document']
                            if 'embedding' not in sample_doc or not sample_doc['embedding']:
                                logger.warning("Documents don't have embeddings stored. Vector search will fail.")
                                raise Exception("No embeddings found in indexed documents")
                            else:
                                logger.info(f"Documents have embeddings: {len(sample_doc['embedding'])} dimensions (expected: {self.config.EMBEDDING_DIMENSIONS})")
                        else:
                            logger.warning("No documents found for embedding check")
                            raise Exception("No documents found in collection")
                    except Exception as check_e:
                        logger.warning(f"Embedding check failed: {str(check_e)}")
                    
                    query_embedding = self.embeddings.embed_query(query)
                    logger.info(f"Generated query embedding: {len(query_embedding)} dimensions")
                    
                    # Use multi_search for vector queries to handle large embedding vectors
                    if search_mode == "vector":
                        # Pure vector search using correct Typesense format
                        try:
                            # Ensure all embedding values are floats and properly formatted
                            embedding_values = [float(x) for x in query_embedding]
                            
                            # Correct Typesense vector query format - pass the actual embedding vector
                            vector_query = f"embedding:([{','.join(map(str, embedding_values))}], k:{num_results})"
                            
                            search_request = {
                                "searches": [{
                                    "collection": self.config.TYPESENSE_COLLECTION_NAME,
                                    "q": "*",
                                    "query_by": "embedding",  # Include embedding field in query_by
                                    "vector_query": vector_query,
                                    "per_page": num_results,
                                    "include_fields": "text,filename,document_id,chunk_index,total_chunks",
                                    "exclude_fields": "embedding"  # Don't return large embedding vectors
                                }]
                            }
                            
                            logger.info(f"Vector search: collection={self.config.TYPESENSE_COLLECTION_NAME}, embedding dims={len(embedding_values)}")
                            
                            # Use multi_search for vector queries
                            multi_search_results = self.client.multi_search.perform(search_request, {})
                            search_results = multi_search_results['results'][0]
                            
                            logger.info(f"Vector search results: {len(search_results.get('hits', []))} hits found")
                            
                        except Exception as vector_e:
                            logger.error(f"Vector search error: {str(vector_e)}")
                            raise vector_e
                        
                    else:
                        # Hybrid search (vector + text) - use multi_search to handle large embeddings
                        embedding_values = [float(x) for x in query_embedding]
                        vector_query = f"embedding:([{','.join(map(str, embedding_values))}], alpha: 0.7)"
                        
                        search_request = {
                            "searches": [{
                                "collection": self.config.TYPESENSE_COLLECTION_NAME,
                                "q": query,
                                "query_by": "text",  # Only text field for keyword search
                                "vector_query": vector_query,  # Separate vector query for semantic search
                                "per_page": num_results,
                                "include_fields": "text,filename,document_id,chunk_index,total_chunks"
                            }]
                        }
                        
                        logger.info(f"Hybrid search: query='{query}', embedding dims={len(embedding_values)}")
                        
                        # Use multi_search for hybrid queries to handle large embeddings
                        multi_search_results = self.client.multi_search.perform(search_request, {})
                        logger.info(f"Multi-search response keys: {list(multi_search_results.keys()) if multi_search_results else 'None'}")
                        
                        if 'results' in multi_search_results and len(multi_search_results['results']) > 0:
                            search_results = multi_search_results['results'][0]
                            logger.info(f"First result keys: {list(search_results.keys()) if search_results else 'None'}")
                            
                            # Check if the result contains an error
                            if 'error' in search_results:
                                logger.error(f"Hybrid search API error: {search_results['error']}")
                                raise Exception(f"Typesense API error: {search_results['error']}")
                        else:
                            logger.error(f"Multi-search returned unexpected structure: {multi_search_results}")
                            raise Exception("Invalid multi-search response structure")
                    
                    if search_results.get('hits') and len(search_results['hits']) > 0:
                        logger.info(f"{search_mode} search succeeded with {len(search_results['hits'])} results")
                    else:
                        logger.info(f"{search_mode} search returned no results, falling back to text search")
                        raise Exception(f"No {search_mode} search results")
                    
                except Exception as e:
                    logger.error(f"{search_mode} search failed: {str(e)}")
                    logger.error(f"Error details: {type(e).__name__}: {str(e)}")
                    
                    # If this is a vector search failure, log more details
                    if search_mode == "vector" and self.embeddings:
                        try:
                            embedding_info = f"Query embedding length: {len(query_embedding)}, type: {type(query_embedding)}"
                            logger.error(f"Vector search debug info: {embedding_info}")
                        except:
                            logger.error("Could not get query embedding info")
                    
                    logger.warning(f"Falling back to text search after {search_mode} search failure")
                    
                    # Fallback to text search
                    search_parameters = {
                        'q': query if query.strip() else '*',
                        'query_by': 'text',
                        'per_page': num_results,
                        'include_fields': 'text,filename,document_id,chunk_index,total_chunks',
                    }
                    
                    search_results = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents.search(search_parameters)
                    logger.info(f"Text search fallback completed with {len(search_results.get('hits', []))} results")
            
            else:
                # Use text search if no embeddings available or text mode requested
                logger.info(f"Using text search for query: '{query}'")
                search_parameters = {
                    'q': query if query.strip() else '*',
                    'query_by': 'text', 
                    'per_page': num_results,
                    'include_fields': 'text,filename,document_id,chunk_index,total_chunks',
                }
                logger.info(f"Search parameters: {search_parameters}")
                
                try:
                    search_results = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents.search(search_parameters)
                    logger.info(f"Text search completed. Raw response keys: {list(search_results.keys())}")
                    logger.info(f"Text search hits: {len(search_results.get('hits', []))}")
                    if search_results.get('hits'):
                        logger.info(f"First hit keys: {list(search_results['hits'][0].keys())}")
                        logger.info(f"First document keys: {list(search_results['hits'][0]['document'].keys())}")
                except Exception as search_e:
                    logger.error(f"Text search failed: {str(search_e)}")
                    return []
            
            # Format results - handle different score types
            results = []
            for hit in search_results['hits']:
                # Vector search uses 'vector_distance', text search uses 'text_match'
                score = hit.get('text_match', hit.get('vector_distance', 0))
                
                results.append({
                    'text': hit['document']['text'],
                    'filename': hit['document']['filename'],
                    'document_id': hit['document']['document_id'],
                    'chunk_index': hit['document']['chunk_index'],
                    'total_chunks': hit['document']['total_chunks'],
                    'score': score
                })
            
            logger.info(f"Found {len(results)} relevant documents")
            return results
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    def generate_answer(self, query: str, context_docs: List[Dict[str, Any]]) -> str:
        try:
            # Prepare context from retrieved documents
            context = "\n\n".join([
                f"Source: {doc['filename']} (chunk {doc['chunk_index']+1}/{doc['total_chunks']})\n{doc['text']}"
                for doc in context_docs
            ])
            
            # Create prompt
            prompt = f"""Based on the following context from PDF documents, please answer the question. 
If the answer is not found in the context, please say so clearly.

Context:
{context}

Question: {query}

Answer:"""
            
            # Generate response
            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return "I'm sorry, I encountered an error while generating the answer."
    
    def ask_question(self, query: str, num_results: int = 5, search_mode: str = "hybrid") -> Dict[str, Any]:
        # Search for relevant documents using specified mode
        relevant_docs = self.search_documents(query, num_results, search_mode)
        
        if not relevant_docs:
            return {
                'answer': "I couldn't find any relevant information in the uploaded documents to answer your question. This could be because:\n\n1. The search terms don't match the document content\n2. The documents are indexed but the search isn't finding matches\n3. Try rephrasing your question with different keywords\n\nYou can also try asking general questions about the document content.",
                'sources': [],
                'query': query
            }
        
        # Generate answer
        answer = self.generate_answer(query, relevant_docs)
        
        # Prepare sources for citation
        sources = [
            {
                'filename': doc['filename'],
                'chunk_index': doc['chunk_index'],
                'total_chunks': doc['total_chunks'],
                'text_preview': doc['text'][:200] + "..." if len(doc['text']) > 200 else doc['text'],
                'score': doc['score']
            }
            for doc in relevant_docs
        ]
        
        return {
            'answer': answer,
            'sources': sources,
            'query': query
        }
    
    def get_collection_stats(self) -> Dict[str, Any]:
        try:
            # First check if collection exists
            collection = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].retrieve()
            logger.info(f"Collection retrieved: {collection['name']} with {collection['num_documents']} documents")
            
            # Get a sample document to verify structure
            sample_docs = []
            try:
                sample_search = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents.search({
                    'q': '*',
                    'per_page': 3,
                    'include_fields': 'id,filename,text,document_id,chunk_index'
                })
                logger.info(f"Sample search returned {len(sample_search.get('hits', []))} hits")
                
                if sample_search.get('hits'):
                    sample_docs = [
                        {
                            'id': hit['document']['id'][:20] + '...',
                            'filename': hit['document'].get('filename', 'Unknown'),
                            'document_id': hit['document'].get('document_id', 'Unknown'),
                            'chunk_index': hit['document'].get('chunk_index', 'Unknown'),
                            'text_preview': hit['document'].get('text', 'No text')[:150] + '...' if hit['document'].get('text') else 'No text'
                        }
                        for hit in sample_search['hits'][:3]
                    ]
                else:
                    logger.warning("Sample search returned no hits despite collection having documents")
                    
            except Exception as sample_e:
                logger.error(f"Could not fetch sample documents: {str(sample_e)}")
            
            stats = {
                'name': collection['name'],
                'num_documents': collection['num_documents'],
                'created_at': collection.get('created_at', 'Unknown'),
                'sample_documents': sample_docs
            }
            logger.info(f"Collection stats: {stats['num_documents']} documents")
            return stats
            
        except Exception as e:
            logger.error(f"Error getting collection stats: {str(e)}")
            # Try to get collection info another way
            try:
                all_collections = self.client.collections.retrieve()
                logger.info(f"Available collections: {[c['name'] for c in all_collections]}")
                target_collection = next((c for c in all_collections if c['name'] == self.config.TYPESENSE_COLLECTION_NAME), None)
                if target_collection:
                    return {
                        'name': target_collection['name'],
                        'num_documents': target_collection['num_documents'],
                        'created_at': target_collection.get('created_at', 'Unknown'),
                        'sample_documents': []
                    }
            except Exception as fallback_e:
                logger.error(f"Fallback collection retrieval failed: {str(fallback_e)}")
            return {}
    
    def get_existing_documents(self) -> Dict[str, Dict[str, Any]]:
        """Load existing documents from Typesense collection"""
        try:
            logger.info("Searching for existing documents in collection...")
            
            # First check collection stats
            try:
                collection = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].retrieve()
                logger.info(f"Collection has {collection['num_documents']} total documents")
            except Exception as e:
                logger.error(f"Could not retrieve collection info: {str(e)}")
                return {}
            
            # Search for all documents in the collection
            search_params = {
                'q': '*',
                'per_page': 250,  # Get up to 250 documents  
                'include_fields': 'document_id,filename,chunk_index,total_chunks,processed_at'
            }
            
            logger.info(f"Searching with params: {search_params}")
            results = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents.search(search_params)
            logger.info(f"Search returned {len(results.get('hits', []))} hits")
            
            if not results.get('hits'):
                logger.warning("No documents found in search despite collection showing documents")
                return {}
            
            # Group by document_id to get unique documents
            documents = {}
            for hit in results.get('hits', []):
                doc = hit['document']
                doc_id = doc.get('document_id')
                
                if doc_id and doc_id not in documents:
                    documents[doc_id] = {
                        'filename': doc.get('filename', 'Unknown'),
                        'chunks_count': doc.get('total_chunks', 0),
                        'processed_at': doc.get('processed_at', 'Unknown')
                    }
            
            logger.info(f"Found {len(documents)} unique documents in collection")
            return documents
            
        except Exception as e:
            logger.error(f"Error loading existing documents: {str(e)}")
            return {}
    
    def delete_document(self, document_id: str) -> bool:
        try:
            # Delete all chunks belonging to this document
            filter_by = f'document_id:={document_id}'
            
            # Get all chunks for this document
            search_params = {
                'q': '*',
                'filter_by': filter_by,
                'per_page': 250
            }
            
            results = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents.search(search_params)
            
            # Delete each chunk
            for hit in results['hits']:
                self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents[hit['document']['id']].delete()
            
            logger.info(f"Deleted document {document_id} with {len(results['hits'])} chunks")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting document {document_id}: {str(e)}")
            return False
    
    def debug_search_issue(self, query: str = "test") -> Dict[str, Any]:
        """Debug method to investigate search issues"""
        try:
            logger.info(f"Starting search debug for query: '{query}'")
            
            # 1. Check collection exists and has documents
            collection = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].retrieve()
            logger.info(f"Collection has {collection['num_documents']} documents")
            
            # 2. Get a sample document to see its structure
            sample_search = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents.search({
                'q': '*',
                'per_page': 1
            })
            
            if sample_search.get('hits'):
                sample_doc = sample_search['hits'][0]['document']
                logger.info(f"Sample document fields: {list(sample_doc.keys())}")
                logger.info(f"Sample text preview: {sample_doc.get('text', 'NO TEXT FIELD')[:100]}")
            
            # 3. Try basic text search with different query_by options
            test_searches = [
                {'q': query, 'query_by': 'text', 'per_page': 5},
                {'q': '*', 'per_page': 5},
                {'q': query, 'query_by': 'text,filename', 'per_page': 5}
            ]
            
            results = {}
            for i, search_params in enumerate(test_searches):
                try:
                    search_result = self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].documents.search(search_params)
                    results[f"search_{i+1}"] = {
                        'params': search_params,
                        'hits_count': len(search_result.get('hits', [])),
                        'first_hit_text': search_result['hits'][0]['document'].get('text', '')[:100] if search_result.get('hits') else 'No hits'
                    }
                    logger.info(f"Search {i+1} with params {search_params}: {len(search_result.get('hits', []))} hits")
                except Exception as e:
                    results[f"search_{i+1}_error"] = str(e)
                    logger.error(f"Search {i+1} failed: {str(e)}")
            
            return {
                'collection_docs': collection['num_documents'],
                'sample_doc_fields': list(sample_doc.keys()) if sample_search.get('hits') else [],
                'search_results': results
            }
            
        except Exception as e:
            logger.error(f"Debug search failed: {str(e)}")
            return {'error': str(e)}
    
    def clear_collection(self) -> bool:
        try:
            # Drop and recreate collection
            self.client.collections[self.config.TYPESENSE_COLLECTION_NAME].delete()
            self.client.collections.create(self.collection_schema)
            logger.info("Collection cleared successfully")
            return True
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            return False