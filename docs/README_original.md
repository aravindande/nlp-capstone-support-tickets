# Support Ticket Classification and Routing

Capstone project · Master 2 DSBA, EDC Paris Business School · Track: NLP & LLMs

This project trains a classifier that routes customer-support tickets to the right queue (billing, delivery,
returns, product, account, other) and flags urgent tickets. It then checks in a simulated routing test
whether automatic routing beats manual routing.

## What is in this folder

| Path | What it is | Charter owner |
|---|---|---|
| `notebooks/support_ticket_pipeline.ipynb` | The whole pipeline, explained step by step: data check → cleaning → EDA → split → baselines → TF-IDF + LR → DistilBERT → thresholds → test evaluation → routing simulation → error analysis → export | Data engineering & Modelling |
| `docs/data_audit.md` | Week-1 dataset verification: what differs from the charter, label noise, leakage risk, proposed category mapping | Data engineering & Business framing |
| `dashboard/index.html` | Results dashboard and live routing demo. Open it in a browser and load `results.json` | Dashboard & demo |
| `dashboard/dashboard_with_results.html` | The same dashboard with the 16 Nov 2026 results built in. Double-click to open | Dashboard & demo |
| `notebooks/support_ticket_pipeline_with_outputs.ipynb` | The full run with every table and chart | everyone |
| `WALKTHROUGH.md` | Plain-language explanation of every step, the real numbers, and likely oral-defence questions | everyone |

## How to run (Google Colab)

1. Go to <https://colab.research.google.com> → **File → Upload notebook** → choose
   `notebooks/support_ticket_pipeline.ipynb`.
2. **Runtime → Change runtime type → T4 GPU** → Save.
3. *(Optional, for the LLM section 9b)* open the key icon (**Secrets**) on the left, add
   `ANTHROPIC_API_KEY` with your Anthropic API key, and switch on notebook access. Without it, section 9b
   is skipped and everything else runs as before.
4. **Runtime → Run all.** It takes about 5 minutes on a GPU (about 15 on CPU), plus a few minutes for
   the LLM calls. The dataset downloads from Hugging Face automatically.
5. At the end, Colab downloads **`results.json`**. Put it in the `dashboard/` folder.
6. Double-click `dashboard/index.html` and drop `results.json` onto the page (or use the *Load results*
   button).

Why Colab: Windows Smart App Control on the development laptop blocks the compiled libraries that numpy
and PyTorch need, so the models are trained in Colab. The dashboard is plain HTML + JavaScript, so it runs
anywhere with no install.

## Method in one paragraph

Tickets are cleaned (Unicode normalisation, an anonymisation regex check, English-only filter, and
de-duplication that drops conflicting labels), mapped from 16 dataset categories to 6 queues and from
4 urgency levels to urgent yes/no. The data is split 60/20/20 with **StratifiedGroupKFold**: stratified by
category and grouped by core sentence, so near-duplicate tickets never sit on both sides of the split. We
compare a majority-class baseline, a keyword rulebook, TF-IDF + logistic regression (C tuned on
validation) and a fine-tuned **DistilBERT with two heads** (queue + urgency) trained with checkpoint
selection on validation. As a generative-AI comparison, a **Claude LLM** (section 9b) classifies the same
tickets with no training: a prompt with queue descriptions and 12 labelled training examples, a JSON
schema for the answer, and a **written urgency rule** instead of the noisy urgency labels. It also returns
a one-line reason per ticket. Urgency thresholds are the highest-precision threshold that reaches 0.90 recall
on validation. All models are scored **once** on the test set. The routing simulation compares misrouted
tickets against the keyword rulebook as a stand-in for manual routing; the dashboard lets you swap in any
assumed manual misroute rate.

## Success criteria (charter)

| Criterion | Target | Where it is reported |
|---|---|---|
| Queue macro F1 on test | ≥ 0.80 | Notebook §10, dashboard "Charter targets" |
| Recall on urgent tickets | ≥ 0.90 | Notebook §9–10, dashboard "Urgency" |
| Fewer misrouted tickets than manual | ≥ 30% | Notebook §11, dashboard "Routing simulation" |

**Read `docs/data_audit.md` before interpreting the urgency numbers.** The dataset's urgency labels
disagree with themselves on repeated sentences, so no text model can reach the recall target without
flagging most tickets.
