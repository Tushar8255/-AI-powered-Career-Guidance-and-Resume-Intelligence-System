"""Deterministic NLP tokenization without downloading NLTK corpora."""
from nltk.tokenize import RegexpTokenizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from collections import Counter

TOKENIZER = RegexpTokenizer(r'(?i)c\+\+|c#|[a-z0-9]+(?:[.-][a-z0-9]+)*')

def tokenize(text: str) -> list[str]:
    return [t for t in TOKENIZER.tokenize(text.lower()) if t not in ENGLISH_STOP_WORDS and (len(t)>1 or t=='c')]

def preprocess_text(text: str) -> str:
    return ' '.join(tokenize(text))

def extract_keywords(text: str, limit: int = 15) -> list[str]:
    return [word for word, _ in Counter(tokenize(text)).most_common(limit)]
