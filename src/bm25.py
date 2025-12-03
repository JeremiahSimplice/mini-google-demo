"""BM25 ranking and scoring module."""

import math
from typing import Dict, List, Set
from collections import Counter


class BM25:
    """BM25 ranking function implementation."""
    
    def __init__(self, index, k1: float = 1.5, b: float = 0.75):
        """
        Initialize BM25 scorer.
        
        Args:
            index: InvertedIndex instance
            k1: Term frequency saturation parameter
            b: Length normalization parameter
        """
        self.index = index
        self.k1 = k1
        self.b = b
        self.doc_count = index.get_document_count()
        
        # Calculate average document length
        doc_lengths = index.doc_lengths.values()
        self.avg_doc_length = sum(doc_lengths) / len(doc_lengths) if doc_lengths else 0
    
    def idf(self, term: str) -> float:
        """Calculate inverse document frequency."""
        postings = self.index.get_postings(term)
        df = len(postings)
        
        if df == 0:
            return 0
        
        idf = math.log((self.doc_count - df + 0.5) / (df + 0.5) + 1)
        return idf
    
    def score_doc(self, doc_id: int, terms: List[str]) -> float:
        """
        Calculate BM25 score for a document given a list of query terms.
        
        Args:
            doc_id: Document ID
            terms: List of query terms
            
        Returns:
            BM25 score
        """
        score = 0.0
        doc_length = self.index.get_doc_length(doc_id)
        
        for term in terms:
            postings = self.index.get_postings(term)
            posting = next((p for p in postings if p.doc_id == doc_id), None)
            
            if posting is None:
                continue
            
            idf = self.idf(term)
            tf = posting.tf
            
            # BM25 formula
            numerator = idf * tf * (self.k1 + 1)
            denominator = tf + self.k1 * (1 - self.b + self.b * (doc_length / self.avg_doc_length))
            
            score += numerator / denominator
        
        return score
    
    def score_field(self, doc_id: int, field: str, terms: List[str], boost: float = 1.0) -> float:
        """
        Score a specific field of a document.
        
        Args:
            doc_id: Document ID
            field: Field name ('title', 'headings', 'body')
            terms: List of query terms
            boost: Field boost multiplier
            
        Returns:
            Boosted BM25 score
        """
        return boost * self.score_doc(doc_id, terms)


class CombinedScorer:
    """Combines multiple scoring components."""
    
    def __init__(self, index, link_graph, bm25_weight: float = 0.7, pagerank_weight: float = 0.3):
        """
        Initialize combined scorer.
        
        Args:
            index: InvertedIndex instance
            link_graph: LinkGraph instance
            bm25_weight: Weight for BM25 score
            pagerank_weight: Weight for PageRank score
        """
        self.index = index
        self.link_graph = link_graph
        self.bm25 = BM25(index)
        self.bm25_weight = bm25_weight
        self.pagerank_weight = pagerank_weight
    
    def score(self, doc_id: int, query_terms: List[str], 
             title_boost: float = 2.0, heading_boost: float = 1.5, 
             freshness_decay: float = 1.0) -> Dict:
        """
        Calculate combined score with components breakdown.
        
        Args:
            doc_id: Document ID
            query_terms: List of query terms
            title_boost: Boost for matches in title
            heading_boost: Boost for matches in headings
            freshness_decay: Freshness score (0-1)
            
        Returns:
            Dictionary with score breakdown
        """
        # BM25 score
        bm25_base = self.bm25.score_doc(doc_id, query_terms)
        
        # Field-boosted scores
        title_score = self._score_field(doc_id, 'title', query_terms) * title_boost
        heading_score = self._score_field(doc_id, 'headings', query_terms) * heading_boost
        
        # Combined BM25
        combined_bm25 = bm25_base + title_score + heading_score
        
        # PageRank score
        pagerank = self.link_graph.get_pagerank(doc_id)
        
        # Freshness component
        freshness = freshness_decay
        
        # Final score
        final_score = (self.bm25_weight * combined_bm25 + 
                      self.pagerank_weight * pagerank * 100) * freshness
        
        return {
            'final_score': final_score,
            'bm25': bm25_base,
            'title_boost': title_score,
            'heading_boost': heading_score,
            'pagerank': pagerank,
            'freshness': freshness
        }
    
    def _score_field(self, doc_id: int, field: str, terms: List[str]) -> float:
        """Score terms in a specific field."""
        score = 0.0
        field_index = self.index.field_indexes.get(field, {})
        
        for term in terms:
            if doc_id in field_index.get(term, []):
                score += self.bm25.idf(term)
        
        return score
