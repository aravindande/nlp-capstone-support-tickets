# nlp-capstone-support-tickets: support ticket classification and routing

NLP capstone · Master 2 DSBA, EDC Paris Business School · 

Team: Aravind ANDE · Harshita SANIGANDLA · Mohammad Rahil

### 🚀 [Open the live app → nlp-capstone-support-tickets.streamlit.app](https://nlp-capstone-support-tickets.streamlit.app)

Hosted free on Streamlit Community Cloud from this repository's `main` branch. If the page says the app is
asleep, click **"Yes, get this app back up!"** and wait about 30 seconds.

---

## 1. Problem

An online retailer reads every support e-mail by hand and forwards it to a team. Tickets land in the wrong
queue and bounce between teams, and urgent problems (money taken twice, account locked) wait in the general
queue.

**Users:** the support desk's first-line agents and their team leads.

**What the app does:** you type a customer message (or upload a CSV of messages) and get back
1. the **queue**: billing, delivery, returns, product, account or other;
2. an **urgent flag** for the priority lane;
3. the words that drove the decision, and a warning when the model should not be trusted.

Example: *"I was charged twice for the same order"* → **billing** (97% confidence), with *charged* and
*was charged* as the deciding words.

**Why NLP:** the only input is free text. The existing alternative is a person reading each ticket, or
keyword rules. We measured keyword rules: they misroute 33% of test tickets, against 9% for our best model.

## 2. Data

