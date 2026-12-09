"""Text cleaning used before classification.

The steps mirror section 3 of notebooks/support_ticket_pipeline.ipynb, so a ticket typed in the app is
cleaned the same way as the training tickets:
1. Unicode normalisation (NFKC) and curly quotes / dashes replaced by plain ASCII.
2. Whitespace collapsed.
3. Personal data (e-mails, URLs, order IDs, phones, addresses, names) replaced by placeholders such as [EMAIL].
"""

from __future__ import annotations

import re
import unicodedata

# Same mapping as the notebook and the dashboard.
PUNCT = {
    "‘": "'", "’": "'", "“": '"', "”": '"',
    "–": "-", "—": "-", "…": "...", " ": " ",
}

# Same patterns as the notebook's anonymiser (exported in models/tfidf_model.json as "pii_patterns").
DEFAULT_PII_PATTERNS = {
    "[EMAIL]": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    "[URL]": r"https?://\S+|www\.\S+",
    "[ORDER_ID]": r"(?i)\b(?:order|ord|ref|reference|invoice)\s*(?:no\.?|number|#|id)?\s*[:#]?\s*[A-Z0-9-]*\d[A-Z0-9-]{3,}\b",
    "[PHONE]": r"\+?\d[\d\s().-]{8,}\d",
    "[ADDRESS]": r"(?i)\b\d{1,5}\s+(?:[A-Z][a-z]+\s){1,3}(?:street|st|road|rd|avenue|ave|lane|ln|boulevard|blvd|drive|dr)\b",
    "[NAME]": r"\b(?:[Mm]y name is|[Rr]egards,|[Tt]hanks,|[Cc]heers,)\s+[A-Z][a-z]+(?:\s[A-Z][a-z]+)?",
}


def compile_pii(patterns: dict[str, str] | None = None) -> list[tuple[str, re.Pattern]]:
    """Compile the anonymisation regexes once."""
    return [(token, re.compile(p)) for token, p in (patterns or DEFAULT_PII_PATTERNS).items()]


_DEFAULT_PII = compile_pii()


def anonymise(text: str, pii: list[tuple[str, re.Pattern]] | None = None) -> tuple[str, dict[str, int]]:
    """Replace personal data with placeholders. Returns the new text and the count per placeholder."""
    counts: dict[str, int] = {}
    for token, pattern in pii or _DEFAULT_PII:
        text, n = pattern.subn(token, text)
        if n:
            counts[token] = n
    return text, counts


def clean_text(text: str, pii: list[tuple[str, re.Pattern]] | None = None) -> str:
    """Normalise, collapse whitespace and anonymise one ticket."""
    text = unicodedata.normalize("NFKC", str(text))
    for a, b in PUNCT.items():
        text = text.replace(a, b)
    text = re.sub(r"\s+", " ", text).strip()
    text, _ = anonymise(text, pii)
    return text


def latin_share(text: str) -> float:
    """Share of letters that are basic Latin (a-z). Used to warn about non-English input."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 1.0
    return sum(c.isascii() for c in letters) / len(letters)
