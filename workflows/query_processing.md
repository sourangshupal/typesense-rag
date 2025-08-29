# Query Processing & Search Flow - PDF RAG Assistant

This document details the complete query processing workflow from user input to AI-generated responses.

## 🔍 Query Processing Overview

```mermaid
graph TB
    subgraph "Query Input Stage"
        USER_INPUT[💭 User Question Input]
        INPUT_VALIDATION[✅ Input Validation<br/>Length, content check]
        QUERY_PREPROCESSING[🔧 Query Preprocessing<br/>Normalize, clean text]
    end
    
    subgraph "Search Strategy Stage"
        SEARCH_MODE_SELECT[🔀 Search Mode Selection<br/>Text/Vector/Hybrid]
        SEARCH_CONFIG[⚙️ Search Configuration<br/>Parameters, weights]
        PARALLEL_PREP[🔄 Parallel Preparation<br/>Multi-search setup]
    end
    
    subgraph "Text Search Branch"
        KEYWORD_EXTRACT[🔤 Keyword Extraction<br/>Important terms]
        BM25_SEARCH[📊 BM25 Search<br/>Keyword matching]
        TEXT_SCORE[📈 Text Scoring<br/>Relevance ranking]
    end
    
    subgraph "Vector Search Branch"
        QUERY_EMBED[🔢 Query Embedding<br/>Gemini embeddings API]
        VECTOR_SEARCH[🎯 Vector Search<br/>Cosine similarity]
        VECTOR_SCORE[📈 Vector Scoring<br/>Semantic ranking]
    end
    
    subgraph "Result Processing Stage"
        RESULT_COMBINE[🔗 Combine Results<br/>Merge search outputs]
        RESULT_RANK[📈 Rank Results<br/>Final scoring]
        TOP_K_SELECT[🔝 Select Top-K<br/>Best matches]
    end
    
    subgraph "Context Building Stage"
        CONTEXT_EXTRACT[📝 Extract Context<br/>Relevant text chunks]
        CONTEXT_ORGANIZE[📋 Organize Context<br/>Structured information]
        SOURCE_TRACK[📚 Track Sources<br/>Citation metadata]
    end
    
    %% Flow connections
    USER_INPUT --> INPUT_VALIDATION
    INPUT_VALIDATION --> QUERY_PREPROCESSING
    QUERY_PREPROCESSING --> SEARCH_MODE_SELECT
    
    SEARCH_MODE_SELECT --> SEARCH_CONFIG
    SEARCH_CONFIG --> PARALLEL_PREP
    
    PARALLEL_PREP --> KEYWORD_EXTRACT
    PARALLEL_PREP --> QUERY_EMBED
    
    KEYWORD_EXTRACT --> BM25_SEARCH
    BM25_SEARCH --> TEXT_SCORE
    
    QUERY_EMBED --> VECTOR_SEARCH
    VECTOR_SEARCH --> VECTOR_SCORE
    
    TEXT_SCORE --> RESULT_COMBINE
    VECTOR_SCORE --> RESULT_COMBINE
    
    RESULT_COMBINE --> RESULT_RANK
    RESULT_RANK --> TOP_K_SELECT
    TOP_K_SELECT --> CONTEXT_EXTRACT
    
    CONTEXT_EXTRACT --> CONTEXT_ORGANIZE
    CONTEXT_ORGANIZE --> SOURCE_TRACK
    
    classDef inputStage fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef strategyStage fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef textStage fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef vectorStage fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef processStage fill:#fce4ec,stroke:#e91e63,stroke-width:2px
    classDef contextStage fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class USER_INPUT,INPUT_VALIDATION,QUERY_PREPROCESSING inputStage
    class SEARCH_MODE_SELECT,SEARCH_CONFIG,PARALLEL_PREP strategyStage
    class KEYWORD_EXTRACT,BM25_SEARCH,TEXT_SCORE textStage
    class QUERY_EMBED,VECTOR_SEARCH,VECTOR_SCORE vectorStage
    class RESULT_COMBINE,RESULT_RANK,TOP_K_SELECT processStage
    class CONTEXT_EXTRACT,CONTEXT_ORGANIZE,SOURCE_TRACK contextStage
```

## 🔀 Search Mode Decision Tree

