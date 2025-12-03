"""Query parser and processor module."""

import re
from typing import Dict, List, Set
from dataclasses import dataclass
from .text_processor import TextProcessor


@dataclass
class QueryOp:
    """Represents a query operation."""
    type: str  # 'term', 'phrase', 'and', 'or', 'filter'
    value: any
    field: str = 'body'


class QueryParser:
    """Parses and processes search queries."""
    
    def __init__(self, index):
        self.index = index
        self.operators = ['AND', 'OR', 'NOT']
        self.processor = TextProcessor()
    
    def parse(self, query_str: str) -> List[QueryOp]:
        """
        Parse query string into operations.
        
        Supports:
        - Simple terms: 'machine learning'
        - Phrases: '"machine learning"'
        - Operators: 'term1 AND term2', 'term1 OR term2'
        - Filters: 'site:example.com', 'intitle:python'
        """
        ops = []
        query_str = query_str.strip()
        
        # Extract filters
        filters = {}
        filter_patterns = {
            'site': r'site:(\S+)',
            'intitle': r'intitle:(\S+)',
            'url': r'url:(\S+)'
        }
        
        for filter_name, pattern in filter_patterns.items():
            matches = re.findall(pattern, query_str)
            if matches:
                filters[filter_name] = matches
                query_str = re.sub(pattern, '', query_str)
        
        # Extract phrases
        phrases = re.findall(r'"([^"]+)"', query_str)
        for phrase in phrases:
            ops.append(QueryOp(type='phrase', value=phrase))
            query_str = query_str.replace(f'"{phrase}"', '', 1)
        
        # Parse remaining terms with operators
        tokens = query_str.split()
        i = 0
        while i < len(tokens):
            token = tokens[i].upper()
            
            if token in self.operators:
                ops.append(QueryOp(type=token.lower(), value=None))
            elif token and not re.match(r'^\s*$', token):
                # Apply stemming to query terms to match indexed terms
                processed_tokens = self.processor.process(token, remove_stops=False)
                if processed_tokens:
                    ops.append(QueryOp(type='term', value=processed_tokens[0]))
            
            i += 1
        
        # Store filters in ops
        if filters:
            for filter_name, values in filters.items():
                ops.append(QueryOp(type='filter', value=(filter_name, values)))
        
        return ops
    
    def execute_query(self, ops: List[QueryOp]) -> Set[int]:
        """
        Execute query operations to get matching documents.
        
        Args:
            ops: List of parsed query operations
            
        Returns:
            Set of document IDs matching the query
        """
        result_set = None
        current_op = 'and'
        
        for op in ops:
            if op.type == 'term':
                matching_docs = self.index.get_documents_with_term(op.value)
                
                if result_set is None:
                    result_set = matching_docs
                elif current_op == 'and':
                    result_set = result_set.intersection(matching_docs)
                elif current_op == 'or':
                    result_set = result_set.union(matching_docs)
                elif current_op == 'not':
                    result_set = result_set.difference(matching_docs)
            
            elif op.type == 'phrase':
                matching_docs = self._find_phrase_matches(op.value)
                
                if result_set is None:
                    result_set = matching_docs
                elif current_op == 'and':
                    result_set = result_set.intersection(matching_docs)
                elif current_op == 'or':
                    result_set = result_set.union(matching_docs)
            
            elif op.type in self.operators:
                current_op = op.type
        
        return result_set or set()
    
    def _find_phrase_matches(self, phrase: str) -> Set[int]:
        """Find documents containing a phrase."""
        tokens = self.processor.process(phrase, remove_stops=False)
        if not tokens:
            return set()
        
        # Get documents containing first token
        docs = self.index.get_documents_with_term(tokens[0])
        
        # Filter for documents containing all tokens in order
        matching = set()
        for doc_id in docs:
            if self._doc_contains_phrase(doc_id, tokens):
                matching.add(doc_id)
        
        return matching
    
    def _doc_contains_phrase(self, doc_id: int, tokens: List[str]) -> bool:
        """Check if document contains phrase in order."""
        postings_list = [self.index.get_postings(token) for token in tokens]
        
        for posting in postings_list[0]:
            if posting.doc_id != doc_id:
                continue
            
            positions = set(posting.positions)
            
            for i in range(1, len(tokens)):
                next_postings = [p for p in postings_list[i] if p.doc_id == doc_id]
                if not next_postings:
                    break
                
                next_positions = set(p for posting_entry in next_postings 
                                   for p in posting_entry.positions)
                
                # Check if positions are consecutive
                positions = {pos + 1 for pos in positions if pos + 1 in next_positions}
                
                if not positions:
                    break
            else:
                return True
        
        return False


class QueryExpander:
    """Expands queries with synonyms and related terms."""
    
    def __init__(self):
        self.synonyms = {
            'machine learning': ['ml', 'deep learning', 'neural networks'],
            'python': ['py', 'programming language'],
            'web': ['internet', 'world wide web'],
            'data': ['information', 'dataset'],
            'api': ['application programming interface', 'endpoint']
        }
    
    def expand_query(self, terms: List[str]) -> List[str]:
        """Expand query terms with synonyms."""
        expanded = list(terms)
        
        for term in terms:
            if term in self.synonyms:
                expanded.extend(self.synonyms[term])
        
        return expanded