| | |
|---|---|
| Source | Hugging Face [`Ataur77/ecommerce-customer-support`](https://huggingface.co/datasets/Ataur77/ecommerce-customer-support) (public dataset) |
| Size | 1,336 tickets, one split; 1,332 after cleaning |
| Columns | `Complaint` (text), `Category` (16 values), `Urgency` (Low / Medium / High / Immediate), `target` |
| Language | English only |
| Length | very short: median 6 words, max 20 |
| Get it | `python scripts/download_data.py` → `data/tickets_raw.csv` (also downloaded by the notebook) |

Full audit: [`docs/data_audit.md`](docs/data_audit.md). What we found before training anything:

* **Leakage:** `target` is just `Category | Urgency` glued together. Dropped.
* **Templated text:** 190 tickets end with one of 9 stock phrases ("please fix this ASAP"...). The data
  looks partly generated or augmented. We say this openly and treat it as the main limit of the project.
* **Urgency labels are noisy:** 58 of the 66 sentences that appear several times carry *different* urgency
  labels. Categories disagree in only 2. So queues can be learned; urgency barely can.
* **Imbalance:** 16 categories from 137 tickets (Promotions) down to 20 (Refunds). We map them to 6 queues
  (table in the audit); billing is the largest queue (450 tickets).
* **No personal data** was found, but the anonymiser runs anyway (e-mails, URLs, order IDs, phones,
  addresses, names → placeholders).

## 3. Pipeline

```
raw ticket → clean (NFKC, ASCII punctuation, anonymise, English filter, de-duplicate)
           → map 16 categories → 6 queues, urgency → urgent yes/no (Immediate)
           → group-aware split 60/20/20 (StratifiedGroupKFold: copies of a sentence stay together)
           → models: majority class | keyword rules | TF-IDF (1-2 grams) + logistic regression | DistilBERT (2 heads)
           → choose model and urgency threshold on VALIDATION
           → score once on TEST → routing simulation → error analysis → export
```

Course concepts used:

| Part of the course | What we used | Why | Considered instead |
|---|---|---|---|
| Preprocessing | Unicode normalisation, regex anonymisation, de-duplication, group split | Templated near-duplicates would leak into test | Stemming / stop-word removal: not needed, tickets are 6 words |
| Representation | TF-IDF on words + bigrams, sublinear TF | Fast, interpretable, strong on short text | Bag of words (weaker), sentence embeddings |
| Core task | Multi-class text classification + binary classification | Routing is a classification problem | Topic modelling (no labels used, harder to evaluate) |
| Deep learning | Fine-tuned DistilBERT with two output heads (queue + urgency) | Understands paraphrases with no shared words | BERT-base (slower, little gain on 1.3k tickets) |
| LLMs | Few-shot prompting of Claude with a JSON schema (notebook §9b) | No training data needed; explains each decision | — (see "Status of §9b" below) |

## 4. Results

Evaluation: **macro F1** on the queue (each queue counts equally, so small queues are not ignored) and
**recall / precision on urgent tickets**. Test set: 271 tickets, opened once, after every choice was made
on validation.

| Model | Validation macro F1 | **Test macro F1** | Test accuracy | Urgent recall | Urgent precision |
|---|---|---|---|---|---|
| Majority class (always "billing") | 0.08 | 0.08 | 34% | 0.00 | 0.00 |
| Keyword rules (baseline) | 0.66 | 0.61 | 67% | 0.13 | 0.38 |
| TF-IDF + logistic regression (**in the app**) | 0.87 | 0.85 | 84% | 0.95 | 0.26 |
| DistilBERT fine-tuned (best) | 0.87 | **0.91** | 91% | 0.87 | 0.26 |

* **Routing simulation:** keyword rules misroute 89 of 271 test tickets, DistilBERT 25 → **72% fewer
  misrouted tickets**.
* **Urgency:** reaching ~0.9 recall means flagging ~80% of tickets, because the labels are close to random
  (precision 0.26 against a chance level of 0.24). The fix is relabelling with a written rule, not a bigger
  model.
* **Error analysis** (notebook §12): the most confident mistakes are genuinely ambiguous tickets, e.g.
  *"Shipping info shows a state I don't live in"* is labelled **account** (category "Account & Shipping")
  but predicted **delivery**; *"Login required error appears for guest checkout"* is labelled **billing**
  but predicted **account**.
* **New, hand-written tickets:** on the 36 tickets in `data/new_tickets_example.csv`, written by us in our
  own words, the app's TF-IDF model routes **67%** correctly, against 84% accuracy on the dataset's test
  set. The training text is templated, so the model has learnt its phrasing; this is the clearest sign that
  real tickets are needed (see Limits).
* **Why the app uses TF-IDF and not DistilBERT:** it is 0.06 F1 behind but runs instantly on any laptop
  without a GPU, and its decisions can be explained word by word. `tests/test_model.py` checks that the
  app's predictions match scikit-learn (largest probability difference 0.0001).

**Status of §9b (LLM):** the code is in the notebook but has not been run yet, so there are no LLM numbers
in this table. Run the notebook with an `ANTHROPIC_API_KEY` Colab secret to fill them in, or skip the
section in the presentation.

## 5. How to run

### The app (Streamlit, local, no GPU, no API key)

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py              # opens http://localhost:8501
```

The app has three tabs: route one ticket, route a CSV (`data/new_tickets_example.csv` has expected answers,
so the app shows accuracy), and the model results. It handles empty input, very long input, unknown words,
non-English text and malformed CSV files with a clear message.

Tests and data download: `pip install -r requirements-dev.txt`, then `python tests/test_model.py` and
`python scripts/download_data.py`.

### The notebook (training and evaluation, Google Colab)

1. Upload `notebooks/support_ticket_pipeline.ipynb` to <https://colab.research.google.com>.
2. Runtime → Change runtime type → **T4 GPU**.
3. *(Optional, §9b)* add an `ANTHROPIC_API_KEY` secret (key icon) and allow notebook access.
4. Runtime → Run all (about 5 minutes on GPU). The dataset downloads automatically; seed 42 gives the
   numbers above.
5. Colab downloads `results.json`. Put it in `dashboard/`. To refresh the app's model, copy its
   `demo_model` entry to `models/tfidf_model.json`.

`notebooks/support_ticket_pipeline_with_outputs.ipynb` is the run behind every number above.

### Online version

The app is deployed on Streamlit Community Cloud: <https://nlp-capstone-support-tickets.streamlit.app>.
Every push to `main` redeploys it automatically. No secret is needed: the app makes no API call.

## 6. Repository structure

| Path | What it is |
|---|---|
| `app.py` | Streamlit web interface |
| `src/ui.py`, `.streamlit/config.toml` | App styling: colours, cards, theme (no model logic) |
| `src/preprocessing.py` | Cleaning and anonymisation (same rules as the notebook) |
| `src/model.py` | Loads the exported TF-IDF model and predicts queue, urgency, explanation, warnings |
| `models/tfidf_model.json` | Trained TF-IDF + logistic regression: vocabulary, IDF, weights, urgency threshold |
| `notebooks/support_ticket_pipeline.ipynb` | Full pipeline: audit → cleaning → EDA → split → models → evaluation → error analysis → export |
| `notebooks/support_ticket_pipeline_with_outputs.ipynb` | Same notebook with every table and chart |
| `requirements.txt`, `requirements-dev.txt` | Libraries for the app; extra libraries for tests and the data script |
| `data/` | `tickets_raw.csv` (dataset copy, 118 kB), example CSVs for the app |
| `scripts/download_data.py` | Downloads the dataset from Hugging Face |
| `tests/test_model.py` | Parity with scikit-learn, unexpected-input cases, CSV routing, accuracy on new tickets |
| `dashboard/` | HTML results dashboard (`dashboard_with_results.html` opens with a double-click) |
| `docs/` | Data audit, step-by-step walkthrough, presentation plan |
| `presentation/` | Slides (optional) and the three demo inputs |
| `website/`, `website_public/` | Earlier static web version of the router (runs in the browser) |

## 7. Who did what

| Member | Main contribution |
|---|---|
| Aravind ANDE | *to fill in* |
| Harshita SANIGANDLA | *to fill in* |
| Mohammad Rahil | *to fill in* |

**Use of AI assistants:** *to fill in*: which parts were drafted with an AI assistant, what was rejected or
corrected, and how results were checked (for example: the scikit-learn parity test, two identical runs with
seed 42, re-checking the audit counts by hand).

## 8. Limits and next steps

1. **Data:** 1,332 short, partly templated tickets. Next: test on real tickets from a support desk.
2. **Urgency labels are unreliable.** Next: relabel a few hundred tickets with a written urgency rule
   (money taken, locked out, order lost or late, unsafe product) and retrain.
3. The manual-routing benchmark is a keyword-rule proxy, and the 16 → 6 queue mapping is a team decision
   that affects the scores.
