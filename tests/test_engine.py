"""Unit tests for search engine components."""

import unittest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.text_processor import TextProcessor
from src.crawler import SimpleCrawler, Document
from src.inverted_index import InvertedIndex
from src.link_graph import LinkGraph
from src.query_parser import QueryParser
from src.bm25 import BM25
from src.search_engine import SearchEngine


class TestTextProcessor(unittest.TestCase):
    """Test text processing functionality."""
    
    def setUp(self):
        self.processor = TextProcessor()
    
    def test_normalize(self):
        """Test text normalization."""
        text = "  Hello  WORLD  "
        normalized = self.processor.normalize(text)
        self.assertEqual(normalized, "hello world")
    
    def test_tokenize(self):
        """Test tokenization."""
        text = "Hello world"
        tokens = self.processor.tokenize(text)
        self.assertIn("hello", tokens)
        self.assertIn("world", tokens)
    
    def test_remove_stopwords(self):
        """Test stopword removal."""
        tokens = ["the", "quick", "brown", "fox"]
        filtered = self.processor.remove_stopwords(tokens)
        self.assertNotIn("the", filtered)
        self.assertIn("quick", filtered)
    
    def test_stemming(self):
        """Test stemming."""
        tokens = ["running", "runs", "runner"]
        stemmed = self.processor.stem_tokens(tokens)
        # All should stem to 'run'
        self.assertTrue(all(s.startswith('run') for s in stemmed))
    
    def test_full_process(self):
        """Test complete processing pipeline."""
        text = "The quick brown fox jumps over the lazy dog"
        processed = self.processor.process(text)
        self.assertGreater(len(processed), 0)
        self.assertTrue(all(isinstance(t, str) for t in processed))


class TestInvertedIndex(unittest.TestCase):
    """Test inverted index functionality."""
    
    def setUp(self):
        self.index = InvertedIndex()
    
    def test_add_document(self):
        """Test adding documents to index."""
        self.index.add_document(
            doc_id=0,
            metadata={'url': 'test.com', 'title': 'Test'},
            title_tokens=['test'],
            heading_tokens=[['heading']],
            body_tokens=['hello', 'world', 'test']
        )
        self.assertEqual(self.index.get_document_count(), 1)
    
    def test_postings_retrieval(self):
        """Test retrieving postings for a term."""
        self.index.add_document(
            doc_id=0,
            metadata={'url': 'test.com', 'title': 'Test'},
            title_tokens=[],
            heading_tokens=[],
            body_tokens=['python', 'java']
        )
        
        postings = self.index.get_postings('python')
        self.assertEqual(len(postings), 1)
        self.assertEqual(postings[0].doc_id, 0)
    
    def test_term_frequency(self):
        """Test term frequency counting."""
        self.index.add_document(
            doc_id=0,
            metadata={'url': 'test.com', 'title': 'Test'},
            title_tokens=[],
            heading_tokens=[],
            body_tokens=['test', 'test', 'test']
        )
        
        postings = self.index.get_postings('test')
        self.assertEqual(postings[0].tf, 3)
    
    def test_document_retrieval(self):
        """Test retrieving documents with a term."""
        self.index.add_document(0, {'url': 'a'}, [], [], ['cat', 'dog'])
        self.index.add_document(1, {'url': 'b'}, [], [], ['cat', 'bird'])
        
        docs = self.index.get_documents_with_term('cat')
        self.assertEqual(len(docs), 2)
        self.assertIn(0, docs)
        self.assertIn(1, docs)


class TestLinkGraph(unittest.TestCase):
    """Test link graph and PageRank."""
    
    def test_add_links(self):
        """Test adding links to graph."""
        graph = LinkGraph(3)
        graph.add_link(0, 1)
        graph.add_link(1, 2)
        
        self.assertIn(1, graph.get_outlinks(0))
        self.assertIn(0, graph.get_inlinks(1))
    
    def test_pagerank_computation(self):
        """Test PageRank computation."""
        graph = LinkGraph(3)
        graph.add_link(0, 1)
        graph.add_link(1, 2)
        
        pagerank = graph.compute_pagerank(iterations=10)
        
        # All pageranks should sum to 1
        total = sum(pagerank.values())
        self.assertAlmostEqual(total, 1.0, places=5)
        
        # All pageranks should be positive
        self.assertTrue(all(pr > 0 for pr in pagerank.values()))


