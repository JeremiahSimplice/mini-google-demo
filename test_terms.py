"""Debug AND query issue."""

from src.search_engine import SearchEngine
from src.crawler import SimpleCrawler

# Build engine
crawler = SimpleCrawler()
docs = crawler.generate_sample_corpus(num_docs=100)
engine = SearchEngine()
engine.build_index(docs)

# Check which docs have each term
print("Checking term presence in documents:")

# Get documents with 'python'
python_docs = engine.index.get_documents_with_term('python')
print(f"\nDocs with 'python': {len(python_docs)} - {sorted(python_docs)[:10]}")

# Get documents with 'program' (stemmed form of programming)
program_docs = engine.index.get_documents_with_term('program')
print(f"Docs with 'program': {len(program_docs)} - {sorted(program_docs)[:10]}")

# Get intersection
intersection = python_docs.intersection(program_docs)
print(f"Docs with both: {len(intersection)} - {sorted(intersection)[:10]}")

# Check if 'programming' is in index
all_terms = engine.index.get_all_terms()
print(f"\nAll terms containing 'program': {[t for t in all_terms if 'program' in t]}")
print(f"All terms containing 'python': {[t for t in all_terms if 'python' in t]}")
