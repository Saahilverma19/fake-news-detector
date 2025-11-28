"""
Image analysis module for fake news detection.
Uses OCR to extract text from images and checks image properties.
"""

import os
from PIL import Image
import pytesseract
import re


class ImageAnalyzer:
    def __init__(self):
        # Try to set tesseract path (common Windows location)
        # Users may need to adjust this based on their installation
        if os.name == 'nt':  # Windows
            possible_paths = [
                r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            ]
            for path in possible_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    break
    
    def analyze(self, image_path, article_text=''):
        """
        Analyze uploaded image and compute image-based features.
        
        Args:
            image_path: Path to the uploaded image file
            article_text: Article text to compare with image text
            
        Returns:
            Dictionary of computed features
        """
        features = {
            'image_text_match': 0.5,  # Default neutral value
            'suspicious_image_properties': False
        }
        
        if not image_path or not os.path.exists(image_path):
            return features
        
        try:
            # Load image
            img = Image.open(image_path)
            
            # Feature 1: Image text extraction and comparison
            image_text = self._extract_text_from_image(img)
            if image_text and article_text:
                features['image_text_match'] = self._compare_text_similarity(
                    image_text, article_text
                )
            
            # Feature 2: Check image properties
            features['suspicious_image_properties'] = self._check_suspicious_properties(img)
            
        except Exception as e:
            # If OCR or image processing fails, return neutral values
            print(f"Image analysis error: {e}")
            pass
        
        return features
    
    def _extract_text_from_image(self, image):
        """Extract text from image using OCR."""
        try:
            text = pytesseract.image_to_string(image)
            return text.strip()
        except Exception as e:
            # If OCR fails, return empty string
            print(f"OCR error: {e}")
            return ''
    
    def _compare_text_similarity(self, image_text, article_text):
        """
        Compare text extracted from image with article text.
        Returns a similarity score between 0 and 1.
        """
        if not image_text or not article_text:
            return 0.5  # Neutral value
        
        # Extract words from both texts
        image_words = set(re.findall(r'\b[a-zA-Z]+\b', image_text.lower()))
        article_words = set(re.findall(r'\b[a-zA-Z]+\b', article_text.lower()))
        
        if not image_words:
            return 0.5  # Neutral if no text extracted
        
        # Compute overlap
        common_words = image_words & article_words
        similarity = len(common_words) / len(image_words) if image_words else 0.0
        
        return similarity
    
    def _check_suspicious_properties(self, image):
        """
        Check for suspicious image properties like low resolution
        or extreme aspect ratios that might indicate manipulation.
        """
        width, height = image.size
        
        # Check for very low resolution (likely manipulated or poor quality)
        if width < 200 or height < 200:
            return True
        
        # Check for extreme aspect ratios (very wide or very tall)
        aspect_ratio = width / height if height > 0 else 1.0
        
        # Suspicious if aspect ratio is very extreme (e.g., > 5:1 or < 1:5)
        if aspect_ratio > 5.0 or aspect_ratio < 0.2:
            return True
        
        return False

