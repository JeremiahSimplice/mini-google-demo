"""Search engine core module."""

import time
import sys
import os
from typing import Dict, List, Set, Tuple, Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.inverted_index import InvertedIndex
from src.link_graph import LinkGraph
from src.text_processor import TextProcessor
from src.crawler import SimpleCrawler, Document
from src.bm25 import BM25, CombinedScorer
from src.query_parser import QueryParser, QueryExpander
from src.cache import QueryCache


class SearchEngine:
    """Main search engine class."""
    
    def __init__(self, index_dir: str = 'indexes'):
        """Initialize search engine."""
        self.index = InvertedIndex()
        self.link_graph = None
        self.text_processor = TextProcessor()
        self.query_parser = None
        self.query_expander = QueryExpander()
        self.scorer = None
        self.query_cache = QueryCache(max_size=1000, ttl=3600)
        self.index_dir = index_dir
        self.documents = {}  # doc_id -> Document
        self.url_to_id = {}  # url -> doc_id
    
    def build_index(self, documents: List[Document], compute_pagerank: bool = True):
        """
        Build index from documents.
        
        Args:
            documents: List of Document objects
            compute_pagerank: Whether to compute PageRank
        """
        print(f"Building index from {len(documents)} documents...")
        start_time = time.time()
        
        self.link_graph = LinkGraph(len(documents))
        
        # Index documents
        for doc_id, doc in enumerate(documents):
            self.documents[doc_id] = doc
            self.url_to_id[doc.url] = doc_id
            
            # Process text
            title_tokens = self.text_processor.process(doc.title)
            body_tokens = self.text_processor.process(doc.body)
            heading_tokens = [self.text_processor.process(h) for h in doc.headings]
            
            # Add to index
            metadata = {
                'url': doc.url,
                'title': doc.title,
                'timestamp': doc.timestamp,
                'length': len(doc.body)
            }
            
            self.index.add_document(doc_id, metadata, title_tokens, heading_tokens, body_tokens)
            
            # Build link graph
            for link in doc.links:
                if link in self.url_to_id:
                    target_id = self.url_to_id[link]
                    self.link_graph.add_link(doc_id, target_id)
        
        # Compute PageRank
        if compute_pagerank:
            print("Computing PageRank...")
            self.link_graph.compute_pagerank()
        
        # Initialize query components
        self.query_parser = QueryParser(self.index)
        self.scorer = CombinedScorer(self.index, self.link_graph)
        
        build_time = time.time() - start_time
        stats = self.index.get_index_stats()
        print(f"Index built in {build_time:.2f}s")
        print(f"Stats: {stats}")
        
        return {
            'build_time': build_time,
            'stats': stats
        }
    
    def search(self, query: str, top_k: int = 10, use_cache: bool = True) -> Dict:
        """
        Search for documents.
        
        Args:
            query: Query string
            top_k: Number of top results to return
            use_cache: Whether to use query cache
            
        Returns:
            Dictionary with results and metadata
        """
        start_time = time.time()
        cache_key = f"{query}:{top_k}"
        
        # Check cache
        if use_cache:
            cached = self.query_cache.get(cache_key)
            if cached:
                cached['from_cache'] = True
                return cached
        
        # Parse query
        query_ops = self.query_parser.parse(query)
        query_terms = [op.value for op in query_ops if op.type == 'term']
        
        # Execute query
        matching_docs = self.query_parser.execute_query(query_ops)
        
        if not matching_docs:
            return {
                'query': query,
                'results': [],
                'total': 0,
                'latency_ms': (time.time() - start_time) * 1000,
                'from_cache': False
            }
        
        # Score results
        scored_results = []
        for doc_id in matching_docs:
            score_breakdown = self.scorer.score(doc_id, query_terms)
            doc = self.documents[doc_id]
            
            scored_results.append({
                'doc_id': doc_id,
                'url': doc.url,
                'title': doc.title,
                'snippet': self._generate_snippet(doc.body, query_terms),
                'score': score_breakdown['final_score'],
                'score_breakdown': score_breakdown
            })
        
        # Sort by score
        scored_results.sort(key=lambda x: x['score'], reverse=True)
        top_results = scored_results[:top_k]
        
        result = {
            'query': query,
            'results': top_results,
            'total': len(scored_results),
            'latency_ms': (time.time() - start_time) * 1000,
            'from_cache': False
        }
        
        # Cache result
        if use_cache:
            self.query_cache.put(cache_key, result)
        
        return result
    
    def _generate_snippet(self, text: str, query_terms: List[str], length: int = 150) -> str:
        """Generate snippet around query terms."""
        text = text.replace('\n', ' ')
        
        # Find first occurrence of any query term
        min_pos = len(text)
        for term in query_terms:
            pos = text.lower().find(term.lower())
            if pos >= 0:
                min_pos = min(min_pos, pos)
        
        # Extract snippet around the term
        start = max(0, min_pos - 50)
        end = min(len(text), start + length)
        
        snippet = text[start:end].strip()
        if start > 0:
            snippet = '...' + snippet
        if end < len(text):
            snippet = snippet + '...'
        
        return snippet
    
    def get_document(self, doc_id: int) -> Optional[Dict]:
        """Get full document by ID."""
        if doc_id not in self.documents:
            return None
        
        doc = self.documents[doc_id]
        return {
            'doc_id': doc_id,
            'url': doc.url,
            'title': doc.title,
            'body': doc.body,
            'headings': doc.headings,
            'links': doc.links,
            'timestamp': doc.timestamp
        }
    
    def get_stats(self) -> Dict:
        """Get search engine statistics."""
        return {
            'index_stats': self.index.get_index_stats(),
            'cache_stats': self.query_cache.get_stats(),
            'documents_indexed': len(self.documents)
        }
    
    def save_index(self, filepath: str):
        """Save index to file."""
        self.index.save(filepath + '/index.pkl')
        self.link_graph.save(filepath + '/graph.pkl')
    
    def load_index(self, filepath: str):
        """Load index from file."""
        self.index.load(filepath + '/index.pkl')
        self.link_graph = LinkGraph(self.index.get_document_count())
        self.link_graph.load(filepath + '/graph.pkl')
        self.query_parser = QueryParser(self.index)
        self.scorer = CombinedScorer(self.index, self.link_graph)
