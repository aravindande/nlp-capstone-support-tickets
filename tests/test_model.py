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


def test_route_many_handles_blanks():
    rows = router.route_many(["I was charged twice", "", None, float("nan"), "   "])
    assert rows[0]["pred_queue"] == "billing"
    assert all(r["pred_queue"] is None and r["pred_note"] == "empty ticket" for r in rows[1:])


def test_example_csv_accuracy():
    import csv
    path = Path(__file__).resolve().parent.parent / "data" / "new_tickets_example.csv"
    with open(path, encoding="utf-8") as f:
        data = list(csv.DictReader(f))
    rows = router.route_many([d["ticket"] for d in data])
    acc = sum(r["pred_queue"] == d["expected_queue"] for r, d in zip(rows, data)) / len(data)
    print(f"   example CSV accuracy: {acc:.0%} on {len(data)} tickets")
    assert acc >= 0.5


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
