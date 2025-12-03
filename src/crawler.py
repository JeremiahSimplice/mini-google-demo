"""Web crawler module for document collection."""

import hashlib
import time
from typing import Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import json


class Document:
    """Represents a crawled document."""
    
    def __init__(self, url: str, title: str, headings: List[str], body: str,
                 links: List[str], timestamp: float):
        self.url = url
        self.title = title
        self.headings = headings
        self.body = body
        self.links = links
        self.timestamp = timestamp
        self.doc_hash = hashlib.md5((title + body).encode()).hexdigest()
    
    def to_dict(self) -> Dict:
        """Convert document to dictionary."""
        return {
            'url': self.url,
            'title': self.title,
            'headings': self.headings,
            'body': self.body,
            'links': self.links,
            'timestamp': self.timestamp,
            'doc_hash': self.doc_hash
        }


class SimpleCrawler:
    """Basic web crawler with deduplication."""
    
    def __init__(self, max_pages: int = 100000, timeout: int = 10):
        self.max_pages = max_pages
        self.timeout = timeout
        self.visited = set()
        self.documents = []
        self.seen_hashes = set()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def fetch_page(self, url: str) -> Optional[str]:
        """Fetch a single page."""
        try:
            if url in self.visited:
                return None
            
            self.visited.add(url)
            response = requests.get(url, timeout=self.timeout, headers=self.headers)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def parse_page(self, url: str, html: str) -> Optional[Document]:
        """Parse a page and extract content."""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract title
            title = soup.find('title')
            title_text = title.string if title else 'No Title'
            
            # Extract headings
            headings = [h.get_text().strip() for h in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])]
            
            # Extract body text
            body_text = soup.get_text(separator=' ', strip=True)
            
            # Extract links
            links = []
            for link in soup.find_all('a', href=True):
                href = link['href']
                try:
                    absolute_url = urljoin(url, href)
                    links.append(absolute_url)
                except:
                    pass
            
            # Create document
            doc = Document(url, title_text, headings, body_text, links, time.time())
            
            # Check for duplicates
            if doc.doc_hash in self.seen_hashes:
                return None
            
            self.seen_hashes.add(doc.doc_hash)
            return doc
        except Exception as e:
            print(f"Error parsing {url}: {e}")
            return None
    
    def generate_sample_corpus(self, num_docs: int = 1000) -> List[Document]:
        """Generate a sample corpus for testing (Wikipedia-like mock documents)."""
        sample_topics = [
            ("Python Programming", "Python is a high-level programming language. Created by Guido van Rossum, it emphasizes code readability."),
            ("Machine Learning", "Machine learning is a subset of artificial intelligence. It involves algorithms that learn from data."),
            ("Web Development", "Web development includes frontend and backend development. Technologies include HTML, CSS, JavaScript, and frameworks."),
            ("Data Science", "Data science combines statistics, programming, and domain expertise. It involves analyzing large datasets."),
            ("Cloud Computing", "Cloud computing provides on-demand computing resources. Services include AWS, Azure, and Google Cloud."),
            ("Cybersecurity", "Cybersecurity involves protecting computer systems from attacks. It includes encryption and access control."),
            ("Artificial Intelligence", "AI aims to create intelligent machines. Applications include natural language processing and computer vision."),
            ("Database Management", "Databases store and organize data. Types include relational and NoSQL databases."),
            ("Software Engineering", "Software engineering focuses on designing and building software systems. It involves testing and maintenance."),
            ("Computer Networks", "Networks connect computers to share resources. Protocols include TCP/IP and HTTP.")
        ]
        
        for i in range(num_docs):
            topic_idx = i % len(sample_topics)
            title, body = sample_topics[topic_idx]
            title = f"{title} - Article {i+1}"
            body = f"{body} This is article {i+1} on this topic. " * (i % 5 + 1)
            
            doc = Document(
                url=f"https://example.com/article/{i+1}",
                title=title,
                headings=[f"Section {j}" for j in range(3)],
                body=body,
                links=[f"https://example.com/article/{j}" for j in range(max(0, i-5), i)],
                timestamp=time.time()
            )
            
            self.documents.append(doc)
        
        return self.documents
