# Project walkthrough and study guide

TicketRouter: Routing Customer Support Tickets with NLP · Master 2 DSBA capstone

This guide explains every step of the pipeline in plain words, with the real numbers from the run on
16 November 2026 (Colab, T4 GPU, seed 42). Read it alongside
`notebooks/support_ticket_pipeline_with_outputs.ipynb`, which contains the same run with every table and chart.

---

## The question

A retailer routes support e-mails by hand, so urgent problems wait in the general queue. Can a text
classifier (1) send each ticket to the right **queue** and (2) flag **urgent** tickets?

**Charter targets:** queue macro F1 ≥ 0.80 · urgent recall ≥ 0.90 · ≥ 30% fewer misrouted tickets than manual routing.

## Headline results (test set, 271 tickets)

| Target | Goal | Result | Status |
|---|---|---|---|
| Queue macro F1 | ≥ 0.80 | **0.911** | Met |
| Urgent recall | ≥ 0.90 | **0.873** | Not met (data problem, see §2 and §9) |
| Fewer misrouted tickets | ≥ 30% | **72% fewer** (25 vs 89) | Met |

**One-sentence summary for the defence:** a fine-tuned DistilBERT routes 91% of tickets correctly and cuts
misrouting by 72% against a rule-based stand-in for manual routing, but urgency can't be learned from this
dataset because its urgency labels contradict themselves. We show that before training any model.

---

## Part 1: Data (sections 1–5)

### §1 Setup and configuration
* Installs and imports the libraries: pandas, scikit-learn, PyTorch, Hugging Face.
* **Seed = 42** everywhere, so every run gives identical numbers (we confirmed this: two runs, same results).
* All decisions live in one configuration cell: the category mapping, the urgency rule, the targets and
  the model settings.

### §2 Load and verify the dataset
* 1,336 tickets from Hugging Face (`Ataur77/ecommerce-customer-support`): complaint text, 16 categories,
  4 urgency levels. The charter expected about 3,800.
* **Leakage check:** the `target` column is just category + urgency glued together. It's dropped, because
  it would hand the model the answer.
* **Template check:** 190 tickets end with one of 9 stock phrases ("please fix this ASAP" ...), so the data
  is synthetic, not real-world.
* **Label-noise check (the key finding):** 66 sentences appear more than once. In **58** of them the
  *same sentence* has *different urgency labels*; categories disagree in only 2. Urgency was assigned
  close to randomly, so no text model can learn it well.

### §3 Cleaning
1,336 → **1,332** tickets.
* Rows with missing labels are dropped; we never guess a label.
* Text is normalised (curly quotes and dashes to plain ones).
* **Anonymisation:** regexes replace e-mails, order numbers, phones, URLs, addresses and names with
  placeholders such as `[EMAIL]`. None were found, but the check is part of the charter.
* English-only filter.
* Duplicates are collapsed; duplicates with **conflicting** labels are dropped (4 rows).
* 16 categories → **6 queues** (billing, delivery, returns, product, account, other); urgent = "Immediate".

### §4 Exploratory data analysis
* Billing is the biggest queue, because five categories map into it.
* Tickets are short, about 7 words on average, so word-based models suit them.
* Every queue has a similar urgency mix, so topic doesn't predict urgency either.

### §5 Leakage-safe split
* Train **799** (60%) / validation **262** (20%) / test **271** (20%).
* *Train* is what the model learns from, *validation* is for tuning and choosing, and *test* is opened once,
  at the end.
* **Group split:** copies of the same core sentence always stay in the same split
  (`StratifiedGroupKFold`). Otherwise the model would effectively see test tickets during training and the
  scores would be inflated. Each split is also stratified, so all 16 categories appear in every split.

## Part 2: Models (sections 6–9)

### §6 Baselines (validation)
| Baseline | Macro F1 | Accuracy |
|---|---|---|
| Majority class (always "billing") | 0.08 | 32% |
| Keyword rules (hand-written word lists) | 0.66 | 71% |