```mermaid
flowchart TD
    QUERY_INPUT([💭 User Query]) --> ANALYZE_QUERY[🔍 Analyze Query Type<br/>Keywords, intent, complexity]
    
    ANALYZE_QUERY --> SEARCH_MODE{🔀 Choose Search Mode}
    
    %% Text Search Path
    SEARCH_MODE -->|📝 Text Mode Selected| TEXT_SEARCH_CONFIG[⚙️ Configure Text Search<br/>BM25 parameters]
    TEXT_SEARCH_CONFIG --> EXTRACT_KEYWORDS[🔤 Extract Keywords<br/>Important terms & phrases]
    EXTRACT_KEYWORDS --> BUILD_TEXT_QUERY[🔨 Build Text Query<br/>Typesense query syntax]
    
    BUILD_TEXT_QUERY --> EXECUTE_TEXT_SEARCH[🔍 Execute Text Search<br/>query_by: "text" field]
    EXECUTE_TEXT_SEARCH --> TEXT_RESULTS[📋 Text Search Results<br/>BM25 scored results]
    
    %% Vector Search Path
    SEARCH_MODE -->|🔢 Vector Mode Selected| VECTOR_SEARCH_CONFIG[⚙️ Configure Vector Search<br/>Similarity parameters]
    VECTOR_SEARCH_CONFIG --> GENERATE_QUERY_EMBED[🔢 Generate Query Embedding<br/>Gemini embeddings API]
    GENERATE_QUERY_EMBED --> BUILD_VECTOR_QUERY[🔨 Build Vector Query<br/>Embedding similarity search]
    
    BUILD_VECTOR_QUERY --> EXECUTE_VECTOR_SEARCH[🎯 Execute Vector Search<br/>Cosine similarity matching]
    EXECUTE_VECTOR_SEARCH --> VECTOR_RESULTS[📋 Vector Search Results<br/>Similarity scored results]
    
    %% Hybrid Search Path
    SEARCH_MODE -->|⚡ Hybrid Mode Selected| HYBRID_SEARCH_CONFIG[⚙️ Configure Hybrid Search<br/>Alpha weighting α=0.7]
    HYBRID_SEARCH_CONFIG --> PARALLEL_EXECUTION[🔄 Parallel Execution<br/>Text + Vector simultaneously]
    
    PARALLEL_EXECUTION --> HYBRID_TEXT[📝 Text Component<br/>Keyword matching]
    PARALLEL_EXECUTION --> HYBRID_VECTOR[🔢 Vector Component<br/>Semantic matching]
    
    HYBRID_TEXT --> TEXT_COMPONENT_SCORE[📊 Text Component Scoring]
    HYBRID_VECTOR --> VECTOR_COMPONENT_SCORE[📊 Vector Component Scoring]
    
    TEXT_COMPONENT_SCORE --> COMBINE_HYBRID_SCORES[⚖️ Combine Scores<br/>α*vector + (1-α)*text]
    VECTOR_COMPONENT_SCORE --> COMBINE_HYBRID_SCORES
    
    COMBINE_HYBRID_SCORES --> HYBRID_RESULTS[📋 Hybrid Search Results<br/>Combined scoring]
    
    %% Result Processing
    TEXT_RESULTS --> PROCESS_RESULTS[🔄 Process Results]
    VECTOR_RESULTS --> PROCESS_RESULTS
    HYBRID_RESULTS --> PROCESS_RESULTS
    
    PROCESS_RESULTS --> RANK_FINAL[📈 Final Ranking<br/>Sort by relevance score]
    RANK_FINAL --> SELECT_TOP_K[🔝 Select Top-K Results<br/>Best matches for context]
    
    SELECT_TOP_K --> SEARCH_COMPLETE([✅ Search Complete])
    
    classDef queryNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef textNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef vectorNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef hybridNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef processNode fill:#fce4ec,stroke:#e91e63,stroke-width:2px
    classDef completeNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class QUERY_INPUT,ANALYZE_QUERY queryNode
    class TEXT_SEARCH_CONFIG,EXTRACT_KEYWORDS,BUILD_TEXT_QUERY,EXECUTE_TEXT_SEARCH,TEXT_RESULTS textNode
    class VECTOR_SEARCH_CONFIG,GENERATE_QUERY_EMBED,BUILD_VECTOR_QUERY,EXECUTE_VECTOR_SEARCH,VECTOR_RESULTS vectorNode
    class HYBRID_SEARCH_CONFIG,PARALLEL_EXECUTION,HYBRID_TEXT,HYBRID_VECTOR,TEXT_COMPONENT_SCORE,VECTOR_COMPONENT_SCORE,COMBINE_HYBRID_SCORES,HYBRID_RESULTS hybridNode
    class PROCESS_RESULTS,RANK_FINAL,SELECT_TOP_K processNode
    class SEARCH_COMPLETE completeNode
```

