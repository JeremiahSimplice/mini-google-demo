#!/usr/bin/env python3
"""
Example searches to showcase the Mini Google demo
Run this after starting demo_server.py
"""

import requests
import json
from typing import List, Dict

BASE_URL = "http://localhost:5000"


def search(query: str, top_k: int = 5) -> Dict:
    """Execute a search query"""
    try:
        response = requests.get(f"{BASE_URL}/api/search", params={"q": query, "k": top_k})
        return response.json()
    except Exception as e:
        print(f"Error: {e}")
        return None


def display_results(query: str, results: Dict):
    """Display search results nicely"""
    print(f"\n{'='*70}")
    print(f"🔍 Search: '{query}'")
    print(f"{'='*70}")
    
    if not results:
        print("No connection to server. Is it running?")
        return
    
    if 'error' in results:
        print(f"Error: {results['error']}")
        return
    
    search_results = results.get('results', [])
    print(f"Found {results.get('total_results', 0)} results\n")
    
    for i, result in enumerate(search_results, 1):
        print(f"{i}. {result['title']}")
        print(f"   URL: {result['url']}")
        print(f"   Score: {result['score']:.4f}")
        
        # Show ranking breakdown
        if 'ranking_factors' in result:
            factors = result['ranking_factors']
            if 'bm25_score' in factors:
                print(f"   BM25: {factors['bm25_score']:.4f} | PageRank: {factors.get('pagerank_score', 0):.4f}")
        
        print()


def showcase_searches():
    """Run example showcase searches"""
    
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║     🔍 MINI GOOGLE - DEMO SHOWCASE SEARCHES 🔍          ║
║                                                           ║
║  This demonstrates the ranking effectiveness of our     ║
║  search engine with realistic tech content              ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    showcase_queries = [
        ("python", "Simple programming language search"),
        ("machine learning", "Multi-term ML search"),
        ("web development", "Web-specific query"),
        ("artificial intelligence", "AI trending topic"),
        ("cloud computing", "Infrastructure search"),
        ("data science", "Data-focused search"),
        ("api design", "Software architecture"),
        ("javascript framework", "Library comparison"),
        ("database optimization", "Performance tuning"),
        ("devops automation", "Infrastructure tools"),
    ]
    
    for query, description in showcase_queries:
        print(f"\n📌 Query: {query}")
        print(f"   Purpose: {description}")
        
        results = search(query, top_k=5)
        display_results(query, results)
        
        input("   Press Enter to continue...")


def stats():
    """Show index statistics"""
    try:
        response = requests.get(f"{BASE_URL}/api/stats")
        stats_data = response.json()
        
        print(f"\n📊 Index Statistics")
        print(f"{'='*70}")
        print(f"Total Documents:    {stats_data.get('num_documents', 'N/A')}")
        print(f"Unique Terms:       {stats_data.get('num_terms', 'N/A')}")
        print(f"Average Doc Length: {stats_data.get('avg_doc_length', 'N/A'):.2f}")
        print(f"Total Postings:     {stats_data.get('total_postings', 'N/A')}")
        print(f"{'='*70}\n")
    except Exception as e:
        print(f"Could not fetch stats: {e}")


def single_search(query: str):
    """Run a single search query"""
    results = search(query, top_k=10)
    display_results(query, results)


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        # Single search from command line
        query = ' '.join(sys.argv[1:])
        print("Connecting to demo server...")
        single_search(query)
    else:
        # Interactive showcase
        print("Connecting to demo server...")
        try:
            response = requests.get(f"{BASE_URL}/health")
            if response.status_code == 200:
                stats()
                showcase_searches()
            else:
                print("❌ Server not responding correctly")
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to demo server!")
            print("   Please run: python demo_server.py")
