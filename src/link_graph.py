"""Link graph and PageRank computation module."""

import numpy as np
from typing import Dict, List, Set, Tuple
import pickle


class LinkGraph:
    """Represents the web graph for PageRank computation."""
    
    def __init__(self, num_docs: int):
        self.num_docs = num_docs
        self.outlinks = {}  # doc_id -> List[target_doc_id]
        self.inlinks = {}  # doc_id -> List[source_doc_id]
        self.pagerank = {}  # doc_id -> float
        
        for i in range(num_docs):
            self.outlinks[i] = []
            self.inlinks[i] = []
            self.pagerank[i] = 1.0 / num_docs
    
    def add_link(self, source_doc_id: int, target_doc_id: int):
        """Add a link from source to target document."""
        if source_doc_id < self.num_docs and target_doc_id < self.num_docs:
            if target_doc_id not in self.outlinks[source_doc_id]:
                self.outlinks[source_doc_id].append(target_doc_id)
            if source_doc_id not in self.inlinks[target_doc_id]:
                self.inlinks[target_doc_id].append(source_doc_id)
    
    def compute_pagerank(self, iterations: int = 20, damping_factor: float = 0.85) -> Dict[int, float]:
        """
        Compute PageRank scores using power iteration.
        
        Args:
            iterations: Number of power iterations
            damping_factor: Damping factor (default 0.85)
            
        Returns:
            Dictionary mapping doc_id to PageRank score
        """
        # Initialize ranks
        ranks = np.ones(self.num_docs) / self.num_docs
        dangling = []
        
        # Find dangling nodes (no outlinks)
        for doc_id in range(self.num_docs):
            if len(self.outlinks[doc_id]) == 0:
                dangling.append(doc_id)
        
        dangling_set = set(dangling)
        dangling_rank = 1.0 / self.num_docs
        
        # Power iteration
        for _ in range(iterations):
            new_ranks = np.zeros(self.num_docs)
            
            # Contribution from dangling nodes
            dangling_sum = np.sum(ranks[dangling])
            
            for doc_id in range(self.num_docs):
                # Teleportation term
                new_ranks[doc_id] = (1 - damping_factor) / self.num_docs
                
                # Dangling node contribution
                new_ranks[doc_id] += damping_factor * dangling_rank * dangling_sum
                
                # Inlink contribution
                for source_id in self.inlinks[doc_id]:
                    if len(self.outlinks[source_id]) > 0:
                        new_ranks[doc_id] += damping_factor * ranks[source_id] / len(self.outlinks[source_id])
            
            ranks = new_ranks
            # Normalize
            ranks = ranks / np.sum(ranks)
        
        # Store results
        for doc_id in range(self.num_docs):
            self.pagerank[doc_id] = float(ranks[doc_id])
        
        return self.pagerank
    
    def get_pagerank(self, doc_id: int) -> float:
        """Get PageRank score for a document."""
        return self.pagerank.get(doc_id, 1.0 / self.num_docs)
    
    def get_outlinks(self, doc_id: int) -> List[int]:
        """Get outgoing links for a document."""
        return self.outlinks.get(doc_id, [])
    
    def get_inlinks(self, doc_id: int) -> List[int]:
        """Get incoming links to a document."""
        return self.inlinks.get(doc_id, [])
    
    def save(self, filepath: str):
        """Save link graph to file."""
        with open(filepath, 'wb') as f:
            pickle.dump({
                'num_docs': self.num_docs,
                'outlinks': self.outlinks,
                'inlinks': self.inlinks,
                'pagerank': self.pagerank
            }, f)
    
    def load(self, filepath: str):
        """Load link graph from file."""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.num_docs = data['num_docs']
            self.outlinks = data['outlinks']
            self.inlinks = data['inlinks']
            self.pagerank = data['pagerank']
