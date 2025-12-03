"""Configuration file for search engine."""

# Index Configuration
INDEX_CONFIG = {
    'corpus_size': 100000,          # Target corpus size
    'duplicate_removal': True,      # Enable deduplication
    'persistent_storage': True,     # Save to disk
}

# Text Processing Configuration
TEXT_CONFIG = {
    'lowercase': True,
    'remove_punctuation': True,
    'remove_stopwords': True,
    'apply_stemming': True,
    'min_token_length': 1,
}

# BM25 Parameters
BM25_CONFIG = {
    'k1': 1.5,                      # Term frequency saturation
    'b': 0.75,                      # Length normalization
    'title_boost': 2.0,             # Title field boost
    'heading_boost': 1.5,           # Heading field boost
    'body_boost': 1.0,              # Body field boost
}

# PageRank Configuration
PAGERANK_CONFIG = {
    'iterations': 20,               # Power iteration steps
    'damping_factor': 0.85,         # Damping factor
    'tolerance': 1e-6,              # Convergence tolerance
}

# Scoring Configuration
SCORING_CONFIG = {
    'bm25_weight': 0.7,             # BM25 component weight
    'pagerank_weight': 0.3,         # PageRank component weight
    'freshness_decay': 1.0,         # Freshness decay rate
}

# Cache Configuration
CACHE_CONFIG = {
    'max_size': 1000,               # Max cached queries
    'ttl_seconds': 3600,            # Time-to-live
}

# API Configuration
API_CONFIG = {
    'host': '0.0.0.0',
    'port': 5000,
    'debug': False,
    'cors_enabled': True,
    'max_results': 100,
    'default_top_k': 10,
}

# Query Configuration
QUERY_CONFIG = {
    'support_operators': True,      # Support AND, OR, NOT
    'support_phrases': True,        # Support "phrase" queries
    'support_filters': True,        # Support site:, intitle:
    'expand_synonyms': True,        # Expand with synonyms
    'spelling_correction': True,    # Correct misspellings
}

# Evaluation Configuration
EVAL_CONFIG = {
    'num_queries': 20,
    'top_k': [10, 100],
    'metrics': ['precision', 'recall', 'ndcg', 'mrr'],
    'latency_percentiles': [50, 95, 99],
}