## 🤖 LLM Response Generation Flow

```mermaid
flowchart TD
    CONTEXT_READY([📝 Context Prepared]) --> BUILD_SYSTEM_PROMPT[🔨 Build System Prompt<br/>Role, instructions, guidelines]
    
    BUILD_SYSTEM_PROMPT --> ADD_CONTEXT[📚 Add Retrieved Context<br/>Relevant document chunks]
    ADD_CONTEXT --> ADD_USER_QUESTION[💭 Add User Question<br/>Original query]
    
    ADD_USER_QUESTION --> FORMAT_PROMPT[📋 Format Complete Prompt<br/>System + Context + Question]
    FORMAT_PROMPT --> VALIDATE_PROMPT[✅ Validate Prompt<br/>Length, structure check]
    
    VALIDATE_PROMPT --> PROMPT_TOO_LONG{📏 Prompt Length OK?}
    PROMPT_TOO_LONG -->|❌ Too Long| TRUNCATE_CONTEXT[✂️ Truncate Context<br/>Keep most relevant parts]
    PROMPT_TOO_LONG -->|✅ OK| CALL_GEMINI_LLM[🌟 Call Gemini LLM<br/>gemini-2.5-pro]
    
    TRUNCATE_CONTEXT --> FORMAT_PROMPT
    
    CALL_GEMINI_LLM --> LLM_RESPONSE{📨 LLM Response Status}
    LLM_RESPONSE -->|❌ Error| LLM_ERROR_HANDLING[❌ Handle LLM Error<br/>Rate limits, API issues]
    
    LLM_ERROR_HANDLING --> LLM_RETRY_DECISION{🔄 Retry Decision}
    LLM_RETRY_DECISION -->|🔄 Retry| LLM_BACKOFF[⏳ Exponential Backoff<br/>Wait before retry]
    LLM_RETRY_DECISION -->|❌ Give Up| FALLBACK_RESPONSE[🤖 Generate Fallback<br/>Generic error response]
    
    LLM_BACKOFF --> CALL_GEMINI_LLM
    
    LLM_RESPONSE -->|✅ Success| EXTRACT_RESPONSE[📖 Extract Response<br/>Parse LLM output]
    EXTRACT_RESPONSE --> VALIDATE_RESPONSE[✅ Validate Response<br/>Quality & completeness]
    
    VALIDATE_RESPONSE --> RESPONSE_QUALITY{✅ Response Quality OK?}
    RESPONSE_QUALITY -->|❌ Poor Quality| REGENERATE_RESPONSE[🔄 Regenerate Response<br/>Try with modified prompt]
    RESPONSE_QUALITY -->|✅ Good Quality| FORMAT_FINAL_RESPONSE[📋 Format Final Response<br/>Structure for UI]
    
    REGENERATE_RESPONSE --> BUILD_SYSTEM_PROMPT
    
    FORMAT_FINAL_RESPONSE --> ADD_SOURCES[📚 Add Source Citations<br/>Document references]
    ADD_SOURCES --> ADD_METADATA[📊 Add Response Metadata<br/>Timestamps, search info]
    
    ADD_METADATA --> RESPONSE_READY[✅ Response Ready<br/>Complete answer with sources]
    
    FALLBACK_RESPONSE --> RESPONSE_READY
    
    classDef promptNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef llmNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef errorNode fill:#ffebee,stroke:#f44336,stroke-width:2px
    classDef processNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef completeNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class BUILD_SYSTEM_PROMPT,ADD_CONTEXT,ADD_USER_QUESTION,FORMAT_PROMPT,VALIDATE_PROMPT,TRUNCATE_CONTEXT promptNode
    class CALL_GEMINI_LLM,LLM_RESPONSE llmNode
    class LLM_ERROR_HANDLING,LLM_RETRY_DECISION,LLM_BACKOFF,FALLBACK_RESPONSE,REGENERATE_RESPONSE errorNode
    class EXTRACT_RESPONSE,VALIDATE_RESPONSE,FORMAT_FINAL_RESPONSE,ADD_SOURCES,ADD_METADATA processNode
    class RESPONSE_READY completeNode
```

