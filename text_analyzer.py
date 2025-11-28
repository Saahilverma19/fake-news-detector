"""
Text analysis module for fake news detection.
Computes features such as spelling errors, citations, emotional language, etc.
"""

import re
from spellchecker import SpellChecker
from collections import Counter
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)


class TextAnalyzer:
    def __init__(self):
        self.spell_checker = SpellChecker()
        
        # Emotional words list
        self.emotional_words = {
            'shocking', 'outrageous', 'unbelievable', 'incredible', 'amazing',
            'terrifying', 'horrifying', 'devastating', 'catastrophic', 'disastrous',
            'miraculous', 'spectacular', 'stunning', 'astounding', 'mind-blowing',
            'appalling', 'disgusting', 'revolting', 'vile', 'heinous',
            'wonderful', 'fantastic', 'brilliant', 'extraordinary', 'phenomenal'
        }
        
        # Sensational words list
        self.sensational_words = {
            'breaking', 'exclusive', 'shocking truth', 'they don\'t want you to know',
            'secret', 'exposed', 'revealed', 'leaked', 'bombshell', 'scandal',
            'conspiracy', 'cover-up', 'hidden', 'forbidden', 'banned',
            'urgent', 'alert', 'warning', 'danger', 'threat'
        }
        
        # Suspicious domains (example list - can be expanded)
        self.suspicious_domains = {
            'fake-news-site.com', 'unreliable-source.net', 'hoax-news.org'
        }
    
    def analyze(self, article_text, headline='', source_domain='', author=''):
        """
        Analyze article text and compute all text-based features.
        
        Args:
            article_text: Main article text
            headline: Optional headline
            source_domain: Optional source domain
            author: Optional author name
            
        Returns:
            Dictionary of computed features
        """
        features = {}
        
        # Basic text processing
        article_text = article_text.strip()
        headline = headline.strip() if headline else ''
        
        # Feature 1: Spelling error rate
        features['spelling_error_rate'] = self._compute_spelling_error_rate(article_text)
        
        # Feature 2: Citation count
        features['citation_count'] = self._count_citations(article_text)
        
        # Feature 3: Emotional word frequency
        features['emotional_word_frequency'] = self._compute_emotional_word_frequency(article_text)
        
        # Feature 4: Sensational word frequency
        features['sensational_word_frequency'] = self._compute_sensational_word_frequency(article_text)
        
        # Feature 5: Headline-body overlap
        features['headline_body_overlap'] = self._compute_headline_body_overlap(headline, article_text)
        
        # Feature 6: Unverified domain
        features['unverified_domain'] = source_domain.lower() in self.suspicious_domains if source_domain else False
        
        # Feature 7: Has author
        features['has_author'] = bool(author and author.strip())
        
        return features
    
    def _compute_spelling_error_rate(self, text):
        """Compute spelling error rate in the text."""
        if not text:
            return 0.0
        
        # Tokenize text into words
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        if not words:
            return 0.0
        
        # Find misspelled words
        misspelled = self.spell_checker.unknown(words)
        
        # Filter out very short words (likely abbreviations or proper nouns)
        misspelled = [w for w in misspelled if len(w) > 3]
        
        error_rate = len(misspelled) / len(words) if words else 0.0
        return error_rate
    
    def _count_citations(self, text):
        """Count URLs and citation patterns in the text."""
        # Count URLs
        url_pattern = r'https?://[^\s]+|www\.[^\s]+'
        urls = re.findall(url_pattern, text, re.IGNORECASE)
        
        # Count citation patterns (e.g., "according to", "source:", "[1]", etc.)
        citation_patterns = [
            r'according to [A-Z][a-z]+',
            r'source:',
            r'reference[s]?:',
            r'\[[0-9]+\]',
            r'\([A-Z][a-z]+ et al\.',
            r'cited in',
            r'as reported by'
        ]
        
        citation_count = len(urls)
        for pattern in citation_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            citation_count += len(matches)
        
        return citation_count
    
    def _compute_emotional_word_frequency(self, text):
        """Compute frequency of emotional words."""
        if not text:
            return 0.0
        
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        if not words:
            return 0.0
        
        emotional_count = sum(1 for word in words if word in self.emotional_words)
        return emotional_count / len(words)
    
    def _compute_sensational_word_frequency(self, text):
        """Compute frequency of sensational words/phrases."""
        if not text:
            return 0.0
        
        text_lower = text.lower()
        words = re.findall(r'\b[a-zA-Z]+\b', text_lower)
        
        if not words:
            return 0.0
        
        sensational_count = 0
        
        # Check for single sensational words
        for word in words:
            if word in self.sensational_words:
                sensational_count += 1
        
        # Check for sensational phrases
        for phrase in self.sensational_words:
            if ' ' in phrase and phrase in text_lower:
                sensational_count += 1
        
        return sensational_count / len(words)
    
    def _compute_headline_body_overlap(self, headline, body):
        """Compute overlap between headline and body text."""
        if not headline or not body:
            return 0.0
        
        # Extract words from headline and body
        headline_words = set(re.findall(r'\b[a-zA-Z]+\b', headline.lower()))
        body_words = set(re.findall(r'\b[a-zA-Z]+\b', body.lower()))
        
        # Remove stopwords for better comparison
        try:
            stop_words = set(stopwords.words('english'))
            headline_words = headline_words - stop_words
            body_words = body_words - stop_words
        except:
            pass  # If stopwords not available, continue without filtering
        
        if not headline_words:
            return 0.0
        
        # Compute overlap
        overlap = len(headline_words & body_words)
        overlap_ratio = overlap / len(headline_words) if headline_words else 0.0
        
        return overlap_ratio

