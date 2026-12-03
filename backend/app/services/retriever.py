from pathlib import Path
import re
import math
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS

_STOP = set(ENGLISH_STOP_WORDS)


def _stem(t: str) -> str:
    # Minimal plural/verb-suffix stemming: products->product, returned->return, shipping->ship.
    for suf in ("ing", "ed", "es", "s"):
        if t.endswith(suf) and len(t) - len(suf) >= 4:
            return t[: -len(suf)]
    return t


def _analyze(text: str):
    toks = [_stem(t) for t in re.findall(r'[a-z0-9]+', text.lower()) if t not in _STOP]
    return toks + [f"{a} {b}" for a, b in zip(toks, toks[1:])]


class HybridPolicyRetriever:
    """Small hybrid retriever: BM25-like lexical + TF-IDF cosine over policy sections.

    Policy files are split into sections on '---' lines so answers cite the relevant
    section instead of a whole file. Scores are absolute (not max-normalised), so the
    `min_rag_score` threshold can actually reject unrelated questions.
    """

    def __init__(self, path: str):
        self.docs = []
        for p in sorted(Path(path).glob('*.txt')):
            text = p.read_text(encoding='utf-8')
            for part in re.split(r'^\s*---\s*$', text, flags=re.M):
                part = part.strip()
                if part:
                    self.docs.append({'source': p.name, 'text': part, 'tokens': self._tokens(part)})
        self.vectorizer = TfidfVectorizer(analyzer=_analyze, sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform([d['text'] for d in self.docs]) if self.docs else None

    def _tokens(self, text):
        return [_stem(t) for t in re.findall(r'[a-z0-9]+', text.lower()) if t not in _STOP]

    def _lexical(self, q_tokens, d):
        """Fraction of distinct query terms found in the section (0..1), lightly tf-weighted."""
        if not q_tokens:
            return 0.0
        tf = Counter(d['tokens'])
        uq = set(q_tokens)
        hit = sum(min(1.0, (1 + math.log(tf[t])) / 2) for t in uq if tf[t])
        return hit / len(uq)

    def search(self, query: str, k: int = 5):
        if not self.docs:
            return []
        q_tokens = self._tokens(query)
        qv = self.vectorizer.transform([query])
        dense = (self.matrix @ qv.T).toarray().ravel()
        candidates = []
        for i, d in enumerate(self.docs):
            lex = self._lexical(q_tokens, d)
            hybrid = 0.5 * lex + 0.5 * min(1.0, float(dense[i]) * 2)
            candidates.append({**d, 'lexical': round(lex, 4), 'tfidf': round(float(dense[i]), 4), 'score': round(hybrid, 4)})
        candidates.sort(key=lambda x: x['score'], reverse=True)
        return candidates[:k]


PolicyRetriever = HybridPolicyRetriever
