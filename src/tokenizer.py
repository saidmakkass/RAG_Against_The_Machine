import nltk
from typing import List
from string import punctuation
from pathlib import Path

clean = dict()


def clean_text(text: str) -> str:
    if text in clean:
        return clean[text]
    cleaned = text.lower()
    cleaned = cleaned.translate(str.maketrans("", "", punctuation))
    clean[text] = cleaned
    return cleaned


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
    # snowball = nltk.stem.SnowballStemmer("english")
    stemmer = nltk.stem.PorterStemmer()

    tokens = []
    terms = text.split()
    terms = [clean_text(t) for t in terms]
    for term in terms:
        stem = stemmer.stem(term)
        if stem not in stopwords:
            tokens.append(stem)

    return tokens
