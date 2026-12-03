import nltk
from typing import List
from string import punctuation
from pathlib import Path


def clean_text(text: str) -> str:
    text = text.lower()
    text = text.translate(str.maketrans("", "", punctuation))

    return text


def load_stopwords() -> set:
    stopwords_path = Path("utils") / "stopwords.txt"
    try:
        with stopwords_path.open() as f:
            data = f.read()
    except OSError:
        raise RuntimeError(f"Failed to load {stopwords_path}")
    stopwords = {clean_text(s) for s in data.splitlines()}
    return stopwords


def tokenize_text(text: str) -> List[str]:
    stopwords = load_stopwords()
    snowball = nltk.stem.SnowballStemmer("english")

    tokens = []
    text = clean_text(text)
    terms = text.split()
    for term in terms:
        stem = snowball.stem(term)
        if stem not in stopwords:
            tokens.append(stem)

    return tokens
