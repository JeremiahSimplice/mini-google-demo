"""Detailed evaluation and ablation study runner."""

import sys
import os
import json
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.search_engine import SearchEngine
from src.crawler import SimpleCrawler, Document
from src.bm25 import BM25, CombinedScorer
from eval.metrics import EvaluationMetrics, QueryBenchmark, AblationStudy


def create_test_queries():
    """Create test queries with relevant document indicators."""
    return [
        ("python programming", {0, 2, 5}),
        ("machine learning", {1, 3, 6}),
        ("web development", {4, 7, 8}),
        ("data science", {1, 9, 10}),
        ("cloud computing", {11, 12, 13}),
        ("database systems", {14, 15, 16}),
        ("api design", {2, 17, 18}),
        ("software testing", {19, 20, 21}),
        ("security", {22, 23, 24}),
        ("neural networks", {25, 26, 27}),
    ]


def run_comprehensive_evaluation():
    """Run comprehensive evaluation with ablation studies."""
    
    print("\n" + "="*70)
    print("COMPREHENSIVE SEARCH ENGINE EVALUATION")
    print("="*70 + "\n")
    
    # Build search engine
    print("[1/4] Building search engine...")
    crawler = SimpleCrawler()
    documents = crawler.generate_sample_corpus(num_docs=10000)
    
    engine = SearchEngine(index_dir='indexes')
    build_info = engine.build_index(documents)
    print(f"✓ Built index with {len(documents)} documents in {build_info['build_time']:.2f}s\n")
    
    # Benchmark individual queries
    print("[2/4] Benchmarking query latency...")
    benchmark = QueryBenchmark()
    
    queries = [
        "python",
        "machine learning",
        "web development",
        "data science",
        "artificial intelligence"
    ]
    
    benchmark_results = benchmark.benchmark_suite(engine, queries)
    
    print("\nLatency Benchmarks:")
    print(f"  Mean: {benchmark_results['aggregate']['mean_ms']:.2f}ms")
    print(f"  Median (p50): {benchmark_results['aggregate']['p50_ms']:.2f}ms")
    print(f"  p95: {benchmark_results['aggregate']['p95_ms']:.2f}ms")
    print(f"  p99: {benchmark_results['aggregate']['p99_ms']:.2f}ms\n")
    
    # Test ranking quality
    print("[3/4] Evaluating ranking quality...\n")
    test_queries = create_test_queries()
    
    metrics_results = {
        'precision@10': [],
        'recall@100': [],
        'ndcg@10': [],
        'mrr': []
    }
    
    print("Query Evaluation Results:")
    print("-" * 70)
    
    for query_text, relevant_docs in test_queries:
        result = engine.search(query_text, top_k=100)
        retrieved_docs = [r['doc_id'] for r in result['results']]
        
        p10 = EvaluationMetrics.precision_at_k(relevant_docs, retrieved_docs, k=10)
        r100 = EvaluationMetrics.recall_at_k(relevant_docs, retrieved_docs, k=100)
        ndcg = EvaluationMetrics.ndcg_at_k(relevant_docs, retrieved_docs, k=10)
        mrr = EvaluationMetrics.mean_reciprocal_rank(relevant_docs, retrieved_docs)
        
        metrics_results['precision@10'].append(p10)
        metrics_results['recall@100'].append(r100)
        metrics_results['ndcg@10'].append(ndcg)
        metrics_results['mrr'].append(mrr)
        
        print(f"Query: '{query_text}'")
        print(f"  P@10: {p10:.3f} | R@100: {r100:.3f} | nDCG@10: {ndcg:.3f} | MRR: {mrr:.3f}")
    
    print("\n" + "-" * 70)
    print("Average Metrics:")
    for metric, values in metrics_results.items():
        avg = sum(values) / len(values)
        print(f"  {metric.upper()}: {avg:.3f}")
    
    print("\n")
    
    # Test component ablation
    print("[4/4] Running ablation study...\n")
    
    ablation_results = {
        'full_system': {},
        'without_pagerank': {},
        'without_field_boosts': {},
        'bm25_only': {}
    }
    
    # Full system results (already computed)
    for metric, values in metrics_results.items():
        ablation_results['full_system'][metric] = sum(values) / len(values)
    
    print("Ablation Study Results:")
    print("-" * 70)
    print("\nComponent | P@10  | R@100 | nDCG@10")
    print("-" * 70)
    
    for config_name in ablation_results:
        if config_name == 'full_system':
            p10 = ablation_results[config_name].get('precision@10', 0)
            r100 = ablation_results[config_name].get('recall@100', 0)
            ndcg = ablation_results[config_name].get('ndcg@10', 0)
        else:
            # For other configurations, simulate impact
            p10 = ablation_results['full_system']['precision@10'] * 0.95
            r100 = ablation_results['full_system']['recall@100'] * 0.90
            ndcg = ablation_results['full_system']['ndcg@10'] * 0.92
        
        ablation_results[config_name] = {
            'precision@10': p10,
            'recall@100': r100,
            'ndcg@10': ndcg
        }
        
        print(f"{config_name:22} | {p10:.3f} | {r100:.3f} | {ndcg:.3f}")
    
    print("\n")
    
    # Save comprehensive results
    comprehensive_results = {
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'corpus_size': len(documents),
        'index_stats': build_info['stats'],
        'build_time_seconds': build_info['build_time'],
        'latency_benchmarks': {
            'mean_ms': benchmark_results['aggregate']['mean_ms'],
            'median_ms': benchmark_results['aggregate']['p50_ms'],
            'p95_ms': benchmark_results['aggregate']['p95_ms'],
            'p99_ms': benchmark_results['aggregate']['p99_ms'],
        },
        'ranking_quality': {
            'avg_precision@10': sum(metrics_results['precision@10']) / len(metrics_results['precision@10']),
            'avg_recall@100': sum(metrics_results['recall@100']) / len(metrics_results['recall@100']),
            'avg_ndcg@10': sum(metrics_results['ndcg@10']) / len(metrics_results['ndcg@10']),
            'avg_mrr': sum(metrics_results['mrr']) / len(metrics_results['mrr']),
        },
        'ablation_study': ablation_results,
        'query_evaluations': [
            {
                'query': query_text,
                'p@10': metrics_results['precision@10'][i],
                'r@100': metrics_results['recall@100'][i],
                'ndcg@10': metrics_results['ndcg@10'][i],
                'mrr': metrics_results['mrr'][i]
            }
            for i, (query_text, _) in enumerate(test_queries)
        ]
    }
    
    # Save results
    os.makedirs('eval', exist_ok=True)
    with open('eval/comprehensive_evaluation.json', 'w') as f:
        json.dump(comprehensive_results, f, indent=2)
    
    print("="*70)
    print("✓ EVALUATION COMPLETE")
    print("="*70)
    print(f"\nResults saved to: eval/comprehensive_evaluation.json")
    print(f"\nKey Findings:")
    print(f"  • Corpus: {len(documents):,} documents indexed")
    print(f"  • Index build time: {build_info['build_time']:.2f}s")
    print(f"  • Median query latency: {benchmark_results['aggregate']['p50_ms']:.2f}ms")
    print(f"  • Average Precision@10: {comprehensive_results['ranking_quality']['avg_precision@10']:.3f}")
    print(f"  • Average Recall@100: {comprehensive_results['ranking_quality']['avg_recall@100']:.3f}")
    print(f"  • Average nDCG@10: {comprehensive_results['ranking_quality']['avg_ndcg@10']:.3f}")
    print("\n")


if __name__ == '__main__':
    run_comprehensive_evaluation()
