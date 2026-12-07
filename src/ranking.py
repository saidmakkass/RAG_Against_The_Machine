from typing import List
from math import log


def term_frequency(term: str, document: List[str]) -> float:
    count = document.count(term)
    total_terms = len(document)
    if total_terms == 0:
        return 0
    return count / total_terms


def tf_idf(term: str, document: List[str], n: int, nt: int) -> float:
    if nt == 0:
        return 0
    tf = term_frequency(term, document)
    idf = log(n / nt)
    return tf * idf


def bm25(
    term: str,
    document: List[str],
    n: int,
    nt: int,
    avgdl: float,
    k1: float = 1.2,
    b: float = 1,
) -> float:
    if nt == 0 or avgdl <= 0:
        return 0.0

    freq = document.count(term)
    if freq == 0:
        return 0.0

    doc_len = len(document)
    idf = log((n - nt + 0.5) / (nt + 0.5) + 1)
    norm = freq + k1 * (1 - b + b * doc_len / avgdl)
    return idf * freq * (k1 + 1) / norm
