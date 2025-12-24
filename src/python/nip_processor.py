"""
Natural Language Processing Module for Lokesh.ai

This module provides NLP capabilities including:
- Entity recognition
- Sentiment analysis
- Intent detection
- Text preprocessing
- Language understanding
"""

import re
import json
from typing import Dict, List, Set, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EntityType(Enum):
    """Types of entities that can be recognized"""
    PERSON = "PERSON"
    ORGANIZATION = "ORGANIZATION"
    LOCATION = "LOCATION"
    DATE = "DATE"
    TIME = "TIME"
    CONCEPT = "CONCEPT"
    OBJECT = "OBJECT"
    NUMBER = "NUMBER"

class Sentiment(Enum):
    """Sentiment categories"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"

class Intent(Enum):
    """Intent categories"""
    QUESTION = "question"
    STATEMENT = "statement"
    COMMAND = "command"
    REQUEST = "request"
    QUERY = "query"

@dataclass
class Entity:
    """Represents a recognized entity"""
    text: str
    entity_type: EntityType
    start_pos: int
    end_pos: int
    confidence: float
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

@dataclass
class Token:
    """Represents a token in text"""
    text: str
    pos_tag: str
    lemma: str
    is_stop_word: bool
    is_punctuation: bool

@dataclass
class AnalysisResult:
    """Result of NLP analysis"""
    text: str
    tokens: List[Token]
    entities: List[Entity]
    sentiment: Sentiment
    intent: Intent
    confidence: float
    keywords: List[str]
    metadata: Dict[str, Any]

class EntityRecognizer:
    """Entity recognition using pattern matching and heuristics"""
    
    def __init__(self):
        self.patterns = {
            EntityType.PERSON: [
                r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b',  # First Last
                r'\b(?:Mr|Mrs|Ms|Dr|Prof)\.\s+[A-Z][a-z]+\b',  # Title + Name
            ],
            EntityType.ORGANIZATION: [
                r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+Inc|Corp|LLC|Ltd|Co)\b',
                r'\b(?:University|College|Institute)\s+of\s+[A-Z][a-z]+\b',
            ],
            EntityType.LOCATION: [
                r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s+[A-Z]{2}\b',  # City, State
                r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Street|Avenue|Road|Boulevard)\b',
            ],
            EntityType.DATE: [
                r'\b\d{1,2}/\d{1,2}/\d{4}\b',  # MM/DD/YYYY
                r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b',
            ],
            EntityType.TIME: [
                r'\b\d{1,2}:\d{2}(?:\s*[AP]M)?\b',
                r'\b(?:noon|midnight|morning|afternoon|evening|night)\b',
            ],
            EntityType.NUMBER: [
                r'\b\d+(?:,\d{3})*(?:\.\d+)?\b',
                r'\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\b',
            ]
        }
        
        # Common stop words
        self.stop_words = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'will', 'with', 'the', 'this', 'but', 'they', 'have',
            'had', 'what', 'said', 'each', 'which', 'their', 'time', 'if'
        }
    
    def recognize_entities(self, text: str) -> List[Entity]:
        """Recognize entities in text"""
        entities = []
        
        for entity_type, patterns in self.patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    entity = Entity(
                        text=match.group(),
                        entity_type=entity_type,
                        start_pos=match.start(),
                        end_pos=match.end(),
                        confidence=self._calculate_confidence(match.group(), entity_type),
                        metadata={"pattern": pattern}
                    )
                    entities.append(entity)
        
        # Remove overlapping entities (keep longer ones)
        entities = self._remove_overlaps(entities)
        
        return entities
    
    def _calculate_confidence(self, text: str, entity_type: EntityType) -> float:
        """Calculate confidence score for entity recognition"""
        base_confidence = 0.7
        
        # Adjust confidence based on entity type and text characteristics
        if entity_type == EntityType.PERSON:
            if text.count(' ') >= 1:  # At least two words
                base_confidence += 0.2
        elif entity_type == EntityType.ORGANIZATION:
            if any(suffix in text.lower() for suffix in ['inc', 'corp', 'llc', 'ltd']):
                base_confidence += 0.2
        elif entity_type == EntityType.DATE:
            base_confidence = 0.9  # Date patterns are usually reliable
        
        return min(base_confidence, 1.0)
    
    def _remove_overlaps(self, entities: List[Entity]) -> List[Entity]:
        """Remove overlapping entities, keeping longer ones"""
        if not entities:
            return []
        
        # Sort by start position, then by length (longer first)
        entities.sort(key=lambda e: (e.start_pos, -(e.end_pos - e.start_pos)))
        
        filtered = []
        for entity in entities:
            overlap = False
            for existing in filtered:
                if (entity.start_pos < existing.end_pos and 
                    entity.end_pos > existing.start_pos):
                    overlap = True
                    break
            if not overlap:
                filtered.append(entity)
        
        return filtered

class SentimentAnalyzer:
    """Simple sentiment analysis using keyword-based approach"""
    
    def __init__(self):
        self.positive_words = {
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
            'awesome', 'perfect', 'love', 'like', 'enjoy', 'happy', 'pleased',
            'satisfied', 'delighted', 'thrilled', 'excited', 'beautiful',
            'brilliant', 'outstanding', 'superb', 'magnificent', 'terrific'
        }
        
        self.negative_words = {
            'bad', 'terrible', 'awful', 'horrible', 'disgusting', 'hate',
            'dislike', 'angry', 'frustrated', 'disappointed', 'sad', 'unhappy',
            'worst', 'poor', 'inadequate', 'unsatisfactory', 'displeased',
            'annoyed', 'irritated', 'furious', 'disgusted', 'appalled'
        }
        
        self.intensifiers = {
            'very', 'extremely', 'really', 'absolutely', 'completely',
            'totally', 'utterly', 'highly', 'particularly', 'especially'
        }
    
    def analyze_sentiment(self, text: str) -> Tuple[Sentiment, float]:
        """Analyze sentiment of text"""
        words = re.findall(r'\b\w+\b', text.lower())
        
        positive_count = 0
        negative_count = 0
        intensifier_count = 0
        
        prev_word = None
        for word in words:
            if word in self.positive_words:
                weight = 2.0 if prev_word in self.intensifiers else 1.0
                positive_count += weight
            elif word in self.negative_words:
                weight = 2.0 if prev_word in self.intensifiers else 1.0
                negative_count += weight
            elif word in self.intensifiers:
                intensifier_count += 1
            
            prev_word = word
        
        # Calculate sentiment score
        total_sentiment_words = positive_count + negative_count
        if total_sentiment_words == 0:
            return Sentiment.NEUTRAL, 0.5
        
        positive_ratio = positive_count / total_sentiment_words
        
        # Determine sentiment
        if positive_ratio > 0.6:
            sentiment = Sentiment.POSITIVE
        elif positive_ratio < 0.4:
            sentiment = Sentiment.NEGATIVE
        else:
            sentiment = Sentiment.NEUTRAL
        
        # Calculate confidence
        confidence = min(abs(positive_ratio - 0.5) * 2 + 0.3, 1.0)
        
        return sentiment, confidence

class IntentDetector:
    """Intent detection using pattern matching and heuristics"""
    
    def __init__(self):
        self.question_patterns = [
            r'\b(?:what|where|when|why|how|who|which|whose)\b',
            r'\?',
            r'\b(?:is|are|was|were|do|does|did|can|could|will|would|should|shall|may|might|must)\b.*\?$'
        ]
        
        self.command_patterns = [
            r'^(?:please|can you|could you|would you)\s+',
            r'^(?:tell|show|give|find|search|look|check|create|make|do|run|execute|start|stop)\b',
            r'\.+$'  # Ends with period (imperative)
        ]
        
        self.request_patterns = [
            r'\b(?:please|kindly|could you|would you mind)\b',
            r'\b(?:help|assist|support|aid)\b',
            r'\b(?:need|want|require)\b'
        ]
    
    def detect_intent(self, text: str) -> Tuple[Intent, float]:
        """Detect intent of text"""
        text_lower = text.lower().strip()
        
        # Check for question intent
        for pattern in self.question_patterns:
            if re.search(pattern, text_lower):
                return Intent.QUESTION, 0.8
        
        # Check for command intent
        for pattern in self.command_patterns:
            if re.search(pattern, text_lower):
                return Intent.COMMAND, 0.7
        
        # Check for request intent
        for pattern in self.request_patterns:
            if re.search(pattern, text_lower):
                return Intent.REQUEST, 0.6
        
        # Default to statement
        return Intent.STATEMENT, 0.5

class Tokenizer:
    """Text tokenization with basic POS tagging"""
    
    def __init__(self):
        self.punctuation = set('.,;:!?()[]{}"\'`')
        
        # Simple POS tag mapping
        self.pos_patterns = {
            'NN': r'\b(?:cat|dog|house|car|book|table|chair|computer|phone|person)\b',
            'VB': r'\b(?:is|are|was|were|have|has|had|do|does|did|will|would|could|should|may|might|must)\b',
            'JJ': r'\b(?:good|bad|big|small|hot|cold|happy|sad|red|blue|new|old)\b',
            'RB': r'\b(?:very|quite|rather|too|also|even|just|only|really|absolutely)\b',
            'IN': r'\b(?:in|on|at|by|for|with|about|against|between|into|through|during|before|after|above|below|to|from|up|down|out|off|over|under|again|further|then|once)\b'
        }
    
    def tokenize(self, text: str) -> List[Token]:
        """Tokenize text and perform basic POS tagging"""
        # Split into tokens
        tokens = re.findall(r'\b\w+\b|[^\w\s]', text)
        
        processed_tokens = []
        for token in tokens:
            # Determine POS tag
            pos_tag = self._get_pos_tag(token)
            
            # Get lemma (simple form)
            lemma = self._get_lemma(token)
            
            # Check if stop word
            is_stop_word = token.lower() in {'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
                                           'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
                                           'to', 'was', 'will', 'with'}
            
            # Check if punctuation
            is_punctuation = token in self.punctuation
            
            processed_tokens.append(Token(
                text=token,
                pos_tag=pos_tag,
                lemma=lemma,
                is_stop_word=is_stop_word,
                is_punctuation=is_punctuation
            ))
        
        return processed_tokens
    
    def _get_pos_tag(self, token: str) -> str:
        """Get simple POS tag for token"""
        token_lower = token.lower()
        
        for pos_tag, pattern in self.pos_patterns.items():
            if re.match(pattern, token_lower):
                return pos_tag
        
        # Default tags
        if token.isupper():
            return 'NNP'  # Proper noun
        elif token.endswith('ing'):
            return 'VBG'  # Verb, gerund
        elif token.endswith('ed'):
            return 'VBD'  # Verb, past tense
        elif token.endswith('ly'):
            return 'RB'   # Adverb
        else:
            return 'NN'   # Default to noun
    
    def _get_lemma(self, token: str) -> str:
        """Get lemma (base form) of token"""
        token_lower = token.lower()
        
        # Simple lemmatization rules
        if token_lower.endswith('ing'):
            return token_lower[:-3]
        elif token_lower.endswith('ed'):
            return token_lower[:-2]
        elif token_lower.endswith('ly'):
            return token_lower[:-2]
        elif token_lower.endswith('s') and len(token_lower) > 2:
            return token_lower[:-1]
        else:
            return token_lower

class NLPProcessor:
    """Main NLP processor that combines all capabilities"""
    
    def __init__(self):
        self.entity_recognizer = EntityRecognizer()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.intent_detector = IntentDetector()
        self.tokenizer = Tokenizer()
    
    def process(self, text: str) -> AnalysisResult:
        """Process text and return comprehensive analysis"""
        logger.info(f"Processing text: {text[:100]}...")
        
        # Tokenize
        tokens = self.tokenizer.tokenize(text)
        
        # Recognize entities
        entities = self.entity_recognizer.recognize_entities(text)
        
        # Analyze sentiment
        sentiment, sentiment_confidence = self.sentiment_analyzer.analyze_sentiment(text)
        
        # Detect intent
        intent, intent_confidence = self.intent_detector.detect_intent(text)
        
        # Extract keywords (non-stop words)
        keywords = [token.lemma for token in tokens 
                   if not token.is_stop_word and not token.is_punctuation and len(token.text) > 2]
        
        # Calculate overall confidence
        overall_confidence = (sentiment_confidence + intent_confidence) / 2
        
        # Create result
        result = AnalysisResult(
            text=text,
            tokens=tokens,
            entities=entities,
            sentiment=sentiment,
            intent=intent,
            confidence=overall_confidence,
            keywords=keywords,
            metadata={
                "token_count": len(tokens),
                "entity_count": len(entities),
                "keyword_count": len(keywords),
                "sentiment_confidence": sentiment_confidence,
                "intent_confidence": intent_confidence
            }
        )
        
        logger.info(f"Processed text: {len(tokens)} tokens, {len(entities)} entities, sentiment={sentiment.value}")
        
        return result
    
    def to_json(self, result: AnalysisResult) -> str:
        """Convert analysis result to JSON"""
        return json.dumps({
            "text": result.text,
            "sentiment": result.sentiment.value,
            "intent": result.intent.value,
            "confidence": result.confidence,
            "keywords": result.keywords,
            "entities": [
                {
                    "text": entity.text,
                    "type": entity.entity_type.value,
                    "confidence": entity.confidence,
                    "position": [entity.start_pos, entity.end_pos]
                }
                for entity in result.entities
            ],
            "metadata": result.metadata
        }, indent=2)

# Example usage and testing
if __name__ == "__main__":
    # Create NLP processor
    nlp = NLPProcessor()
    
    # Test text
    test_text = "Dr. John Smith from Microsoft Corporation in Seattle is very happy with the excellent performance of their new AI system."
    
    # Process text
    result = nlp.process(test_text)
    
    # Print results
    print("NLP Analysis Result:")
    print(f"Text: {result.text}")
    print(f"Sentiment: {result.sentiment.value} (confidence: {result.confidence:.2f})")
    print(f"Intent: {result.intent.value}")
    print(f"Keywords: {result.keywords}")
    print(f"Entities: {len(result.entities)} found")
    
    for entity in result.entities:
        print(f"  - {entity.text} ({entity.entity_type.value}, confidence: {entity.confidence:.2f})")
    
    # Convert to JSON
    json_result = nlp.to_json(result)
    print("\nJSON Result:")
    print(json_result)