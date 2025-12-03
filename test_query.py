"""Test query parsing."""

from src.search_engine import SearchEngine
from src.crawler import SimpleCrawler

# Build engine
crawler = SimpleCrawler()
docs = crawler.generate_sample_corpus(num_docs=100)
engine = SearchEngine()
engine.build_index(docs)

# Test various queries
queries = [
    'python',
    'python programming',
    'programming language',
]

for query in queries:
    print(f'\nQuery: "{query}"')
    ops = engine.query_parser.parse(query)
    print(f'  Parsed ops: {[(op.type, op.value) for op in ops]}')
    
    result = engine.search(query, top_k=3)
    print(f'  Results: {len(result["results"])} found')
    if result['results']:
        print(f'  First: {result["results"][0]["title"]}')
