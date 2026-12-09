"""Run with:  python tests/test_model.py   (or  python -m pytest tests)"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.model import TicketRouter  # noqa: E402
from src.preprocessing import clean_text  # noqa: E402

router = TicketRouter()


def test_matches_scikit_learn():
    assert router.max_parity_gap() < 0.002


def test_typical_ticket():
    assert router.predict("I was charged twice for my order").queue == "billing"


def test_empty_ticket_is_rejected():
    for bad in ["", "   ", None]:
        try:
            router.predict(bad)
        except ValueError:
            continue
        raise AssertionError(f"{bad!r} should raise ValueError")


def test_unknown_words_warn():
    assert router.predict("xyzzy qwertz").warnings


def test_non_english_warns():
    assert router.predict("Je n'ai pas reçu mon colis, c'est inadmissible").warnings


def test_anonymisation():
    t = clean_text("Contact me at jane.doe@mail.com, order #AB12345")
    assert "[EMAIL]" in t and "jane" not in t


def test_long_ticket_is_cut():
    assert router.predict("refund " * 1000).warnings


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