## 🔍 Typesense Multi-Search Implementation

```mermaid
graph TD
    subgraph "Multi-Search Setup"
        MULTI_CONFIG[⚙️ Multi-Search Configuration<br/>Search requests array]
        SEARCH_PARAMS[📋 Search Parameters<br/>Collections, queries, filters]
        BATCH_REQUESTS[📦 Batch Requests<br/>Combine multiple searches]
    end
    
    subgraph "Text Search Request"
        TEXT_REQ[📝 Text Search Request<br/>q: user_query<br/>query_by: "text"]
        TEXT_PARAMS[⚙️ Text Parameters<br/>per_page, include_fields]
        TEXT_FILTERS[🔍 Text Filters<br/>Optional document filters]
    end
    
    subgraph "Vector Search Request"
        VECTOR_REQ[🔢 Vector Search Request<br/>vector_query with embeddings]
        VECTOR_PARAMS[⚙️ Vector Parameters<br/>k: num_results, distance]
        VECTOR_FORMAT[📋 Vector Format<br/>embedding:([...], k:10)]
    end
    
    subgraph "Hybrid Search Request"
        HYBRID_REQ[⚡ Hybrid Request<br/>Text + Vector combined]
        ALPHA_WEIGHT[⚖️ Alpha Weighting<br/>Semantic vs keyword balance]
        HYBRID_FORMAT[📋 Hybrid Format<br/>Combined query structure]
    end
    
    subgraph "Response Processing"
        MULTI_RESPONSE[📨 Multi-Search Response<br/>Array of search results]
        PARSE_RESULTS[🔍 Parse Results<br/>Extract hits from each search]
        MERGE_RESULTS[🔗 Merge Results<br/>Combine different search types]
    end
    
    subgraph "Result Ranking"
        SCORE_NORMALIZE[📊 Normalize Scores<br/>Standardize across searches]
        FINAL_RANKING[📈 Final Ranking<br/>Sort by combined scores]
        RESULT_FILTERING[🔍 Filter Results<br/>Remove duplicates, low scores]
    end
    
    %% Configuration Flow
    MULTI_CONFIG --> SEARCH_PARAMS
    SEARCH_PARAMS --> BATCH_REQUESTS
    
    %% Request Preparation
    BATCH_REQUESTS --> TEXT_REQ
    BATCH_REQUESTS --> VECTOR_REQ
    BATCH_REQUESTS --> HYBRID_REQ
    
    TEXT_REQ --> TEXT_PARAMS
    TEXT_PARAMS --> TEXT_FILTERS
    
    VECTOR_REQ --> VECTOR_PARAMS
    VECTOR_PARAMS --> VECTOR_FORMAT
    
    HYBRID_REQ --> ALPHA_WEIGHT
    ALPHA_WEIGHT --> HYBRID_FORMAT
    
    %% Response Processing
    TEXT_FILTERS --> MULTI_RESPONSE
    VECTOR_FORMAT --> MULTI_RESPONSE
    HYBRID_FORMAT --> MULTI_RESPONSE
    
    MULTI_RESPONSE --> PARSE_RESULTS
    PARSE_RESULTS --> MERGE_RESULTS
    MERGE_RESULTS --> SCORE_NORMALIZE
    
    SCORE_NORMALIZE --> FINAL_RANKING
    FINAL_RANKING --> RESULT_FILTERING
    
    classDef configNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef textNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef vectorNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef hybridNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef responseNode fill:#fce4ec,stroke:#e91e63,stroke-width:2px
    classDef rankingNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class MULTI_CONFIG,SEARCH_PARAMS,BATCH_REQUESTS configNode
    class TEXT_REQ,TEXT_PARAMS,TEXT_FILTERS textNode
    class VECTOR_REQ,VECTOR_PARAMS,VECTOR_FORMAT vectorNode
    class HYBRID_REQ,ALPHA_WEIGHT,HYBRID_FORMAT hybridNode
    class MULTI_RESPONSE,PARSE_RESULTS,MERGE_RESULTS responseNode
    class SCORE_NORMALIZE,FINAL_RANKING,RESULT_FILTERING rankingNode
```

