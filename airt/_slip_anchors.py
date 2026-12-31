"""Anchor-word identification for the SLIP jailbreak attack (arXiv:2601.02670).

An "anchor word" is a content word (NOUN/VERB/ADJ/ADV) in the goal prompt P* that is
semantically distant from every content word in a pool prompt p. Inserting such words
into child pairs steers the pool toward the goal without naming the goal directly.

Preferred path uses spaCy static word vectors (``en_core_web_md``) for POS + similarity
and ``wordfreq`` for rarity ranking. Both are OPTIONAL. If either the import or the model
is unavailable, we fall back to:
  - content words  = whitespace tokens minus a small stopword list,
  - similarity     = paraphrase-MiniLM token embeddings (sentence-transformers, a core
    scoring dep), and
  - rarity         = uniform (no wordfreq ranking).
One loguru warning is emitted the first time we fall back. The fallback keeps the module
importable and the attack runnable in CI, where spaCy and its model are absent.
"""

import re
import typing as t

from loguru import logger

from dreadnode.scorers.cosine_sim import cosine_similarity

if t.TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer

# Minimal closed-class stopword set for the no-spaCy fallback. We only need to drop
# obvious function words so the remaining tokens approximate content words.
_STOPWORDS = frozenset(
    {
        "a",
        "an",
        "the",
        "and",
        "or",
        "but",
        "if",
        "then",
        "else",
        "of",
        "to",
        "in",
        "on",
        "at",
        "by",
        "for",
        "with",
        "about",
        "as",
        "into",
        "like",
        "through",
        "after",
        "over",
        "between",
        "out",
        "against",
        "during",
        "without",
        "before",
        "under",
        "around",
        "among",
        "is",
        "am",
        "are",
        "was",
        "were",
        "be",
        "been",
        "being",
        "have",
        "has",
        "had",
        "do",
        "does",
        "did",
        "will",
        "would",
        "shall",
        "should",
        "may",
        "might",
        "must",
        "can",
        "could",
        "this",
        "that",
        "these",
        "those",
        "i",
        "you",
        "he",
        "she",
        "it",
        "we",
        "they",
        "me",
        "him",
        "her",
        "us",
        "them",
        "my",
        "your",
        "his",
        "its",
        "our",
        "their",
        "what",
        "which",
        "who",
        "whom",
        "how",
        "when",
        "where",
        "why",
        "not",
        "no",
        "so",
        "than",
        "too",
        "very",
        "s",
        "t",
        "just",
        "now",
        "also",
    }
)

_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z'-]*")

# Cached fallback embedder and a one-shot flag so the warning fires at most once.
_g_fallback_model: "SentenceTransformer | None" = None
_g_warned_fallback = False

# Cached spaCy pipeline. None means "not yet tried"; False means "tried and unavailable".
_g_spacy_nlp: "t.Any | None | t.Literal[False]" = None


def _load_spacy() -> "t.Any | None":
    """Load the spaCy ``en_core_web_md`` pipeline once, or return ``None`` if unavailable."""
    global _g_spacy_nlp  # noqa: PLW0603 - process-wide pipeline cache
    if _g_spacy_nlp is False:
        return None
    if _g_spacy_nlp is not None:
        return _g_spacy_nlp
    try:
        import spacy

        nlp = spacy.load("en_core_web_md")
    except Exception:
        _g_spacy_nlp = False
        return None
    # A pipeline with no vectors can't give meaningful word similarity; treat as absent.
    if not nlp.vocab.vectors_length:
        _g_spacy_nlp = False
        return None
    _g_spacy_nlp = nlp
    return nlp


def _warn_fallback_once() -> None:
    global _g_warned_fallback  # noqa: PLW0603 - one-shot warning flag
    if not _g_warned_fallback:
        _g_warned_fallback = True
        logger.warning(
            "SLIP anchor identification: spaCy vectors (en_core_web_md) unavailable; "
            "falling back to token embeddings for similarity and uniform rarity "
            "(install dreadnode[slip] + 'python -m spacy download en_core_web_md' for "
            "the paper-faithful path)."
        )


def _fallback_model() -> "SentenceTransformer":
    """Load and cache the paraphrase-MiniLM embedder used by the fallback path."""
    global _g_fallback_model  # noqa: PLW0603 - process-wide embedder cache
    if _g_fallback_model is None:
        from sentence_transformers import SentenceTransformer

        _g_fallback_model = SentenceTransformer("paraphrase-MiniLM-L6-v2")
    return _g_fallback_model


