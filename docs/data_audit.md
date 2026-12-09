# Week 1 data audit — Ataur77/ecommerce-customer-support

Checked on 16 November 2026 by downloading every row through the Hugging Face dataset viewer API.
The notebook (section 2) re-runs these checks and exports the same figures to the dashboard.

## Differences from the charter

| Charter assumption | What the data actually contains | What we did |
|---|---|---|
| About 3,800 tickets | **1,336 rows** (one `train` split) | Proceed, and report the smaller sample as a limitation. |
| Five categories: billing, delivery, returns, product, account | **16 categories** (Promotions 137, Order Tracking 130, Payments 120 ... Refunds 20) | Map the 16 categories to **6 queues**; Special Requests goes to a new `other` queue (see below). The team still needs to agree this mapping. |
| Binary urgency label | **4 levels**: High 564, Medium 360, Immediate 343, Low 69 | Urgent = `Immediate` (about 26%). Adding `High` would flag about 68% of tickets. |
| "Real-world" complaints | Text is **templated**: short sentences (median 6 words), and 190 rows have one of 9 stock phrases appended ("please fix this ASAP", "which is unacceptable", ...) | Treat the data as synthetic or augmented and say so in the report. |
| — | A `target` column equal to `Category \| Urgency` | Dropped, because it would leak the answer. |

## Label quality

* **Categories are consistent.** Of the 66 core sentences that appear more than once, only 2 have
  conflicting categories.
* **Urgency labels are close to random.** 58 of those 66 repeated sentences carry *different* urgency
  labels. The stock phrases do not predict urgency either: "and I need help urgently" appears
  4× Immediate, 4× High, 7× Medium and 6× Low.
* **Consequence:** the category target (macro F1 ≥ 0.80) is realistic. The urgency target (recall ≥ 0.90)
  can only be reached by flagging most tickets, because the label does not carry a learnable signal. This
  is a finding about the data, not a modelling failure, and it belongs in the report's limitations and
  recommendations ("relabel urgency with a written rule before deployment").

## Leakage risk

Because the same core sentence reappears with different stock phrases, a random split would put
near-identical tickets in both training and test and inflate scores. The notebook therefore uses a
**group-aware** stratified split (`StratifiedGroupKFold`, grouped by core sentence, stratified by the 16
original categories).

## Anonymisation and language

* No e-mails, URLs, phone numbers, order numbers, street addresses or sign-off names were found. The
  anonymiser runs anyway and reports zero replacements.
* All rows are English. The only non-ASCII characters are curly apostrophes (U+2019, 49 rows) and
  em dashes (U+2014, 54 rows); these are correct characters, not garbling, and are normalised to ASCII.
* 2 exact duplicate texts have conflicting labels; both copies are dropped.

## Proposed category → queue mapping (for team sign-off)

| Queue | Dataset categories |
|---|---|
| billing | Payments, Checkout, Subscriptions, Promotions |
| delivery | Shipping, Order Tracking, Order Issues |
| returns | Returns, Refunds |
| product | Product Quality, Product Issues, Inventory |
| account | Account, Technical Issues, Account & Shipping |
| other | Special Requests (gift messages, personalisation, delivery instructions) |

To change the mapping, edit `CATEGORY_MAP` in the configuration cell of the notebook.