class TestQueryParser(unittest.TestCase):
    """Test query parsing functionality."""
    
    def setUp(self):
        self.index = InvertedIndex()
        processor = TextProcessor()
        
        # Add documents with processed tokens (stemmed, etc.)
        title_tokens_0 = processor.process("Python Programming")
        body_tokens_0 = processor.process("python programming language")
        
        title_tokens_1 = processor.process("Java Programming")
        body_tokens_1 = processor.process("java programming language")
        
        self.index.add_document(0, {'url': 'a'}, title_tokens_0, [], body_tokens_0)
        self.index.add_document(1, {'url': 'b'}, title_tokens_1, [], body_tokens_1)
        self.parser = QueryParser(self.index)
    
    def test_parse_simple_query(self):
        """Test parsing simple queries."""
        ops = self.parser.parse("python")
        self.assertEqual(len(ops), 1)
        self.assertEqual(ops[0].type, 'term')
    
    def test_parse_phrase_query(self):
        """Test parsing phrase queries."""
        ops = self.parser.parse('"python programming"')
        phrase_ops = [op for op in ops if op.type == 'phrase']
        self.assertEqual(len(phrase_ops), 1)
    
    def test_parse_boolean_query(self):
        """Test parsing boolean queries."""
        ops = self.parser.parse("python AND programming")
        and_ops = [op for op in ops if op.type == 'and']
        self.assertEqual(len(and_ops), 1)
    
    def test_execute_and_query(self):
        """Test AND query execution."""
        # Query for a term that exists in multiple documents
        ops = self.parser.parse("programming")
        results = self.parser.execute_query(ops)
        
        # Should find documents containing 'programming' (both doc 0 and 1)
        self.assertGreater(len(results), 0)


class TestBM25(unittest.TestCase):
    """Test BM25 scoring."""
    
    def setUp(self):
        self.index = InvertedIndex()
        self.index.add_document(0, {'url': 'a'}, [], [], ['python', 'programming', 'language'])
        self.index.add_document(1, {'url': 'b'}, [], [], ['python', 'java', 'c++'])
        self.bm25 = BM25(self.index)
    
    def test_idf_calculation(self):
        """Test IDF calculation."""
        idf_python = self.bm25.idf('python')
        idf_rare = self.bm25.idf('nonexistent')
        
        self.assertGreater(idf_python, 0)
        self.assertEqual(idf_rare, 0)
    
    def test_bm25_scoring(self):
        """Test BM25 scoring."""
        score = self.bm25.score_doc(0, ['python'])
        self.assertGreater(score, 0)
    
    def test_bm25_ranking(self):
        """Test that BM25 ranks documents correctly."""
        score0 = self.bm25.score_doc(0, ['python', 'programming'])
        score1 = self.bm25.score_doc(1, ['python'])
        
        # Doc 0 should score higher as it has more relevant terms
        self.assertGreater(score0, score1)


class TestSearchEngine(unittest.TestCase):
    """Test full search engine."""
    
    def setUp(self):
        self.engine = SearchEngine()
        
        # Create test documents
        from src.crawler import Document
        docs = [
            Document(
                url="http://example.com/1",
                title="Python Programming Guide",
                headings=["Introduction", "Basics"],
                body="Python is a programming language. Learn Python basics.",
                links=[],
                timestamp=0
            ),
            Document(
                url="http://example.com/2",
                title="Java for Beginners",
                headings=["Getting Started"],
                body="Java is a programming language. Java is powerful.",
                links=[],
                timestamp=0
            )
        ]
        
        self.engine.build_index(docs)
    
    def test_simple_search(self):
        """Test simple search."""
        results = self.engine.search("python")
        self.assertGreater(len(results['results']), 0)
    
    def test_search_ranking(self):
        """Test that search ranking works."""
        results = self.engine.search("python")
        
        # First result should be about Python
        first_title = results['results'][0]['title'].lower()
        self.assertIn('python', first_title)
    
    def test_get_document(self):
        """Test document retrieval."""
        doc = self.engine.get_document(0)
        self.assertIsNotNone(doc)
        self.assertIn('title', doc)
        self.assertIn('url', doc)


if __name__ == '__main__':
    unittest.main()
