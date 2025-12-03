"""Debug test script."""

from src.crawler import SimpleCrawler
from src.search_engine import SearchEngine

print('Building mini search engine...')
crawler = SimpleCrawler()
docs = crawler.generate_sample_corpus(num_docs=100)
print(f'✓ Generated {len(docs)} documents')

# Check document content
print(f'\nSample document:')
print(f'  Title: {docs[0].title}')
print(f'  Body (first 100 chars): {docs[0].body[:100]}')

engine = SearchEngine()
result = engine.build_index(docs)
print(f'\n✓ Index built')
print(f'  Num documents: {result["stats"]["num_documents"]}')
print(f'  Num terms: {result["stats"]["num_terms"]}')

# Check indexed terms
print(f'\nSample terms in index: {list(engine.index.get_all_terms())[:10]}')

# Test search with a term we know exists
from src.text_processor import TextProcessor
processor = TextProcessor()
sample_tokens = processor.process(docs[0].body)
print(f'\nTokens from first doc: {sample_tokens[:10]}')

if sample_tokens:
    first_term = sample_tokens[0]
    print(f'\nSearching for term: "{first_term}"')
    search_result = engine.search(first_term, top_k=5)
    print(f'  Results: {len(search_result["results"])}')
    for r in search_result['results'][:3]:
        print(f'    - {r["title"]}')
