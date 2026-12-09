"""TF-IDF + logistic regression ticket router.

The model was trained in notebooks/support_ticket_pipeline.ipynb (section 7) with scikit-learn and exported
in section 13 as plain numbers: vocabulary, IDF weights, coefficients and intercepts. This file rebuilds the
prediction from those numbers in plain Python, so the app needs no GPU and no pickled objects.
tests/test_model.py checks that the result matches scikit-learn's own probabilities.

Prediction for one ticket:
1. clean the text (src/preprocessing.py);
2. split into lower-case words of 2+ characters, then add word pairs (bigrams);
3. TF-IDF: (1 + log count) x IDF for each known term, then L2-normalise the vector;
4. queue: softmax over 6 linear scores; urgency: sigmoid of one linear score, compared to the threshold
   chosen on validation (the best precision among thresholds that reach 0.90 recall).
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from .preprocessing import clean_text, compile_pii, latin_share

DEFAULT_MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "tfidf_model.json"
MAX_CHARS = 2000            # longer input is cut, and the app says so
LOW_CONFIDENCE = 0.50       # below this queue probability, the app suggests a human check
# Very common English words: a ticket of 4+ words with none of them is probably not English.
ENGLISH_HINTS = {"the", "a", "an", "i", "my", "me", "is", "was", "it", "to", "and", "of", "for", "in", "on",
                 "not", "no", "can", "have", "has", "but", "this", "that", "with", "you", "your", "please"}


@dataclass
class Prediction:
    text: str                                   # cleaned text the model saw
    queue: str
    probs: dict[str, float]                     # queue -> probability, highest first
    p_urgent: float
    urgent: bool
    threshold: float
    known_terms: int                            # how many terms of the ticket are in the vocabulary
    top_terms: list[tuple[str, float]] = field(default_factory=list)  # words that pushed towards the queue
    warnings: list[str] = field(default_factory=list)

    @property
    def confidence(self) -> float:
        return self.probs[self.queue]


class TicketRouter:
    def __init__(self, model_path: str | Path = DEFAULT_MODEL_PATH):
        with open(model_path, encoding="utf-8") as f:
            m = json.load(f)
        vec = m["vectorizer"]
        self.vocab = {term: i for i, term in enumerate(vec["vocabulary"])}
        self.terms = vec["vocabulary"]
        self.idf = vec["idf"]
        self.ngram_range = tuple(vec["ngram_range"])
        self.sublinear_tf = vec["sublinear_tf"]
        self.token_re = re.compile(vec["token_pattern"])
        self.classes = m["category"]["classes"]
        self.cat_coef = m["category"]["coef"]
        self.cat_intercept = m["category"]["intercept"]
        self.urg_coef = m["urgency"]["coef"]
        self.urg_intercept = m["urgency"]["intercept"]
        self.threshold = m["urgency"]["threshold"]
        self.pii = compile_pii(m.get("pii_patterns"))
        self.parity_samples = m.get("parity_samples", [])

    # ---- features -------------------------------------------------------------------------------
    def _ngrams(self, text: str) -> list[str]:
        tokens = self.token_re.findall(text.lower())
        lo, hi = self.ngram_range
        out = list(tokens) if lo <= 1 else []
        for n in range(max(2, lo), hi + 1):
            out += [" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]
        return out

    def vectorize(self, text: str) -> dict[int, float]:
        counts: dict[int, int] = {}
        for term in self._ngrams(text):
            j = self.vocab.get(term)
            if j is not None:
                counts[j] = counts.get(j, 0) + 1
        x = {j: (1 + math.log(c) if self.sublinear_tf else c) * self.idf[j] for j, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in x.values())) or 1.0
        return {j: v / norm for j, v in x.items()}

    # ---- prediction -----------------------------------------------------------------------------
    def predict(self, raw_text: str) -> Prediction:
        if raw_text is None or not str(raw_text).strip():
            raise ValueError("The ticket is empty. Type the customer's message.")
        warnings: list[str] = []
        raw_text = str(raw_text)
        if len(raw_text) > MAX_CHARS:
            raw_text = raw_text[:MAX_CHARS]
            warnings.append(f"The ticket was longer than {MAX_CHARS} characters; only the start was used.")

        text = clean_text(raw_text, self.pii)
        x = self.vectorize(text)

        z = [sum(v * w[j] for j, v in x.items()) + b for w, b in zip(self.cat_coef, self.cat_intercept)]
        mx = max(z)
        e = [math.exp(v - mx) for v in z]
        s = sum(e)
        probs = {c: v / s for c, v in zip(self.classes, e)}
        queue = max(probs, key=probs.get)

        u = sum(v * self.urg_coef[j] for j, v in x.items()) + self.urg_intercept
        p_urgent = 1 / (1 + math.exp(-u))

        k = self.classes.index(queue)
        contrib = sorted(((self.terms[j], v * self.cat_coef[k][j]) for j, v in x.items()),
                         key=lambda t: t[1], reverse=True)
        top_terms = [(t, round(c, 3)) for t, c in contrib if c > 0][:5]

        if not x:
            warnings.append("None of these words appear in the training data, so the answer is only the "
                            "class prior. Route this ticket by hand.")
        elif len(x) <= 2:
            warnings.append("Only a few words are known to the model; treat the answer with caution.")
        words = re.findall(r"[a-z]+", text.lower())
        if latin_share(text) < 0.6 or (len(words) >= 4 and not set(words) & ENGLISH_HINTS):
            warnings.append("The model was trained on English tickets only; this text looks like another "
                            "language or script.")
        if x and probs[queue] < LOW_CONFIDENCE:
            warnings.append(f"Low confidence ({probs[queue]:.0%}); a human should check the queue.")

        return Prediction(
            text=text,
            queue=queue,
            probs=dict(sorted(probs.items(), key=lambda kv: kv[1], reverse=True)),
            p_urgent=p_urgent,
            urgent=p_urgent >= self.threshold,
            threshold=self.threshold,
            known_terms=len(x),
            top_terms=top_terms,
            warnings=warnings,
        )

    def route_many(self, texts) -> list[dict]:
        """Route a list of tickets (used by the CSV tab). Empty or missing tickets are reported, not routed.
        Keys start with pred_ so they never clash with columns already in the user's file."""
        rows = []
        for t in texts:
            if t is None or (isinstance(t, float) and math.isnan(t)) or not str(t).strip():
                rows.append({"pred_queue": None, "pred_confidence": None, "pred_urgent": None,
                             "pred_note": "empty ticket"})
                continue
            p = self.predict(str(t))
            rows.append({"pred_queue": p.queue, "pred_confidence": round(p.confidence, 3),
                         "pred_urgent": p.urgent, "pred_note": " ".join(p.warnings)})
        return rows

    def max_parity_gap(self) -> float:
        """Largest probability difference against scikit-learn on the exported test tickets."""
        worst = 0.0
        for s in self.parity_samples:
            p = self.predict(s["text"])
            worst = max(worst, abs(p.p_urgent - s["p_urgent"]),
                        *(abs(p.probs[c] - s["cat_probs"][i]) for i, c in enumerate(self.classes)))
        return worst
