#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main entry point for Mini Google search engine.

For live server with web UI, run:
    python demo_server.py

For alternative server setup, run:
    python run_server.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.search_engine import SearchEngine
from src.crawler import SimpleCrawler


def main():
    """Simple example of using the search engine programmatically."""
    print("Mini Google Search Engine\n")
    
    # Build a small index for demonstration
    print("Generating sample corpus...")
    crawler = SimpleCrawler()
    documents = crawler.generate_sample_corpus(num_docs=100)
    
    print(f"Building index from {len(documents)} documents...")
    engine = SearchEngine()
    engine.build_index(documents)
    
    # Example search
    query = "python programming"
    print(f"\nSearching for: '{query}'")
    results = engine.search(query, top_k=5)
    
    print(f"\nFound {results['total']} results in {results['latency_ms']:.2f}ms\n")
    
    for i, result in enumerate(results['results'], 1):
        print(f"{i}. {result['title']}")
        print(f"   URL: {result['url']}")
        print(f"   Score: {result['score']:.4f}\n")


if __name__ == '__main__':
    main()
