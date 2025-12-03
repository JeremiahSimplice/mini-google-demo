# Mini Search Engine Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CLIENT INTERFACE                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────┐         ┌──────────────────┐                      │
│  │  Web UI     │         │  REST API Client │                      │
│  │ (HTML/JS)   │◄───────►│   (JSON/HTTP)    │                      │
│  └─────────────┘         └──────────────────┘                      │
│                                  │                                  │
└──────────────────────────────────┼──────────────────────────────────┘
                                   │ HTTP/JSON
                                   ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    API SERVER LAYER (Flask)                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────┐  ┌────────────┐  ┌──────────────┐                 │
│  │ /search    │  │ /document  │  │ /suggestions │                 │
│  │ /stats     │  │ /index     │  │ /health      │                 │
│  └────┬───────┘  └────┬───────┘  └──────┬───────┘                 │
│       │               │                 │                          │
└───────┼───────────────┼─────────────────┼──────────────────────────┘
        │               │                 │
        └───────────────┴─────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  SEARCH ENGINE CORE                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                 Query Processing                             │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │                                                              │  │
│  │  ┌─────────────────┐      ┌──────────────────┐             │  │
│  │  │ Query Parser    │─────►│ Query Expansion  │             │  │
│  │  │ - Tokenize      │      │ - Synonyms       │             │  │
│  │  │ - Operators     │      │ - Related terms  │             │  │
│  │  │ - Phrases       │      └──────────────────┘             │  │
│  │  └────────┬────────┘                                        │  │
│  │           │                                                 │  │
│  │           ▼                                                 │  │
│  │  ┌─────────────────┐      ┌──────────────────┐             │  │
│  │  │Query Execution  │─────►│Query Cache (LRU) │             │  │
│  │  │ - Retrieve docs │      │ - 1000 cap       │             │  │
│  │  │ - Filter        │      │ - 3600s TTL      │             │  │
│  │  └────────┬────────┘      └──────────────────┘             │  │
│  │           │                                                 │  │
│  └───────────┼──────────────────────────────────────────────────┘  │
│              │                                                     │
│              ▼                                                     │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                 Ranking & Scoring                            │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │                                                              │  │
│  │  ┌─────────────┐    ┌──────────────┐   ┌──────────────┐   │  │
│  │  │ BM25 Scorer │    │ PageRank     │   │Field Boosts  │   │  │
│  │  │- IDF calc   │───►│ Score Lookup │   │- Title: 2.0x │   │  │
│  │  │- TF weight  │    │(pre-computed)│   │- Heading:1.5x│   │  │
│  │  │- Length norm│    └──────────────┘   └──────────────┘   │  │
│  │  └─────────────┘                                           │  │
│  │         │                                                  │  │
│  │         └──────────────┬───────────────────────────────────┤  │
│  │                        │                                   │  │
│  │                        ▼                                   │  │
│  │            ┌──────────────────────┐                        │  │
│  │            │  Combined Scorer     │                        │  │
│  │            │  - 70% BM25          │                        │  │
│  │            │  - 30% PageRank      │                        │  │
│  │            │  - Freshness decay   │                        │  │
│  │            └──────────────────────┘                        │  │
│  │                                                              │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    INDEX & DATA STRUCTURES                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │           Inverted Index (In-Memory)                        │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │                                                              │  │
│  │  Term → {Doc IDs, TF, Positions}                           │  │
│  │                                                              │  │
│  │  ┌──────────┐  ┌──────────────┐  ┌──────────────┐         │  │
│  │  │Title     │  │Headings      │  │Body          │         │  │
│  │  │Index     │  │Index         │  │Index         │         │  │
│  │  └──────────┘  └──────────────┘  └──────────────┘         │  │
│  │                                                              │  │
│  │  • Fast lookup: O(1) avg case                              │  │
│  │  • Phrase queries supported                                │  │
│  │  • 10,000+ terms indexed                                   │  │
│  │                                                              │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │            Link Graph & PageRank                           │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │                                                              │  │
│  │  Document Links: Doc A → Doc B → Doc C                    │  │
│  │                                                              │  │
│  │  ┌────────────────┐                                         │  │
│  │  │  PageRank      │  Power Iteration Algorithm            │  │
│  │  │  Scores        │  - 20 iterations                       │  │
│  │  │  (pre-computed)│  - 0.85 damping factor                │  │
│  │  │                │  - Handles dangling nodes             │  │
│  │  └────────────────┘                                         │  │
│  │                                                              │  │
│  │  Authority score: 0.0 to 1.0                              │  │
│  │  30% contribution to final score                          │  │
│  │                                                              │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │            Document Metadata                               │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │                                                              │  │
│  │  URL, Title, Body, Headings, Links, Timestamp            │  │
│  │  Document Length (token count)                            │  │
│  │  10,000+ documents indexed                                │  │
│  │                                                              │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    PERSISTENT STORAGE                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────┐      ┌────────────┐      ┌────────────┐           │
│  │index.pkl   │      │graph.pkl   │      │documents   │           │
│  │(Inverted   │      │(PageRank   │      │(metadata)  │           │
│  │ Index)     │      │ Scores)    │      │            │           │
│  └────────────┘      └────────────┘      └────────────┘           │
│       ~50MB                ~10MB             ~5MB                   │
│                                                                      │
│  Serialized with pickle for fast loading                           │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Data Flow: Search Query

