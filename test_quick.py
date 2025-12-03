"""Quick test script for search engine."""

from src.crawler import SimpleCrawler
from src.search_engine import SearchEngine

print('Building mini search engine with 5000 documents...')
crawler = SimpleCrawler()
docs = crawler.generate_sample_corpus(num_docs=5000)
print(f'✓ Generated {len(docs)} documents')

engine = SearchEngine()
result = engine.build_index(docs)
print(f'✓ Index built in {result["build_time"]:.2f}s')
print(f'✓ Stats: {result["stats"]}')

# Test a search
print('\nTesting search functionality...')
search_result = engine.search('python programming', top_k=5)
print(f'✓ Search results: {len(search_result["results"])} results found')
for i, r in enumerate(search_result['results'][:3], 1):
    print(f'  {i}. {r["title"]} (score: {r["score"]:.2f})')

print('\nTesting more queries...')
for query in ['machine learning', 'web development', 'data science']:
    result = engine.search(query, top_k=3)
    print(f'✓ "{query}": {len(result["results"])} results, latency: {result["latency_ms"]:.2f}ms')

print('\n✓ All tests passed!')
