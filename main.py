"""Main entry point for search engine."""

import sys
import os
import argparse
import json
import time

sys.path.insert(0, os.path.dirname(__file__))

from src.crawler import SimpleCrawler
from src.search_engine import SearchEngine
from eval.metrics import EvaluationMetrics, QueryBenchmark, AblationStudy
from src.api import create_app


def build_search_engine(num_docs: int = 10000, save_index: bool = True):
    """Build search engine from sample corpus."""
    print(f"\n{'='*60}")
    print("BUILDING SEARCH ENGINE")
    print(f"{'='*60}\n")
    
    # Generate corpus
    print(f"Generating sample corpus with {num_docs} documents...")
    crawler = SimpleCrawler()
    documents = crawler.generate_sample_corpus(num_docs=num_docs)
    print(f"✓ Generated {len(documents)} documents\n")
    
    # Build search engine
    engine = SearchEngine(index_dir='indexes')
    print("Building index...")
    build_info = engine.build_index(documents)
    print(f"✓ Index built in {build_info['build_time']:.2f}s\n")
    
    # Save index
    if save_index:
        os.makedirs('indexes', exist_ok=True)
        print("Saving index to disk...")
        engine.save_index('indexes')
        print("✓ Index saved\n")
    
    return engine


def run_evaluation(engine, num_queries: int = 20):
    """Run evaluation on search engine."""
    print(f"\n{'='*60}")
    print("EVALUATION AND BENCHMARKING")
    print(f"{'='*60}\n")
    
    # Sample queries
    queries = [
        "python programming",
        "machine learning",
        "web development",
        "data science",
        "artificial intelligence",
        "database management",
        "cloud computing",
        "cybersecurity",
        "software engineering",
        "python"
    ]
    
    # Benchmark queries
    print("Benchmarking query performance...\n")
    benchmark = QueryBenchmark()
    results = benchmark.benchmark_suite(engine, queries[:num_queries])
    
    print("Query Performance Results:")
    print(f"  Median latency: {results['aggregate']['median_ms']:.2f}ms")
    print(f"  p95 latency: {results['aggregate']['p95_ms']:.2f}ms")
    print(f"  p99 latency: {results['aggregate']['p99_ms']:.2f}ms\n")
    
    # Sample queries and evaluate
    print("Sample Search Results:")
    print("-" * 60)
    for query in queries[:5]:
        result = engine.search(query, top_k=5)
        print(f"\nQuery: '{query}'")
        print(f"  Results: {result['total']} | Latency: {result['latency_ms']:.2f}ms")
        for i, r in enumerate(result['results'][:3], 1):
            print(f"  {i}. {r['title']} (score: {r['score']:.2f})")
    
    print("\n")
    
    # Save evaluation results
    eval_results = {
        'num_queries': len(queries),
        'latency_stats': results['aggregate'],
        'individual_queries': [
            {
                'query': r['query'],
                'mean_ms': r['mean_ms'],
                'median_ms': r['median_ms'],
                'p95_ms': r['p95_ms']
            }
            for r in results['individual_results']
        ]
    }
    
    with open('eval/evaluation_results.json', 'w') as f:
        json.dump(eval_results, f, indent=2)
    
    print("✓ Evaluation results saved to eval/evaluation_results.json\n")
    
    return results


def run_tests():
    """Run unit tests."""
    print(f"\n{'='*60}")
    print("RUNNING UNIT TESTS")
    print(f"{'='*60}\n")
    
    import unittest
    
    # Load tests
    loader = unittest.TestLoader()
    suite = loader.discover('tests', pattern='test_*.py')
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


def run_api_server(port: int = 5000):
    """Run API server."""
    print(f"\n{'='*60}")
    print(f"STARTING API SERVER on port {port}")
    print(f"{'='*60}\n")
    
    app = create_app(index_dir='indexes')
    print(f"Server running at http://localhost:{port}")
    print(f"Web UI available at http://localhost:{port}/../ui/index.html\n")
    app.run(debug=True, port=port)


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description='Mini Search Engine')
    parser.add_argument('--mode', choices=['build', 'test', 'eval', 'api', 'all'],
                       default='all', help='Mode to run')
    parser.add_argument('--num-docs', type=int, default=10000,
                       help='Number of documents for corpus')
    parser.add_argument('--port', type=int, default=5000,
                       help='Port for API server')
    
    args = parser.parse_args()
    
    try:
        if args.mode in ['build', 'all']:
            engine = build_search_engine(num_docs=args.num_docs)
        else:
            engine = SearchEngine(index_dir='indexes')
            if os.path.exists('indexes/index.pkl'):
                print("Loading existing index...")
                engine.load_index('indexes')
            else:
                print("No existing index found. Building new index...")
                engine = build_search_engine(num_docs=args.num_docs)
        
        if args.mode in ['test', 'all']:
            success = run_tests()
            if not success and args.mode == 'all':
                print("⚠️  Some tests failed, but continuing...")
        
        if args.mode in ['eval', 'all']:
            run_evaluation(engine)
        
        if args.mode in ['api', 'all']:
            run_api_server(port=args.port)
    
    except KeyboardInterrupt:
        print("\n\nShutdown requested.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