```
User Query: "python programming"
           │
           ▼
┌─────────────────────────────────────┐
│ Query Parser                        │
│ - Parse "python programming"        │
│ - Stem: python, programming → etc   │
│ - Recognize operators (AND default) │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│ Query Cache Check                   │
│ - Key: "python programming:10"      │
│ - Hit? Return cached results        │
│ - Miss? Continue to execution       │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│ Query Execution                     │
│ - Get docs with "python"            │
│ - Get docs with "programming"       │
│ - Intersect (AND logic)             │
│ - Return matching doc IDs           │
└──────────┬──────────────────────────┘
           │ {0, 10, 20, 30, ...}
           ▼
┌─────────────────────────────────────┐
│ Ranking & Scoring                   │
│ - BM25 score for each doc           │
│ - Fetch PageRank score              │
│ - Apply field boosts                │
│ - Combine: 0.7*BM25 + 0.3*PR        │
└──────────┬──────────────────────────┘
           │ [(doc_id, score), ...]
           ▼
┌─────────────────────────────────────┐
│ Sort & Filter                       │
│ - Sort by score descending          │
│ - Take top-k results                │
│ - Generate snippets                 │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│ Cache Result                        │
│ - Store in LRU cache                │
│ - TTL: 3600 seconds                 │
└──────────┬──────────────────────────┘
           │
           ▼
┌─────────────────────────────────────┐
│ Return JSON Response                │
│ {                                   │
│   results: [{                       │
│     title: "...",                   │
│     snippet: "...",                 │
│     score: 10.44,                   │
│     score_breakdown: {...}          │
│   }],                               │
│   total: 245,                       │
│   latency_ms: 12.5                  │
│ }                                   │
└─────────────────────────────────────┘
           │
           ▼
      Client Display
```

## Component Dependencies

```
main.py (Entry Point)
   │
   ├─► search_engine.py (SearchEngine)
   │   │
   │   ├─► crawler.py (Document source)
   │   │
   │   ├─► text_processor.py (Tokenization & stemming)
   │   │
   │   ├─► inverted_index.py (Indexing)
   │   │
   │   ├─► link_graph.py (PageRank)
   │   │
   │   ├─► bm25.py (Ranking)
   │   │
   │   ├─► query_parser.py (Query processing)
   │   │
   │   └─► cache.py (LRU cache)
   │
   ├─► api.py (REST API Server)
   │   └─► Flask + CORS
   │
   ├─► eval/metrics.py (Evaluation)
   │
   └─► tests/test_engine.py (Unit tests)
```

## Performance Characteristics

| Operation | Time Complexity | Space | Notes |
|-----------|-----------------|-------|-------|
| Index Build | O(n*m) | O(n*m) | n=docs, m=avg_terms |
| Search | O(df+k*log(n)) | O(k) | df=docs with term, k=top-k |
| Phrase Query | O(k*l) | O(l) | l=phrase length |
| PageRank | O(i*e) | O(n+e) | i=iterations, e=edges |
| Cache Lookup | O(1) | O(capacity) | LRU eviction |

## Scoring Components Breakdown

For a query with multiple terms and documents:

```
Final Score = (0.7 × BM25_Combined + 0.3 × PageRank × 100) × Freshness

Where:

BM25_Combined = BM25_Base 
              + 2.0 × Title_Matches 
              + 1.5 × Heading_Matches

BM25_Base = Σ(idf(term) × (k1+1) × tf / (tf + k1(1-b+b*doclen/avglen)))
          for each query term

PageRank = Authority score from link graph (0.0 to 1.0)

Freshness = Decay factor based on document age
```

## Scaling Considerations

- **Horizontal**: Shard index by document ID ranges
- **Vertical**: Increase RAM for larger index
- **Caching**: Use distributed cache (Redis)
- **Indexing**: Batch updates for efficiency
- **Search**: Parallel multi-threaded execution