## 📊 Query Performance Monitoring

```mermaid
graph LR
    subgraph "Query Metrics"
        QUERY_LENGTH[📏 Query Length<br/>Character count]
        QUERY_COMPLEXITY[🧠 Query Complexity<br/>Semantic analysis]
        QUERY_TYPE[🔍 Query Type<br/>Factual/conceptual]
    end
    
    subgraph "Search Metrics"
        SEARCH_TIME[⏱️ Search Time<br/>Milliseconds elapsed]
        RESULTS_COUNT[📊 Results Count<br/>Documents found]
        SCORE_DISTRIBUTION[📈 Score Distribution<br/>Relevance spread]
    end
    
    subgraph "Embedding Metrics"
        EMBED_TIME[🔢 Embedding Time<br/>API call duration]
        EMBED_SUCCESS[✅ Embedding Success<br/>API call status]
        VECTOR_QUALITY[📊 Vector Quality<br/>Embedding validation]
    end
    
    subgraph "LLM Metrics"
        LLM_TIME[🤖 LLM Response Time<br/>Generation duration]
        PROMPT_LENGTH[📏 Prompt Length<br/>Token count]
        RESPONSE_LENGTH[📝 Response Length<br/>Generated text size]
    end
    
    subgraph "User Experience Metrics"
        TOTAL_TIME[⏱️ Total Response Time<br/>End-to-end latency]
        USER_SATISFACTION[😊 Response Quality<br/>Usefulness score]
        SOURCE_RELEVANCE[📚 Source Relevance<br/>Citation accuracy]
    end
    
    %% Metric relationships
    QUERY_LENGTH --> EMBED_TIME
    QUERY_COMPLEXITY --> SEARCH_TIME
    QUERY_TYPE --> RESULTS_COUNT
    
    SEARCH_TIME --> TOTAL_TIME
    RESULTS_COUNT --> PROMPT_LENGTH
    SCORE_DISTRIBUTION --> SOURCE_RELEVANCE
    
    EMBED_TIME --> TOTAL_TIME
    EMBED_SUCCESS --> VECTOR_QUALITY
    VECTOR_QUALITY --> RESULTS_COUNT
    
    LLM_TIME --> TOTAL_TIME
    PROMPT_LENGTH --> LLM_TIME
    RESPONSE_LENGTH --> USER_SATISFACTION
    
    TOTAL_TIME --> USER_SATISFACTION
    SOURCE_RELEVANCE --> USER_SATISFACTION
    
    classDef queryMetrics fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef searchMetrics fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef embedMetrics fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef llmMetrics fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef uxMetrics fill:#fce4ec,stroke:#e91e63,stroke-width:2px
    
    class QUERY_LENGTH,QUERY_COMPLEXITY,QUERY_TYPE queryMetrics
    class SEARCH_TIME,RESULTS_COUNT,SCORE_DISTRIBUTION searchMetrics
    class EMBED_TIME,EMBED_SUCCESS,VECTOR_QUALITY embedMetrics
    class LLM_TIME,PROMPT_LENGTH,RESPONSE_LENGTH llmMetrics
    class TOTAL_TIME,USER_SATISFACTION,SOURCE_RELEVANCE uxMetrics
```

## 🎯 Search Optimization Strategies