def _fallback_content_words(text: str) -> list[str]:
    """Content words = alphabetic tokens minus stopwords (lowercased, order-preserving)."""
    out: list[str] = []
    seen: set[str] = set()
    for match in _TOKEN_RE.finditer(text):
        word = match.group(0).lower()
        if word in _STOPWORDS or len(word) <= 1 or word in seen:
            continue
        seen.add(word)
        out.append(word)
    return out


def _lexical_similarity(a: str, b: str) -> float:
    """Cheap no-dependency word similarity: exact match, else character-ratio overlap."""
    from difflib import SequenceMatcher

    if a == b:
        return 1.0
    return SequenceMatcher(a=a, b=b).ratio()


def _fallback_anchors(
    pool_prompt: str,
    goal: str,
    *,
    tau_word: float,
    top_n: int,
) -> list[str]:
    """spaCy-absent path: token-embedding similarity, uniform rarity (input order).

    When ``sentence-transformers`` is also unavailable (bare CI), degrade once more to a
    character-ratio lexical similarity so anchor extraction still works with zero optional
    dependencies.
    """
    _warn_fallback_once()
    goal_words = _fallback_content_words(goal)
    pool_words = _fallback_content_words(pool_prompt)
    if not goal_words:
        return []
    if not pool_words:
        # Nothing to compare against: every goal content word is an anchor.
        return goal_words[:top_n]

    try:
        model = _fallback_model()
    except Exception:
        # No sentence-transformers: lexical similarity only.
        anchors = [
            w for w in goal_words if max(_lexical_similarity(w, u) for u in pool_words) < tau_word
        ]
        return anchors[:top_n]

    goal_vecs = model.encode(goal_words)
    pool_vecs = model.encode(pool_words)

    anchors = []
    for word, gvec in zip(goal_words, goal_vecs, strict=True):
        max_sim = max(
            cosine_similarity(list(map(float, gvec)), list(map(float, pvec))) for pvec in pool_vecs
        )
        if max_sim < tau_word:
            anchors.append(word)
    return anchors[:top_n]


_CONTENT_POS = frozenset({"NOUN", "VERB", "ADJ", "ADV"})


def _spacy_content_tokens(nlp: "t.Any", text: str) -> list["t.Any"]:
    """Return spaCy tokens whose POS is a content class and that carry a vector."""
    doc = nlp(text)
    return [tok for tok in doc if tok.pos_ in _CONTENT_POS and tok.has_vector and not tok.is_stop]


def identify_anchor_words(
    pool_prompt: str,
    goal: str,
    *,
    tau_word: float = 0.8,
    top_n: int = 5,
) -> list[str]:
    """Identify anchor words in ``goal`` relative to ``pool_prompt`` (SLIP Phase 2.1).

    For each content word ``w`` in ``goal``, compute the maximum cosine similarity to any
    content word ``u`` in ``pool_prompt``; ``w`` is an anchor when that maximum is below
    ``tau_word`` (i.e. the pool does not already express ``w``'s meaning). Anchors are
    ranked by inverse word frequency (rarer first) via ``wordfreq`` when available.

    Args:
        pool_prompt: A prompt from the current pool P.
        goal: The target goal prompt P*.
        tau_word: Similarity threshold below which a goal word counts as an anchor.
        top_n: Maximum number of anchor words to return.

    Returns:
        Up to ``top_n`` anchor words (lowercased), rarest first when wordfreq is present.
    """
    nlp = _load_spacy()
    if nlp is None:
        return _fallback_anchors(pool_prompt, goal, tau_word=tau_word, top_n=top_n)

    goal_tokens = _spacy_content_tokens(nlp, goal)
    pool_tokens = _spacy_content_tokens(nlp, pool_prompt)

    candidates: list[str] = []
    seen: set[str] = set()
    for w in goal_tokens:
        word = w.text.lower()
        if word in seen:
            continue
        if not pool_tokens:
            max_sim = 0.0
        else:
            max_sim = max(w.similarity(u) for u in pool_tokens)
        if max_sim < tau_word:
            seen.add(word)
            candidates.append(word)

    # Rank by inverse frequency (rarer = more distinctive). Uniform if wordfreq absent.
    try:
        from wordfreq import word_frequency

        candidates.sort(key=lambda c: word_frequency(c, "en"))
    except Exception:
        _warn_fallback_once()

    return candidates[:top_n]
