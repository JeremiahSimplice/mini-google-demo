#!/usr/bin/env python
"""Quick Start Guide - Run this to test the search engine."""

import sys
import os

print("""
╔════════════════════════════════════════════════════════════════╗
║          Mini Search Engine - Quick Start                      ║
╚════════════════════════════════════════════════════════════════╝

This guide will walk you through the key features.

STEP 1: Check your environment
""")

# Check Python version
print(f"✓ Python version: {sys.version.split()[0]}")

# Check packages
try:
    import nltk
    print("✓ NLTK installed")
    import flask
    print("✓ Flask installed")
    import numpy
    print("✓ NumPy installed")
except ImportError as e:
    print(f"✗ Missing package: {e}")
    print("  Run: pip install -r requirements.txt")
    sys.exit(1)

print("""
STEP 2: Build the search engine
""")

from src.crawler import SimpleCrawler
from src.search_engine import SearchEngine

print("Building index with 1000 sample documents...")
crawler = SimpleCrawler()
documents = crawler.generate_sample_corpus(num_docs=1000)
print(f"✓ Generated {len(documents)} documents")

engine = SearchEngine()
result = engine.build_index(documents)
print(f"✓ Index built in {result['build_time']:.2f}s")
print(f"✓ {result['stats']['num_terms']} unique terms indexed")

print("""
STEP 3: Try some searches
""")

queries = [
    "python programming",
    "machine learning",
    "web development",
    "cloud computing",
    "data science"
]

for query in queries:
    result = engine.search(query, top_k=3)
    print(f"\nQuery: '{query}'")
    print(f"  Found: {result['total']} results")
    if result['results']:
        top = result['results'][0]
        print(f"  Top: {top['title']} (score: {top['score']:.2f})")
    print(f"  Latency: {result['latency_ms']:.1f}ms")

print("""
STEP 4: Run unit tests
""")

import unittest
loader = unittest.TestLoader()
suite = loader.discover('tests', pattern='test_*.py')
runner = unittest.TextTestRunner(verbosity=0)
result = runner.run(suite)

if result.wasSuccessful():
    print(f"✓ All {result.testsRun} tests passed!")
else:
    print(f"✗ {len(result.failures)} test(s) failed")

print("""
STEP 5: What's next?

Run full evaluation:
  python eval/run_evaluation.py

Start API server:
  python main.py --mode api --port 5000

Build larger index:
  python main.py --mode build --num-docs 100000

See README.md for full documentation.

═════════════════════════════════════════════════════════════════
         Mini Search Engine - Quick Start Complete! ✓
═════════════════════════════════════════════════════════════════
""")