* **Macro F1** averages the F1 of each queue equally, so small queues count as much as big ones. That's why
  "always billing" gets 32% accuracy but an F1 of only 0.08.
* The keyword rulebook stands in for **manual routing** in §11.

### §7 TF-IDF + logistic regression
* **TF-IDF** turns text into numbers. Words that are rare overall but present in a ticket get high weight;
  word pairs (bigrams) count too.
* **Logistic regression** learns a weight per word per queue, which makes it interpretable. Top words for
  billing are *payment, checkout, coupon, charged*; for account, *login, password*.
* The regularisation strength `C` is tuned on validation; `class_weight="balanced"` protects small queues.
* Validation macro F1 **0.868**.

### §8 DistilBERT (fine-tuned transformer)
* A pretrained language model (66M parameters) that already understands English, so it can match
  paraphrases that share no words.
* **Two heads on one encoder:** one predicts the queue (6 classes), the other urgency (yes/no). One model
  does both tasks.
* Training log: validation F1 by epoch was 0.64 → 0.86 → **0.872** → 0.871 → 0.860 → 0.870. Training loss
  kept falling (131 → 13), but validation peaked at epoch 3, a sign of **overfitting** after that. We keep
  the **epoch-3** weights; that's checkpoint selection, a form of early stopping.

### §9 Urgency threshold
* Each model outputs P(urgent); a ticket is flagged when P passes a threshold.
* **Recall** is the share of truly urgent tickets we catch. **Precision** is the share of flagged tickets that
  really are urgent.
* Rule: among thresholds reaching 0.90 recall **on validation**, pick the one with the best precision.
  The results were 0.33 for TF-IDF and 0.18 for DistilBERT.
* The precision–recall curves sit just above the chance line (0.24), and precision near the target is
  only about 0.27. Catching 90% of urgent tickets means flagging almost everything, so the "priority lane"
  becomes most of the queue.

### §9b Generative AI: LLM classifier (Claude) — added 25 Nov 2026, not run yet
*The numbers elsewhere in this guide come from the 16 Nov run, before this section existed. Re-run the
notebook with an API key to get the LLM's numbers.*
* **Idea:** instead of training a model, we *describe* the task to a large language model. The prompt
  holds the 6 queues with their descriptions, a written urgency rule, and 12 labelled examples taken from
  **train** (2 per queue). This is called **few-shot prompting**.
* **What it returns per ticket:** the queue, urgent yes/no, an urgency score from 0 to 100, and a one-line
  reason. A **JSON schema** forces a valid answer, so the queue is always one of the 6.
* **Urgency comes from a written rule** (money wrongly taken, locked out, order lost or late, unsafe
  product), not from the dataset's labels. The examples show the queue only, so the LLM can't copy the
  label noise.
* **Honesty rules are unchanged:** the prompt is fixed before validation, and test is scored once in §10.
  The deployment candidate (`chosen`) is still picked among the models we trained; the LLM is reported
  next to it.
* **Urgency check:** on sentences that appear several times, we count how often the dataset labels
  disagree with themselves, and how often the LLM does. We also report Cohen's kappa against the labels
  and the share of tickets flagged.
* **Cost and reproducibility:** about 530 API calls. The cell prints the real token count and cost.
  Answers are saved to `outputs/llm_predictions.json`, so re-runs don't call the API again.

## Part 3: Results (sections 10–13)

### §10 Final test evaluation (run once)
| Model | Test macro F1 | Accuracy | Urgent recall | Urgent precision | Flagged |
|---|---|---|---|---|---|
| Majority class | 0.08 | 34% | 0.00 | 0.00 | 0% |
| Keyword rules | 0.61 | 67% | 0.13 | 0.38 | 8% |
| TF-IDF + LR | 0.85 | 84% | 0.95 | 0.26 | 85% |
| **DistilBERT** (chosen on validation) | **0.91** | **91%** | 0.87 | 0.26 | 79% |

