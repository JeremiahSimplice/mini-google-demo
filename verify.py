"""Verify all components are working correctly."""

print('✓ Testing Mini Search Engine Components...\n')

# Test imports
try:
    from src.crawler import SimpleCrawler
    from src.search_engine import SearchEngine
    from src.text_processor import TextProcessor
    from src.inverted_index import InvertedIndex
    from src.link_graph import LinkGraph
    from src.bm25 import BM25
    from src.query_parser import QueryParser
    from src.cache import QueryCache
    from eval.metrics import EvaluationMetrics
    print('✓ All modules imported successfully')
except Exception as e:
    print(f'✗ Import failed: {e}')
    exit(1)

# Test basic functionality
try:
    crawler = SimpleCrawler()
    docs = crawler.generate_sample_corpus(100)
    print(f'✓ Generated {len(docs)} sample documents')
    
    engine = SearchEngine()
    build_info = engine.build_index(docs)
    print(f'✓ Index built in {build_info["build_time"]:.2f}s')
    
    result = engine.search('python', top_k=5)
    print(f'✓ Search returned {len(result["results"])} results')
    
    stats = engine.get_stats()
    print(f'✓ Index stats: {stats["index_stats"]["num_documents"]} docs, {stats["index_stats"]["num_terms"]} terms')
    
except Exception as e:
    print(f'✗ Functionality test failed: {e}')
    import traceback
    traceback.print_exc()
    exit(1)

print('\n✓ All verification tests passed!')
print('\n📊 System Status: READY FOR USE')
print('\nNext steps:')
print('  1. python quickstart.py - Run interactive demo')
print('  2. python main.py --mode api --port 5000 - Start API server')
print('  3. python eval/run_evaluation.py - Run comprehensive evaluation')
print('  4. python -m unittest tests.test_engine -v - Run all tests')
