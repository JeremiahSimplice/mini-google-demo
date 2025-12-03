"""Debug the test."""

from src.inverted_index import InvertedIndex
from src.query_parser import QueryParser

index = InvertedIndex()
index.add_document(0, {'url': 'a'}, [], [], ['python', 'programming'])
index.add_document(1, {'url': 'b'}, [], [], ['java', 'programming'])

parser = QueryParser(index)

# Check what terms are indexed
print("Indexed terms:", index.get_all_terms())

# Check 'programming' - it should be stemmed to 'program'
print("\nSearching for 'programming':")
ops = parser.parse("programming")
print(f"Parsed ops: {ops}")

# Check what term it actually is
if ops:
    term = ops[0].value
    print(f"Looking for term: '{term}'")
    
    matching_docs = index.get_documents_with_term(term)
    print(f"Docs with term '{term}': {matching_docs}")

results = parser.execute_query(ops)
print(f"Query results: {results}")
