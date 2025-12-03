"""Text processing module for normalization and stemming."""

import re
import string
from typing import List, Set
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

# Download required NLTK data
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    try:
        nltk.download('punkt_tab')
    except:
        nltk.download('punkt')


class TextProcessor:
    """Handles text normalization, tokenization, and stemming."""
    
    def __init__(self):
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        self.punctuation = set(string.punctuation)
    
    def normalize(self, text: str) -> str:
        """Normalize text by lowercasing and removing extra whitespace."""
        text = text.lower()
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into words."""
        return nltk.word_tokenize(text.lower())
    
    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """Remove stopwords from token list."""
        return [t for t in tokens if t not in self.stop_words and t not in self.punctuation]
    
    def stem_tokens(self, tokens: List[str]) -> List[str]:
        """Apply stemming to tokens."""
        return [self.stemmer.stem(t) for t in tokens]
    
    def process(self, text: str, remove_stops: bool = True, stem: bool = True) -> List[str]:
        """
        Complete text processing pipeline.
        
        Args:
            text: Input text to process
            remove_stops: Whether to remove stopwords
            stem: Whether to apply stemming
            
        Returns:
            List of processed tokens
        """
        text = self.normalize(text)
        tokens = self.tokenize(text)
        
        if remove_stops:
            tokens = self.remove_stopwords(tokens)
        
        if stem:
            tokens = self.stem_tokens(tokens)
        
        return [t for t in tokens if len(t) > 0]
    
    def get_ngrams(self, tokens: List[str], n: int = 2) -> List[tuple]:
        """Generate n-grams from tokens."""
        return list(zip(*[tokens[i:] for i in range(n)]))
