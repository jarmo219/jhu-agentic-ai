"""Three improvements that came out of building Sentinel Finance.

Each one fixes a failure I saw in testing. They are rewritten here as small,
standalone examples with fictional companies, so they run with plain Python:
no API key, no model and no course material.

1. Retrieval coverage  - notice when a search misses something the user named
2. Meaning-safe edits  - tone down a claim without reversing a negative sentence
3. Answer checks       - test whether an answer is consistent, not just safe
"""
import math
import re
from collections import Counter
from dataclasses import dataclass


# ── 1. Retrieval coverage ─────────────────────────────────────────────────────

@dataclass(frozen=True)
class Chunk:
    """A piece of a document, with the name of the document it came from."""
    source: str
    text: str


def _words(text):
    """Return word counts, the simplest possible stand-in for an embedding."""
    return Counter(re.findall(r"[a-z]+", text.lower()))


class TinyIndex:
    """A toy vector store: cosine similarity over word counts."""

    def __init__(self, chunks):
        self.chunks = list(chunks)

    @property
    def sources(self):
        """Names of every document in the index."""
        return {c.source for c in self.chunks}

    def search(self, query, k, source=None):
        """Return the k most similar chunks, optionally from one document only."""
        q = _words(query)

        def score(chunk):
            c = _words(chunk.text)
            dot = sum(q[w] * c[w] for w in q)
            size = math.sqrt(sum(v * v for v in q.values()) * sum(v * v for v in c.values()))
            return dot / size if size else 0.0

        pool = [c for c in self.chunks if source in (None, c.source)]
        return sorted(pool, key=score, reverse=True)[:k]


def named_sources(text, aliases):
    """Return the sources whose name or alias appears in the text as whole words."""
    return {source for source, names in aliases.items()
            if any(re.search(rf"\b{re.escape(n)}\b", text, re.IGNORECASE) for n in names)}


def search_with_coverage(index, query, aliases, k=4, top_up=2):
    """Search as normal, then fill in any named source the search missed.

    Returns (chunks, added, unavailable):
      added        sources the first search missed, now topped up
      unavailable  sources the user named that have no document at all

    Why: one top-k search over a shared index can be filled by a few sources.
    Reporting both lists stops the model from quietly covering a gap by guessing.
    """
    chunks = index.search(query, k)
    missed = named_sources(query, aliases) - {c.source for c in chunks}
    added = sorted(missed & index.sources)
    unavailable = sorted(missed - index.sources)
    for source in added:
        chunks += index.search(query, top_up, source=source)
    return chunks, added, unavailable


def label_context(chunks):
    """Join chunks for a prompt, each headed by its source so citations are real."""
    return "\n\n".join(f"[{c.source} report]\n{c.text}" for c in chunks)


# ── 2. Meaning-safe edits ─────────────────────────────────────────────────────

NEGATIVE = re.compile(r"\b(no|not|never|cannot|without|nothing)\b|n['’]t\b", re.IGNORECASE)
CLAUSE_BREAK = re.compile(r"[.!?;\n]|\b(?:but|yet|however|although)\b", re.IGNORECASE)


def soften_naive(text, rules):
    """Replace every match. Included to show what goes wrong."""
    for pattern, replacement in rules.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    return text


def soften(text, rules):
    """Replace over-confident wording, but leave negative clauses alone.

    Why: swapping a strong word for a weak one tones down a positive claim, but
    changes the meaning of a negative one. "Not proven" is already cautious.
    """
    def edit(match, replacement):
        before = CLAUSE_BREAK.split(match.string[:match.start()])[-1]
        return match.group(0) if NEGATIVE.search(before) else replacement

    for pattern, replacement in rules.items():
        text = re.sub(pattern, lambda m, r=replacement: edit(m, r), text, flags=re.IGNORECASE)
    return text


# ── 3. Answer checks ──────────────────────────────────────────────────────────

NOT_COVERED = re.compile(
    r"\bnot (?:\w+ )?(?:detailed|covered|mentioned|included|available)\b", re.IGNORECASE)


def false_gaps(answer, index, aliases):
    """Return sources the answer says are missing, although the index has them."""
    found = set()
    for sentence in re.split(r"(?<=[.!?])\s+|\n", answer):
        if NOT_COVERED.search(sentence):
            found |= named_sources(sentence, aliases) & index.sources
    return sorted(found)


def lower_claim_contradictions(ranking, values, name):
    """Check a claim that `name` ranks low because its figure is lower.

    Returns everything ranked above it whose figure is actually lower still.
    An empty list means the claim agrees with the numbers.
    """
    above = ranking[:ranking.index(name)]
    return [other for other in above if values[other] < values[name]]
