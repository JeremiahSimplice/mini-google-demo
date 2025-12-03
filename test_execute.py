"""Debug query execution."""

from src.search_engine import SearchEngine
from src.crawler import SimpleCrawler

# Build engine
crawler = SimpleCrawler()
docs = crawler.generate_sample_corpus(num_docs=100)
engine = SearchEngine()
engine.build_index(docs)

query = "python programming"
print(f"Query: {query}")

# Parse
ops = engine.query_parser.parse(query)
print(f"Parsed ops: {ops}")
for op in ops:
    print(f"  Type: {op.type}, Value: {op.value}, Field: {op.field}")

# Execute
result_docs = engine.query_parser.execute_query(ops)
print(f"\nResult docs: {len(result_docs)} - {sorted(result_docs)}")

# Check individual terms
print(f"\nDebug:")
python_docs = engine.index.get_documents_with_term('python')
program_docs = engine.index.get_documents_with_term('program')
print(f"  Python docs: {python_docs}")
print(f"  Program docs: {program_docs}")
print(f"  Intersection: {python_docs.intersection(program_docs)}")
