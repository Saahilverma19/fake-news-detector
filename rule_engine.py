"""
Rule engine for fake news detection.
Loads rules from JSON and applies them to computed features.
"""

import json
from datetime import datetime


class RuleEngine:
    def __init__(self, rules_file='rules.json'):
        """Initialize rule engine with rules from JSON file."""
        self.rules = self._load_rules(rules_file)
        self.suspicious_domains = {
            'fake-news-site.com', 'unreliable-source.net', 'hoax-news.org',
            'conspiracy-theory.com', 'satire-news.net'
        }
    
    def _load_rules(self, rules_file):
        """Load rules from JSON file."""
        try:
            with open(rules_file, 'r', encoding='utf-8') as f:
                rules = json.load(f)
            return rules
        except FileNotFoundError:
            print(f"Warning: Rules file {rules_file} not found. Using empty rules.")
            return []
        except json.JSONDecodeError:
            print(f"Warning: Invalid JSON in {rules_file}. Using empty rules.")
            return []
    
    def evaluate(self, features, publication_date=None, claimed_event_date=None):
        """
        Evaluate all rules against computed features and calculate credibility score.
        
        Args:
            features: Dictionary of computed features
            publication_date: Optional publication date string
            claimed_event_date: Optional claimed event date string
            
        Returns:
            Tuple of (score, label, triggered_rules)
        """
        # Start with base score of 50
        score = 50.0
        
        triggered_rules = []
        
        # Compute date discrepancy if dates are provided
        if publication_date and claimed_event_date:
            features['date_discrepancy_days'] = self._compute_date_discrepancy(
                publication_date, claimed_event_date
            )
        
        # Evaluate each rule
        for rule in self.rules:
            rule_id = rule.get('id')
            description = rule.get('description', '')
            weight = rule.get('weight', 0)
            feature_key = rule.get('feature_key', '')
            condition = rule.get('condition', '')
            
            # Check if rule condition is met
            if self._check_condition(condition, feature_key, features):
                score += weight
                triggered_rules.append({
                    'id': rule_id,
                    'description': description,
                    'weight': weight,
                    'explanation': self._generate_explanation(rule, features)
                })
        
        # Clamp score between 0 and 100
        score = max(0, min(100, score))
        
        # Determine classification label
        if score <= 40:
            label = "potentially fake"
        elif score <= 60:
            label = "uncertain"
        else:
            label = "likely legitimate"
        
        return score, label, triggered_rules
    
    def _check_condition(self, condition, feature_key, features):
        """Check if a rule condition is met based on features."""
        if not condition or not feature_key:
            return False
        
        # Get feature value
        feature_value = features.get(feature_key)
        
        # Handle different condition types
        if 'in suspicious_domains' in condition:
            # Special handling for domain check - use unverified_domain feature if available
            if feature_key == 'unverified_domain':
                return feature_value == True
            else:
                domain = features.get('source_domain', '')
                return domain.lower() in self.suspicious_domains if domain else False
        
        elif '>' in condition:
            # Greater than condition
            threshold = float(condition.split('>')[1].strip())
            return isinstance(feature_value, (int, float)) and feature_value > threshold
        
        elif '<' in condition:
            # Less than condition
            threshold = float(condition.split('<')[1].strip())
            return isinstance(feature_value, (int, float)) and feature_value < threshold
        
        elif '==' in condition:
            # Equality condition
            value_str = condition.split('==')[1].strip()
            if value_str == 'true':
                return feature_value == True
            elif value_str == 'false':
                return feature_value == False
            else:
                try:
                    threshold = float(value_str)
                    return feature_value == threshold
                except:
                    return str(feature_value) == value_str
        
        return False
    
    def _generate_explanation(self, rule, features):
        """Generate a short explanation for why a rule was triggered."""
        feature_key = rule.get('feature_key', '')
        feature_value = features.get(feature_key)
        weight = rule.get('weight', 0)
        rule_id = rule.get('id', 0)
        
        # Positive rules (reward good behavior)
        if weight > 0:
            positive_explanations = {
                'unverified_domain': "Source domain is verified and not in suspicious list.",
                'spelling_error_rate': f"Low spelling error rate ({feature_value:.2%}), indicating quality writing.",
                'citation_count': f"Article contains {int(feature_value)} citations and references.",
                'emotional_word_frequency': f"Low frequency of emotional language ({feature_value:.2%}), indicating objective reporting.",
                'sensational_word_frequency': f"Low frequency of sensational words ({feature_value:.2%}), indicating balanced reporting.",
                'headline_body_overlap': f"Good overlap between headline and body text ({feature_value:.2%}).",
                'image_text_match': f"Image text matches article content well (similarity: {feature_value:.2%}).",
                'has_author': "Author information is present.",
                'date_discrepancy_days': f"Publication date is close to claimed event date ({int(feature_value)} days)."
            }
            return positive_explanations.get(feature_key, "Rule condition was met (positive indicator).")
        
        # Negative rules (penalize bad behavior)
        negative_explanations = {
            'unverified_domain': f"Source domain is in list of suspicious domains.",
            'spelling_error_rate': f"Spelling error rate is {feature_value:.2%}, indicating poor quality.",
            'citation_count': "No citations or references found in the article.",
            'emotional_word_frequency': f"High frequency of emotional language ({feature_value:.2%}).",
            'sensational_word_frequency': f"High frequency of sensational words ({feature_value:.2%}).",
            'headline_body_overlap': f"Low overlap between headline and body text ({feature_value:.2%}).",
            'image_text_match': f"Image text does not match article content (similarity: {feature_value:.2%}).",
            'has_author': "Author information is missing.",
            'suspicious_image_properties': "Image has suspicious properties (low resolution or extreme aspect ratio).",
            'date_discrepancy_days': f"Publication date is {int(feature_value)} days from claimed event date."
        }
        
        return negative_explanations.get(feature_key, "Rule condition was met.")
    
    def _compute_date_discrepancy(self, publication_date_str, claimed_event_date_str):
        """Compute number of days between publication date and claimed event date."""
        try:
            # Try to parse dates in various formats
            pub_date = self._parse_date(publication_date_str)
            event_date = self._parse_date(claimed_event_date_str)
            
            if pub_date and event_date:
                delta = abs((pub_date - event_date).days)
                return delta
        except Exception as e:
            print(f"Date parsing error: {e}")
        
        return 0
    
    def _parse_date(self, date_str):
        """Parse date string in various formats."""
        if not date_str:
            return None
        
        # Common date formats
        formats = [
            '%Y-%m-%d',
            '%m/%d/%Y',
            '%d/%m/%Y',
            '%Y-%m-%d %H:%M:%S',
            '%B %d, %Y',
            '%b %d, %Y',
            '%d %B %Y',
            '%d %b %Y'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue
        
        return None

