"""
Sentiment Analysis Module

Analyzes customer sentiment in messages to detect frustration, anger,
or satisfaction levels. Used for escalation decisions and response tone.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
import re


@dataclass
class SentimentResult:
    """
    Result of sentiment analysis.
    
    Attributes:
        score: Sentiment score from -1.0 (very negative) to 1.0 (very positive)
        label: Human-readable label (very_negative, negative, neutral, positive, very_positive)
        confidence: Confidence score (0-1)
        indicators: List of detected sentiment indicators
    """
    score: float
    label: str
    confidence: float
    indicators: List[str]


class SentimentAnalyzer:
    """
    Analyzes sentiment in customer messages.
    
    This is a rule-based prototype. Production will use ML-based sentiment analysis.
    """
    
    # Negative words with intensity scores
    NEGATIVE_WORDS = {
        # Very negative (-1.0)
        'terrible': -1.0,
        'horrible': -1.0,
        'awful': -1.0,
        'disaster': -1.0,
        'catastrophic': -1.0,
        'useless': -0.9,
        'worthless': -0.9,
        'broken': -0.8,
        'failed': -0.7,
        'failure': -0.7,
        'error': -0.6,
        'errors': -0.6,
        'problem': -0.5,
        'problems': -0.5,
        'issue': -0.4,
        'issues': -0.4,
        'wrong': -0.5,
        'bad': -0.6,
        'worst': -1.0,
        'hate': -0.9,
        'angry': -0.8,
        'frustrated': -0.7,
        'frustrating': -0.7,
        'annoyed': -0.6,
        'annoying': -0.6,
        'disappointed': -0.6,
        'disappointing': -0.6,
        'ridiculous': -0.8,
        'unacceptable': -0.8,
        'outrageous': -0.9,
        'scam': -0.9,
        'fraud': -0.9,
        'garbage': -0.9,
        'waste': -0.7,
    }
    
    # Positive words with intensity scores
    POSITIVE_WORDS = {
        # Very positive (1.0)
        'amazing': 0.9,
        'excellent': 0.9,
        'fantastic': 0.9,
        'wonderful': 0.9,
        'outstanding': 0.9,
        'perfect': 1.0,
        'love': 0.8,
        'great': 0.7,
        'good': 0.5,
        'helpful': 0.6,
        'useful': 0.5,
        'awesome': 0.8,
        'awesome': 0.8,
        'thanks': 0.6,
        'thank': 0.6,
        'appreciate': 0.6,
        'happy': 0.7,
        'pleased': 0.7,
        'satisfied': 0.6,
        'impressed': 0.7,
        'recommend': 0.7,
        'best': 0.8,
        'superb': 0.9,
        'brilliant': 0.8,
    }
    
    # Intensifiers (multiply sentiment)
    INTENSIFIERS = {
        'very': 1.3,
        'really': 1.3,
        'extremely': 1.5,
        'absolutely': 1.5,
        'completely': 1.4,
        'totally': 1.3,
        'incredibly': 1.4,
        'so': 1.2,
        'super': 1.3,
        'highly': 1.3,
    }
    
    # Negators (flip sentiment)
    NEGATORS = {
        'not', 'no', "n't", 'never', 'nothing', 'neither', 'nowhere',
        'hardly', 'barely', 'scarcely'
    }
    
    # Urgency indicators (increase priority)
    URGENCY_WORDS = {
        'urgent': 0.8,
        'emergency': 0.9,
        'critical': 0.9,
        'asap': 0.7,
        'immediately': 0.8,
        'now': 0.6,
        'quick': 0.5,
        'fast': 0.4,
    }
    
    def analyze(self, text: str) -> SentimentResult:
        """
        Analyze sentiment in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            SentimentResult: Sentiment analysis result
        """
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        
        indicators = []
        total_score = 0.0
        word_count = 0
        
        # Analyze each word
        for i, word in enumerate(words):
            # Check for intensifier before word
            intensity = 1.0
            if i > 0:
                prev_word = words[i-1]
                if prev_word in self.INTENSIFIERS:
                    intensity = self.INTENSIFIERS[prev_word]
                    indicators.append(f"intensifier: {prev_word}")
            
            # Check for negator before word
            is_negated = False
            if i > 0:
                prev_word = words[i-1]
                if prev_word in self.NEGATORS or (prev_word.endswith("n") and i > 1 and words[i-2] == "ca"):
                    is_negated = True
                    indicators.append(f"negator: {prev_word}")
            
            # Check negative words
            if word in self.NEGATIVE_WORDS:
                score = self.NEGATIVE_WORDS[word] * intensity
                if is_negated:
                    score = -score * 0.5  # Negated negative is weakly positive
                total_score += score
                word_count += 1
                indicators.append(f"negative: {word} ({score:.2f})")
            
            # Check positive words
            elif word in self.POSITIVE_WORDS:
                score = self.POSITIVE_WORDS[word] * intensity
                if is_negated:
                    score = -score * 0.5  # Negated positive is weakly negative
                total_score += score
                word_count += 1
                indicators.append(f"positive: {word} ({score:.2f})")
        
        # Check for ALL CAPS (anger indicator)
        if text.isupper() and len(text) > 10:
            total_score -= 0.3
            indicators.append("ALL_CAPS (anger indicator)")
        
        # Check for multiple exclamation marks
        exclamation_count = text.count('!') + text.count('!!!')
        if exclamation_count >= 2:
            total_score -= 0.1 * min(exclamation_count, 3)
            indicators.append(f"multiple_exclamations: {exclamation_count}")
        
        # Check for urgency words
        for word in words:
            if word in self.URGENCY_WORDS:
                indicators.append(f"urgency: {word}")
        
        # Calculate final score
        if word_count > 0:
            # Normalize by word count but cap at -1 to 1
            final_score = max(-1.0, min(1.0, total_score / max(word_count, 1)))
        else:
            final_score = 0.0  # Neutral if no sentiment words found
        
        # Determine label
        label = self._score_to_label(final_score)
        
        # Calculate confidence
        confidence = self._calculate_confidence(indicators, word_count)
        
        return SentimentResult(
            score=round(final_score, 3),
            label=label,
            confidence=round(confidence, 2),
            indicators=indicators[:10]  # Limit indicators
        )
    
    def _score_to_label(self, score: float) -> str:
        """Convert score to human-readable label."""
        if score <= -0.6:
            return "very_negative"
        elif score <= -0.2:
            return "negative"
        elif score < 0.2:
            return "neutral"
        elif score < 0.6:
            return "positive"
        else:
            return "very_positive"
    
    def _calculate_confidence(self, indicators: List[str], word_count: int) -> float:
        """Calculate confidence score."""
        if not indicators:
            return 0.3  # Low confidence if no indicators
        
        # Base confidence on number of indicators
        indicator_confidence = min(0.5 + (len(indicators) * 0.1), 0.9)
        
        # Boost confidence with more words analyzed
        word_confidence = min(0.5 + (word_count * 0.05), 0.9)
        
        return (indicator_confidence + word_confidence) / 2
    
    def needs_escalation(self, sentiment: SentimentResult) -> bool:
        """
        Determine if sentiment requires escalation.
        
        Args:
            sentiment: Sentiment analysis result
            
        Returns:
            bool: Whether escalation is needed
        """
        # Escalate on very negative sentiment
        if sentiment.label == "very_negative":
            return True
        
        # Escalate on negative with high confidence
        if sentiment.label == "negative" and sentiment.confidence > 0.7:
            return True
        
        return False
    
    def get_response_tone(self, sentiment: SentimentResult) -> str:
        """
        Get recommended response tone based on sentiment.
        
        Args:
            sentiment: Sentiment analysis result
            
        Returns:
            str: Recommended tone
        """
        if sentiment.label == "very_negative":
            return "empathetic_apologetic"
        elif sentiment.label == "negative":
            return "empathetic_helpful"
        elif sentiment.label == "neutral":
            return "professional_helpful"
        elif sentiment.label == "positive":
            return "friendly_enthusiastic"
        else:  # very_positive
            return "warm_grateful"


# Convenience function
def analyze_sentiment(text: str) -> SentimentResult:
    """
    Convenience function to analyze sentiment.
    
    Args:
        text: Text to analyze
        
    Returns:
        SentimentResult: Sentiment analysis result
    """
    analyzer = SentimentAnalyzer()
    return analyzer.analyze(text)