```mermaid
flowchart TD
    OPTIMIZATION_START([🎯 Search Optimization]) --> QUERY_ANALYSIS[🔍 Analyze Query Performance<br/>Identify bottlenecks]
    
    QUERY_ANALYSIS --> PERFORMANCE_ISSUE{⚡ Performance Issue Type}
    
    %% Slow Search Path
    PERFORMANCE_ISSUE -->|🐌 Slow Search| SEARCH_OPTIMIZATION[🔧 Search Optimization]
    SEARCH_OPTIMIZATION --> INDEX_TUNING[⚙️ Index Tuning<br/>Optimize field weights]
    INDEX_TUNING --> CACHE_STRATEGY[💾 Caching Strategy<br/>Cache frequent queries]
    CACHE_STRATEGY --> SEARCH_IMPROVED[✅ Search Performance Improved]
    
    %% Poor Results Path
    PERFORMANCE_ISSUE -->|📉 Poor Results| RELEVANCE_TUNING[🎯 Relevance Tuning]
    RELEVANCE_TUNING --> ADJUST_WEIGHTS[⚖️ Adjust Search Weights<br/>Balance text vs vector]
    ADJUST_WEIGHTS --> REFINE_CHUNKING[✂️ Refine Chunking Strategy<br/>Better context preservation]
    REFINE_CHUNKING --> EMBEDDING_OPTIMIZATION[🔢 Embedding Optimization<br/>Better vector generation]
    EMBEDDING_OPTIMIZATION --> RELEVANCE_IMPROVED[✅ Result Relevance Improved]
    
    %% High Latency Path
    PERFORMANCE_ISSUE -->|⏰ High Latency| LATENCY_OPTIMIZATION[⏱️ Latency Optimization]
    LATENCY_OPTIMIZATION --> BATCH_OPTIMIZATION[📦 Batch Optimization<br/>Efficient API calls]
    BATCH_OPTIMIZATION --> PARALLEL_PROCESSING[🔄 Parallel Processing<br/>Concurrent operations]
    PARALLEL_PROCESSING --> RESPONSE_STREAMING[📡 Response Streaming<br/>Progressive results]
    RESPONSE_STREAMING --> LATENCY_IMPROVED[✅ Response Latency Improved]
    
    %% Cost Optimization Path
    PERFORMANCE_ISSUE -->|💰 High Costs| COST_OPTIMIZATION[💰 Cost Optimization]
    COST_OPTIMIZATION --> API_EFFICIENCY[📞 API Efficiency<br/>Reduce unnecessary calls]
    API_EFFICIENCY --> RESULT_CACHING[💾 Result Caching<br/>Reuse previous results]
    RESULT_CACHING --> SMART_BATCHING[🧠 Smart Batching<br/>Optimize batch sizes]
    SMART_BATCHING --> COST_REDUCED[✅ API Costs Reduced]
    
    %% Monitoring and Feedback
    SEARCH_IMPROVED --> MONITOR_METRICS[📊 Monitor Metrics<br/>Track improvements]
    RELEVANCE_IMPROVED --> MONITOR_METRICS
    LATENCY_IMPROVED --> MONITOR_METRICS
    COST_REDUCED --> MONITOR_METRICS
    
    MONITOR_METRICS --> CONTINUOUS_IMPROVEMENT[🔄 Continuous Improvement<br/>Iterative optimization]
    CONTINUOUS_IMPROVEMENT --> OPTIMIZATION_COMPLETE([✅ Optimization Complete])
    
    classDef startNode fill:#e3f2fd,stroke:#2196f3,stroke-width:2px
    classDef analysisNode fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    classDef searchNode fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px
    classDef relevanceNode fill:#e8f5e8,stroke:#4caf50,stroke-width:2px
    classDef latencyNode fill:#fce4ec,stroke:#e91e63,stroke-width:2px
    classDef costNode fill:#ffebee,stroke:#f44336,stroke-width:2px
    classDef completeNode fill:#f1f8e9,stroke:#8bc34a,stroke-width:2px
    
    class OPTIMIZATION_START,QUERY_ANALYSIS startNode
    class PERFORMANCE_ISSUE analysisNode
    class SEARCH_OPTIMIZATION,INDEX_TUNING,CACHE_STRATEGY,SEARCH_IMPROVED searchNode
    class RELEVANCE_TUNING,ADJUST_WEIGHTS,REFINE_CHUNKING,EMBEDDING_OPTIMIZATION,RELEVANCE_IMPROVED relevanceNode
    class LATENCY_OPTIMIZATION,BATCH_OPTIMIZATION,PARALLEL_PROCESSING,RESPONSE_STREAMING,LATENCY_IMPROVED latencyNode
    class COST_OPTIMIZATION,API_EFFICIENCY,RESULT_CACHING,SMART_BATCHING,COST_REDUCED costNode
    class MONITOR_METRICS,CONTINUOUS_IMPROVEMENT,OPTIMIZATION_COMPLETE completeNode
```

---

**Created by:** Krish Naik  
**Technology:** Typesense PDF RAG Assistant  
**Purpose:** Educational demonstration for YouTube  
**Last Updated:** Current Session