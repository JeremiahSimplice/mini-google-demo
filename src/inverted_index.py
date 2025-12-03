"""Inverted index and document storage module."""

import json
import pickle
from typing import Dict, List, Set, Tuple
from collections import defaultdict
import os


class PostingEntry:
    """Represents a posting in the inverted index."""
    
    def __init__(self, doc_id: int, tf: int = 1, positions: List[int] = None):
        self.doc_id = doc_id
        self.tf = tf
        self.positions = positions or []
    
    def to_dict(self):
        return {'doc_id': self.doc_id, 'tf': self.tf, 'positions': self.positions}


class InvertedIndex:
    """Builds and maintains an inverted index."""
    
    def __init__(self):
        self.index = defaultdict(list)  # term -> List[PostingEntry]
        self.doc_metadata = {}  # doc_id -> metadata
        self.doc_id_counter = 0
        self.doc_lengths = {}  # doc_id -> token count
        self.field_indexes = {
            'title': defaultdict(list),
            'headings': defaultdict(list),
            'body': defaultdict(list)
        }
    
    def add_document(self, doc_id: int, metadata: Dict, title_tokens: List[str],
                    heading_tokens: List[List[str]], body_tokens: List[str]):
        """Add a document to the index."""
        self.doc_id_counter = max(self.doc_id_counter, doc_id + 1)
        self.doc_metadata[doc_id] = metadata
        self.doc_lengths[doc_id] = len(body_tokens)
        
        # Index title
        self._index_field(doc_id, title_tokens, 'title')
        
        # Index headings
        for heading in heading_tokens:
            self._index_field(doc_id, heading, 'headings')
        
        # Index body
        self._index_field(doc_id, body_tokens, 'body')
    
    def _index_field(self, doc_id: int, tokens: List[str], field: str):
        """Index tokens from a specific field."""
        term_positions = {}
        
        for position, term in enumerate(tokens):
            if term not in term_positions:
                term_positions[term] = []
            term_positions[term].append(position)
        
        # Add to general index
        for term, positions in term_positions.items():
            existing = next((p for p in self.index[term] if p.doc_id == doc_id), None)
            if existing:
                existing.tf += len(positions)
                existing.positions.extend(positions)
            else:
                self.index[term].append(PostingEntry(doc_id, len(positions), positions))
            
            # Add to field index
            self.field_indexes[field][term].append(doc_id)
    
    def get_postings(self, term: str) -> List[PostingEntry]:
        """Get postings for a term."""
        return self.index.get(term, [])
    
    def get_documents_with_term(self, term: str) -> Set[int]:
        """Get all document IDs containing a term."""
        return {p.doc_id for p in self.index.get(term, [])}
    
    def get_document_count(self) -> int:
        """Get total number of indexed documents."""
        return len(self.doc_metadata)
    
    def get_metadata(self, doc_id: int) -> Dict:
        """Get metadata for a document."""
        return self.doc_metadata.get(doc_id, {})
    
    def get_doc_length(self, doc_id: int) -> int:
        """Get token count for a document."""
        return self.doc_lengths.get(doc_id, 0)
    
    def get_all_terms(self) -> Set[str]:
        """Get all indexed terms."""
        return set(self.index.keys())
    
    def save(self, filepath: str):
        """Save index to file."""
        with open(filepath, 'wb') as f:
            pickle.dump({
                'index': self.index,
                'doc_metadata': self.doc_metadata,
                'doc_lengths': self.doc_lengths,
                'field_indexes': self.field_indexes,
                'doc_id_counter': self.doc_id_counter
            }, f)
    
    def load(self, filepath: str):
        """Load index from file."""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.index = data['index']
            self.doc_metadata = data['doc_metadata']
            self.doc_lengths = data['doc_lengths']
            self.field_indexes = data['field_indexes']
            self.doc_id_counter = data['doc_id_counter']
    
    def get_index_stats(self) -> Dict:
        """Get index statistics."""
        return {
            'num_documents': len(self.doc_metadata),
            'num_terms': len(self.index),
            'avg_doc_length': sum(self.doc_lengths.values()) / len(self.doc_lengths) if self.doc_lengths else 0,
            'total_postings': sum(len(postings) for postings in self.index.values())
        }
