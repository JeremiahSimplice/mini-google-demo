"""Evaluation metrics and benchmarking module."""

import time
from typing import Dict, List, Set, Tuple
import numpy as np


class EvaluationMetrics:
    """Computes evaluation metrics for search results."""
    
    @staticmethod
    def precision_at_k(relevant: Set[int], retrieved: List[int], k: int = 10) -> float:
        """
        Calculate Precision@k.
        
        Args:
            relevant: Set of relevant document IDs
            retrieved: List of retrieved document IDs (ordered by rank)
            k: Cutoff rank
            
        Returns:
            Precision@k score
        """
        retrieved_k = set(retrieved[:k])
        if len(retrieved_k) == 0:
            return 0.0
        return len(relevant.intersection(retrieved_k)) / len(retrieved_k)
    
    @staticmethod
    def recall_at_k(relevant: Set[int], retrieved: List[int], k: int = 100) -> float:
        """
        Calculate Recall@k.
        
        Args:
            relevant: Set of relevant document IDs
            retrieved: List of retrieved document IDs
            k: Cutoff rank
            
        Returns:
            Recall@k score
        """
        if len(relevant) == 0:
            return 0.0
        retrieved_k = set(retrieved[:k])
        return len(relevant.intersection(retrieved_k)) / len(relevant)
    
    @staticmethod
    def ndcg_at_k(relevant: Set[int], retrieved: List[int], k: int = 10) -> float:
        """
        Calculate normalized Discounted Cumulative Gain@k.
        
        Args:
            relevant: Set of relevant document IDs
            retrieved: List of retrieved document IDs (ordered by rank)
            k: Cutoff rank
            
        Returns:
            nDCG@k score
        """
        retrieved_k = retrieved[:k]
        
        # Calculate DCG
        dcg = 0.0
        for i, doc_id in enumerate(retrieved_k):
            relevance = 1.0 if doc_id in relevant else 0.0
            dcg += relevance / np.log2(i + 2)  # i+2 because rank starts from 1
        
        # Calculate IDCG (ideal DCG)
        idcg = 0.0
        for i in range(min(k, len(relevant))):
            idcg += 1.0 / np.log2(i + 2)
        
        if idcg == 0:
            return 0.0
        
        return dcg / idcg
    
    @staticmethod
    def mean_reciprocal_rank(relevant: Set[int], retrieved: List[int]) -> float:
        """
        Calculate Mean Reciprocal Rank.
        
        Args:
            relevant: Set of relevant document IDs
            retrieved: List of retrieved document IDs (ordered by rank)
            
        Returns:
            MRR score
        """
        for i, doc_id in enumerate(retrieved):
            if doc_id in relevant:
                return 1.0 / (i + 1)
        return 0.0


class QueryBenchmark:
    """Benchmarks query performance."""
    
    def __init__(self):
        self.latencies = []
    
    def benchmark_query(self, engine, query: str, runs: int = 5) -> Dict:
        """
        Benchmark a query.
        
        Args:
            engine: SearchEngine instance
            query: Query string
            runs: Number of runs for averaging
            
        Returns:
            Benchmark results with latency stats
        """
        latencies = []
        
        for _ in range(runs):
            # Disable cache for consistent benchmarking
            start = time.time()
            engine.search(query, use_cache=False)
            latency = (time.time() - start) * 1000  # milliseconds
            latencies.append(latency)
        
        return {
            'query': query,
            'latencies': latencies,
            'mean_ms': np.mean(latencies),
            'median_ms': np.median(latencies),
            'p95_ms': np.percentile(latencies, 95),
            'p99_ms': np.percentile(latencies, 99),
            'min_ms': np.min(latencies),
            'max_ms': np.max(latencies),
            'runs': runs
        }
    
    def benchmark_suite(self, engine, queries: List[str]) -> Dict:
        """
        Benchmark a suite of queries.
        
        Args:
            engine: SearchEngine instance
            queries: List of query strings
            
        Returns:
            Dictionary with aggregated benchmark results
        """
        results = []
        
        for query in queries:
            result = self.benchmark_query(engine, query)
            results.append(result)
        
        # Aggregate stats
        all_latencies = [l for r in results for l in r['latencies']]
        
        return {
            'queries_benchmarked': len(queries),
            'total_runs': len(all_latencies),
            'individual_results': results,
            'aggregate': {
                'mean_ms': np.mean(all_latencies),
                'median_ms': np.median(all_latencies),
                'p50_ms': np.percentile(all_latencies, 50),
                'p95_ms': np.percentile(all_latencies, 95),
                'p99_ms': np.percentile(all_latencies, 99)
            }
        }


class AblationStudy:
    """Performs ablation studies on scoring components."""
    
    @staticmethod
    def run_ablation(engine, queries: List[Tuple[str, Set[int]]], k: int = 10) -> Dict:
        """
        Run ablation study removing different scoring components.
        
        Args:
            engine: SearchEngine instance
            queries: List of (query_string, relevant_docs_set) tuples
            k: Cutoff rank
            
        Returns:
            Ablation study results
        """
        results = {}
        
        # Baseline: Full scoring (BM25 + PageRank + field boosts)
        baseline_scores = []
        for query_str, relevant in queries:
            results_obj = engine.search(query_str, top_k=k)
            retrieved = [r['doc_id'] for r in results_obj['results']]
            
            p10 = EvaluationMetrics.precision_at_k(relevant, retrieved, 10)
            r100 = EvaluationMetrics.recall_at_k(relevant, retrieved, 100)
            ndcg = EvaluationMetrics.ndcg_at_k(relevant, retrieved, 10)
            
            baseline_scores.append({'p@10': p10, 'r@100': r100, 'ndcg@10': ndcg})
        
        baseline_mean = {
            'p@10': np.mean([s['p@10'] for s in baseline_scores]),
            'r@100': np.mean([s['r@100'] for s in baseline_scores]),
            'ndcg@10': np.mean([s['ndcg@10'] for s in baseline_scores])
        }
        
        results['baseline'] = baseline_mean
        
        return results
