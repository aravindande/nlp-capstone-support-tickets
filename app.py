"""Streamlit web app: route a customer-support ticket to a queue and flag urgent tickets.

Run:  streamlit run app.py
Model logic is in src/model.py; styling is in src/ui.py and .streamlit/config.toml.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src import ui
from src.model import MAX_CHARS, TicketRouter

ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "dashboard" / "results.json"
MAX_BATCH_ROWS = 5000

EXAMPLES = {
    "💳 Billing": "I was charged twice for the same order",
    "🚚 Delivery": "My parcel says delivered but it never arrived",
    "↩️ Returns": "I want to return these shoes, they don't fit",
    "👤 Account": "I can't log in, the password reset email never comes",
    "✨ Other": "Please add a gift message to my order",
}

st.set_page_config(page_title="Support Ticket Router", page_icon="📨", layout="wide")
st.markdown(ui.CSS, unsafe_allow_html=True)


@st.cache_resource
def load_router() -> TicketRouter:
    return TicketRouter()


@st.cache_data
def load_results() -> dict | None:
    try:
        return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


router = load_router()
results = load_results()

st.markdown(ui.hero(), unsafe_allow_html=True)
if results:
    c = results["criteria"]
    st.markdown(ui.kpis([
        (f"{c['macro_f1']['achieved']:.2f}", "Queue macro F1 (DistilBERT, test)", "ok" if c["macro_f1"]["met"] else "no"),
        (f"{c['misroute_reduction']['achieved']:.0%}", "Fewer misrouted tickets", "ok" if c["misroute_reduction"]["met"] else "no"),
        (f"{c['urgent_recall']['achieved']:.2f}", "Urgent-ticket recall", "ok" if c["urgent_recall"]["met"] else "no"),
        (f"{results['test_scores']['TF-IDF + LR']['category']['macro_f1']:.2f}", "Macro F1 of the model in this app", None),
    ]), unsafe_allow_html=True)

tab_one, tab_batch, tab_about = st.tabs(["🎫  Route a ticket", "📄  Route a CSV file", "📊  Model & results"])

# ---- one ticket ---------------------------------------------------------------------------------
with tab_one:
    st.markdown("<div class='ex-label'>✨ TRY AN EXAMPLE</div>", unsafe_allow_html=True)
    cols = st.columns(len(EXAMPLES))
    for col, (label, ex) in zip(cols, EXAMPLES.items()):
        if col.button(label, width="stretch"):
            st.session_state["ticket"] = ex
    text = st.text_area("Customer message", key="ticket", height=110,
                        placeholder="e.g. My payment failed and I need help urgently",
                        max_chars=MAX_CHARS * 2)
    clicked = st.button("Route ticket  →", type="primary")

    if clicked or text:
        try:
            p = router.predict(text)
        except ValueError as err:
            st.info(str(err), icon="✍️")
        else:
            for w in p.warnings:
                st.warning(w, icon="⚠️")
            a, b = st.columns([1.15, 1])
            a.markdown(ui.result_card(p.queue, p.confidence), unsafe_allow_html=True)
            b.markdown(ui.lane_card(p.urgent, p.p_urgent, p.threshold, p.known_terms), unsafe_allow_html=True)
            st.write("")
            a, b = st.columns([1.15, 1])
            a.markdown(ui.prob_card(p.probs), unsafe_allow_html=True)
            b.markdown(ui.why_card(p.top_terms, p.text), unsafe_allow_html=True)
            st.caption("ℹ️ The urgent flag is weak: the dataset's urgency labels contradict themselves "
                       "(58 of 66 repeated sentences have conflicting labels). See *Model & results*.")
    else:
        st.markdown(ui.how_it_works(), unsafe_allow_html=True)
        st.markdown(ui.queue_grid(), unsafe_allow_html=True)

# ---- batch --------------------------------------------------------------------------------------
with tab_batch:
    st.markdown("Upload a CSV with a **`ticket`** column. If it also has **`expected_queue`**, the app "
                "measures accuracy. Example files are in `data/`.")
    upload = st.file_uploader("CSV file", type=["csv"], label_visibility="collapsed")
    if upload is not None:
        try:
            df = pd.read_csv(upload)
        except Exception as err:  # malformed file, wrong encoding, empty file...
            st.error(f"Could not read this file as CSV: {err}")
            df = None
        if df is not None:
            cols_lower = {str(c).lower().strip(): c for c in df.columns}
            if "ticket" not in cols_lower:
                st.error(f"No `ticket` column. Columns found: {', '.join(map(str, df.columns)) or 'none'}.")
            else:
                if len(df) > MAX_BATCH_ROWS:
                    st.warning(f"Only the first {MAX_BATCH_ROWS} rows are routed.")
                    df = df.head(MAX_BATCH_ROWS)
                rows = []
                for t in df[cols_lower["ticket"]]:
                    if pd.isna(t) or not str(t).strip():
                        rows.append({"queue": None, "confidence": None, "urgent": None, "note": "empty ticket"})
                        continue
                    p = router.predict(str(t))
                    rows.append({"queue": p.queue, "confidence": round(p.confidence, 3),
                                 "urgent": p.urgent, "note": " ".join(p.warnings)})
                out = pd.concat([df.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
                routed = out["queue"].notna()
                items = [(f"{int(routed.sum())}", "Tickets routed", None),
                         (f"{int(out['urgent'].fillna(False).astype(bool).sum())}", "Flagged urgent", None),
                         (f"{(out['note'].fillna('') != '').sum()}", "Need a human check", None)]
                if "expected_queue" in cols_lower:
                    exp = out[cols_lower["expected_queue"]].astype(str).str.strip().str.lower()
                    acc = (exp[routed] == out.loc[routed, "queue"]).mean() if routed.any() else float("nan")
                    items.insert(0, (f"{acc:.0%}", "Accuracy vs expected_queue", None))
                st.markdown(ui.kpis(items[:4]), unsafe_allow_html=True)
                counts = out["queue"].value_counts()
                st.markdown(ui.prob_card((counts / counts.sum()).to_dict(), "Share of tickets per queue"),
                            unsafe_allow_html=True)
                st.write("")
                st.dataframe(out, width="stretch", hide_index=True)
                st.download_button("⬇️  Download routed CSV", out.to_csv(index=False).encode("utf-8"),
                                   "routed_tickets.csv", "text/csv")

# ---- about --------------------------------------------------------------------------------------
with tab_about:
    gap = router.max_parity_gap()
    st.success(f"This app's predictions match scikit-learn on {len(router.parity_samples)} test tickets "
               f"(largest probability difference {gap:.4f}).", icon="✅")
    if results is None:
        st.info("`dashboard/results.json` not found, so the results table is hidden.")
    else:
        rows = []
        for name, s in results["test_scores"].items():
            rows.append({"Model": name,
                         "Validation macro F1": results["val_scores"].get(name, {}).get("category", {}).get("macro_f1"),
                         "Test macro F1": s["category"]["macro_f1"],
                         "Test accuracy": s["category"]["accuracy"],
                         "Urgent recall": s["urgency"].get("recall"),
                         "Urgent precision": s["urgency"].get("precision")})
        st.subheader("Held-out test set · 271 tickets, scored once")
        st.dataframe(pd.DataFrame(rows).round(3), hide_index=True, width="stretch",
                     column_config={"Test macro F1": st.column_config.ProgressColumn(
                         "Test macro F1", min_value=0, max_value=1, format="%.2f")})
        st.caption("DistilBERT was chosen on validation and is the best model. This app uses TF-IDF + LR "
                   "(0.85 test macro F1) because it runs instantly on a laptop with no GPU and is explainable.")
    st.markdown(ui.queue_grid(), unsafe_allow_html=True)
    st.markdown("<div class='section-title'>Honest <span>limits</span></div>", unsafe_allow_html=True)
    st.markdown("- **Small, templated dataset:** 1,332 tickets after cleaning, median 6 words.\n"
                "- **Urgency labels are close to random**, so the urgent flag is weak.\n"
                "- **English only**; the 16 → 6 queue mapping is a team decision.\n\n"
                "Details: `docs/data_audit.md` and `docs/WALKTHROUGH.md`.")

st.markdown(ui.footer(), unsafe_allow_html=True)