* DistilBERT was chosen on **validation** (0.872 vs 0.868) before the test set was touched, which keeps
  the test score honest.
* Per-queue F1 for DistilBERT: returns 1.00, billing 0.94, other 0.92, product 0.90, delivery 0.86,
  account 0.85. Account and delivery overlap (for example "wrong address").

### §11 Simulated routing test
| Router | Misrouted (of 271) | Rate |
|---|---|---|
| Keyword rulebook (manual stand-in) | 89 | 33% |
| TF-IDF + LR | 44 | 16% |
| **DistilBERT** | **25** | **9%** |

**72% fewer misrouted tickets** (target ≥ 30%). Urgency in the simulation: 55 of 63 urgent tickets were
caught, but with 158 false alarms, so the priority lane would hold 213 of 271 tickets.

**Stated assumption:** the dataset has no record of real manual routing, so the keyword rulebook stands in
for it. The dashboard's slider lets you plug in any real manual misroute rate the support team measures.

### §12 Error analysis
The most confident mistakes are mostly genuinely ambiguous tickets (product vs account, delivery vs
account) or tickets where the label itself looks wrong. Talking points: the category mapping choices,
and label quality.

### §13 Export
`results.json` holds every number above plus the TF-IDF model itself (vocabulary, weights), so the
dashboard can classify new tickets live in the browser. The dashboard checks that its in-browser maths
matches scikit-learn: largest difference 0.0001.

---

## Questions you may be asked in the oral defence

**Why did you miss the urgency target?** The urgency labels contradict themselves: 58 of 66 repeated
sentences have conflicting urgency. We measured this before modelling. The fix is better labels (a written
urgency rule such as "failed payment / money taken / no delivery after the promised date"), not a
bigger model.

**Why group the split?** Near-duplicate tickets in both train and test would inflate scores, because the
model would effectively have seen the test tickets.

**Why macro F1 and not accuracy?** Queues are imbalanced. Macro F1 makes small queues such as returns and
other count equally, so a model can't score well by ignoring them.

**Why is DistilBERT better than TF-IDF?** It understands meaning, not just exact words, so paraphrases
work. TF-IDF is still a strong, cheap and explainable baseline. It powers the live demo and is only 0.06
F1 behind.

**Why was the model chosen on validation and not test?** Picking the best test score would overfit to
the test set, and the reported number would be optimistic.

**Why add an LLM if DistilBERT already works?** The track is NLP & LLMs, and the comparison is the point:
the LLM needs no training data and explains each decision, while the fine-tuned model is cheaper per
ticket, faster, and runs locally. The LLM can also apply a written urgency rule, which the trained models
can't learn from noisy labels.

**Isn't scoring the LLM's urgency against the labels unfair?** Yes, and we say so. The labels are close to
random, so low agreement doesn't show the LLM is wrong. That's why we measure consistency on repeated
sentences instead, and recommend a small human-labelled check as the next step.

**What about privacy with an external API?** Ticket text leaves the company. The anonymisation step in §3
must run first. In production this would need a data-processing agreement, or a model hosted in-house.

**Limitations:** small synthetic dataset (1,332 tickets), the manual-routing benchmark is a proxy, urgency
labels are unreliable, and the 16 → 6 queue mapping is a team decision that affects scores.

---

## Files in this folder

| File | What it is |
|---|---|
| `notebooks/support_ticket_pipeline.ipynb` | Clean notebook (no outputs), ready to run in Colab, now with the LLM section 9b |
| `notebooks/support_ticket_pipeline_with_outputs.ipynb` | The run explained above, with every table and chart |
| `dashboard/dashboard_with_results.html` | **Double-click to open** the dashboard with real results and the live demo |
| `dashboard/index.html` + `dashboard/results.json` | The same dashboard, loading results from a file |
| `docs/data_audit.md` | Week-1 dataset audit |
| `README.md` | How to run everything |
| `WALKTHROUGH.md` | This guide |
