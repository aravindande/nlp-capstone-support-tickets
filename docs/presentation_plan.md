# 8-minute presentation plan

Follows the teacher's PRESENTATION.md. Slides are optional and not graded; the talk relies on the repo and
the live app. Every member speaks for about 2 minutes. Over 8:00 the talk is stopped, so rehearse with a
timer. Speaker assignments below are a suggestion: change them to match who built what.

| # | Section | Time | Speaker | Show on screen |
|---|---|---|---|---|
| 1 | Context and goal | 0:45 | Member A | README §1 |
| 2 | Course concepts used | 0:45 | Member A | README §3 table |
| 3 | Data | 1:00 | Member B | `docs/data_audit.md` |
| 4 | Code organisation | 1:00 | Member B | repo tree (README §6) |
| 5 | How it was built and results | 2:00 | Member C | `src/model.py` extract, README §4 table |
| 6 | Live demo | 2:00 | Member D | `streamlit run app.py` |
| 7 | Limits and conclusion | 0:30 | Member D | README §8 |

## 1. Context and goal (0:45)
* Problem in one sentence: support e-mails are routed by hand, so tickets bounce between teams and urgent
  ones wait.
* The app: message in → queue + urgent flag + deciding words out. Example: "I was charged twice for the
  same order" → billing, 97%.
* Why NLP: the only signal is free text. Alternative today: a person, or keyword rules (33% misrouted).

## 2. Course concepts (0:45)
Preprocessing (normalisation, regex anonymisation, group split) · TF-IDF with bigrams · text
classification · fine-tuned transformer (DistilBERT, two heads) · LLM few-shot prompting (code only, see
§9b status). For each: what we chose, why, what we considered (README §3 table).

## 3. Data (1:00)
* Hugging Face `Ataur77/ecommerce-customer-support`, 1,336 tickets, English, median 6 words.
* 16 categories → 6 queues (show the mapping); urgency Immediate = urgent (26%).
* Real example: "Site logs me out randomly. which is unacceptable" → account, Medium.
* Removed: the `target` column (leaks the answer), 4 conflicting duplicates.
* Limits, honestly: templated text (190 stock phrases); urgency labels contradict themselves on 58 of 66
  repeated sentences; imbalance (Refunds 20 vs Promotions 137).

## 4. Code organisation (1:00)
* Where the data is: `scripts/download_data.py` → `data/tickets_raw.csv`.
* Where the logic is: training in `notebooks/`; app logic in `src/preprocessing.py` and `src/model.py`.
* What starts the app: `streamlit run app.py`.
* Who wrote which part (README §7).

## 5. How it was built and results (2:00)
* Pipeline diagram (README §3).
* Code extract, explained line by line: `TicketRouter.vectorize` in `src/model.py` (TF-IDF: count each
  known term, 1 + log, multiply by IDF, L2-normalise). Be ready to say what changes if `ngram_range`
  becomes (1, 1).
* What failed: DistilBERT overfits after epoch 3 (kept the epoch-3 checkpoint); urgency cannot be learned.
* Metric: macro F1, because queues are imbalanced. Baseline 0.61 (keyword rules) → final 0.91
  (DistilBERT), 0.85 for the TF-IDF model in the app. 72% fewer misrouted tickets.
* Two failure examples from the error analysis (README §4).
* How AI assistants were used and how results were checked (README §7).

## 6. Demo (2:00)
Use `presentation/demo_inputs.txt`: (1) typical, (2) long and noisy with personal data, (3) failure:
French text or the ambiguous "Shipping info..." ticket. If the live demo breaks, play the 1-minute
recording.

## 7. Limits and conclusion (0:30)
* Two limits: small templated dataset; unreliable urgency labels. With more time: real tickets and
  relabelled urgency.
* One sentence on what we learned: check the labels before tuning the model.

## Likely questions (prepare each member)
* Why TF-IDF in the app and not DistilBERT? What is DistilBERT's score?
* What does `1 + math.log(c)` do? What if we remove the L2 normalisation?
* What does the app do with a word it has never seen? (Ignored: no vocabulary index. All unknown → prior.)
* How was the test set built, and can a sentence be in both train and test? (No: grouped split.)
* Which code was written with AI, and how did you check it? (Parity test against scikit-learn, seed 42.)
* What changes with 10x data, or French tickets?

## Checklist before the session
- [ ] Repo public, named `nlp-capstone-<team>`; no key committed.
- [ ] `pip install -r requirements.txt` and `streamlit run app.py` work from a clean clone.
- [ ] README, notebook with outputs, and the app open and tested.
- [ ] Demo inputs ready; 1-minute screen recording of the demo saved.
- [ ] Each member can explain every file, including AI-written code.
