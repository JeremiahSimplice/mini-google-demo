"""LRU Cache and query caching module."""

from collections import OrderedDict
from typing import Any, Dict, Optional
import time


class LRUCache:
    """Least Recently Used (LRU) cache implementation."""
    
    def __init__(self, capacity: int = 1000):
        """
        Initialize LRU cache.
        
        Args:
            capacity: Maximum number of entries
        """
        self.capacity = capacity
        self.cache = OrderedDict()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if key not in self.cache:
            return None
        
        # Move to end (most recently used)
        self.cache.move_to_end(key)
        return self.cache[key]
    
    def put(self, key: str, value: Any):
        """Put value in cache."""
        if key in self.cache:
            self.cache.move_to_end(key)
        elif len(self.cache) >= self.capacity:
            # Remove least recently used
            self.cache.popitem(last=False)
        
        self.cache[key] = value
    
    def clear(self):
        """Clear cache."""
        self.cache.clear()
    
    def get_stats(self) -> Dict:
        """Get cache statistics."""
        return {
            'capacity': self.capacity,
            'size': len(self.cache),
            'keys': list(self.cache.keys())
        }


class QueryCache:
    """Caches query results for fast retrieval."""
    
    def __init__(self, max_size: int = 1000, ttl: int = 3600):
        """
        Initialize query cache.
        
        Args:
            max_size: Maximum number of cached queries
            ttl: Time-to-live in seconds
        """
        self.cache = LRUCache(capacity=max_size)
        self.ttl = ttl
        self.timestamps = {}  # key -> insertion time
    
    def get(self, query_key: str) -> Optional[Any]:
        """Get cached query results."""
        if query_key not in self.cache.cache:
            return None
        
        # Check expiration
        if time.time() - self.timestamps[query_key] > self.ttl:
            self.cache.cache.pop(query_key, None)
            self.timestamps.pop(query_key, None)
            return None
        
        return self.cache.get(query_key)
    
    def put(self, query_key: str, results: Any):
        """Cache query results."""
        self.cache.put(query_key, results)
        self.timestamps[query_key] = time.time()
    
    def clear(self):
        """Clear cache."""
        self.cache.clear()
        self.timestamps.clear()
    
    def get_stats(self) -> Dict:
        """Get cache statistics."""
        return {
            'ttl': self.ttl,
            'cache_stats': self.cache.get_stats(),
            'total_entries': len(self.timestamps)
        }
