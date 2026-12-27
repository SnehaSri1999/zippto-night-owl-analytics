# Zippto Night Owl Analytics (00–04 IST)

An end-to-end analytics case study settling whether Zippto's midnight-to-4 AM delivery launch and free-delivery A/B test build profitable habits or burn cash across **316,981 delivered orders** (16 weeks: 8 pre-launch + 8 post-launch).

* **Live Dashboard:** [Zippto Night Owl Analytics (Streamlit)](https://zippto-night-owl-ana.streamlit.app/) *(If asleep, click **"Yes, get this app back up!"** and allow ~30 seconds to load.)*
* **Dashboard Source:** [`app.py`](https://github.com/SnehaSri1999/zippto-night-owl-analytics/blob/main/app.py)

---

## Executive Summary & Decision

**Recommendation: Do not roll out free night delivery broadly, and pause night-hour expansion in Hyderabad and Gurugram.** Keep night delivery (`00–04 IST`) fee-bearing and test minimum-order thresholds (e.g., free delivery above ₹600) or store-level rationalization before committing more capital.

| Key Finding | Metric |
| :--- | :--- |
| **Day CM / Order (`04–24 IST`)** | **+₹97.17** (Net rev ₹138.99 − rider ₹34.81 − pkg ₹7.00 − store ₹0.00) |
| **Night CM / Order (`00–04 IST`)** | **-₹21.52** *(incl. zero-order store-nights; fixed ₹2,300/store-night fee)* |
| **Most Negative City (Night)** | **Hyderabad (-₹52.14/order)**, followed by Gurugram (-₹50.65/order) |
| **Experiment Lift (`free_delivery` vs. `control`)** | **+14.85%** overall (`0.7467` vs. `0.6501` orders/user, `p = 1.66e-10`) |
| **Novelty Effect Decay** | **+36.57%** (Week 9) → **-0.03%** (Week 16) |
| **Experiment Margin Impact** | **-₹24.60/order** worse (`-₹32.91` vs. `-₹8.31`, `p < 1e-298`) |
| **Night vs. Day Refund Rate** | **3.71%** night vs. **1.66%** day |

---

## Repository Structure

```text
zippto-night-owl-analytics/
├── app.py                           # Streamlit dashboard entry point
├── requirements.txt                 # streamlit, pandas, numpy, plotly, pyarrow
├── zippto_dashboard_data.parquet    # Pre-cleaned slim dataset for the dashboard
├── Zippto_night_owl.ipynb           # End-to-end notebook (M1 Audit → M7 Summary)
├── README.md                        # Project overview, findings & setup guide
└── Zippto_M3_Queries_and_M6_CFO_Memo.docx  # M3 Answer Table & 1-page CFO Memo
```

---

## Modules Covered

* **M1 — Data Audit & Cleaning:** Removed **3,685 duplicate rows** (339,332 post-test → 335,647 clean unique orders; **316,981 delivered**) and standardized **102,224 UTC timestamps** (`Z`) to IST.
* **M2 — Unit Economics:** Computed contribution margin by city and hour band. Day orders generate **+₹27.99M** total CM; night orders lose money in every city—slightly underwater in dense hubs (**Bengaluru: -₹1.77**, **Mumbai: -₹9.41**) and heavily negative in lower-density hubs (**Gurugram: -₹50.65**, **Hyderabad: -₹52.14**).
* **M3 — 12 Analytical Queries (SQLite):** Executed all 12 business questions directly in SQLite inside `Zippto_night_owl.ipynb`, including pooling zero-order store-nights for **Q6** (`-₹21.52/order`).
* **M4 — A/B Experiment Readout:** Passed randomization (**SRM `χ² = 0.9147`, `p = 0.3389`**, balanced cities, 100% pre-launch signups). Confirmed the **+14.85%** frequency lift came from existing users (not conversion or AOV), decayed to **~0% by Week 16**, and deepened losses by **₹24.60/order**.
* **M5 — Interactive Dashboard:** Built with Streamlit, Plotly, and a cached Parquet export (`zippto_dashboard_data.parquet`) featuring 6 KPIs, filters (City, Hour Band, Week, Experiment Group), trend/margin charts, and a customizable drill-down table.
* **M6 — CFO Memo (1 Page):** Executive decision memo covering the recommendation, 3 pieces of evidence, and key commercial risks with mitigations.
* **M7 — AI Judgment:** Documented where AI accelerated scaffolding (SQLite, scipy tests, Streamlit UI), how outputs were cross-checked, and one error caught and fixed (grouping night store cost by `["store_id", "created_at"]` instead of `["store_id", "order_date"]` and accounting for zero-order store-nights).

---

## Run Locally

```bash
git clone https://github.com/SnehaSri1999/zippto-night-owl-analytics.git
cd zippto-night-owl-analytics
pip install -r requirements.txt
streamlit run app.py
```

*(On Windows, if `streamlit` is not on your `PATH`, run `python -m streamlit run app.py`.)*

---

## What I Built (in 3 Lines)

1. **What it does:** Evaluates Zippto's night delivery and free-delivery test across 316,981 orders via an analytics pipeline, CFO memo, and live dashboard.
2. **How it's built:** Python (`pandas`, `scipy`) and SQLite handle cleaning, unit economics, 12 queries, and A/B tests, feeding a Parquet Streamlit app on Community Cloud.
3. **What I would do next:** Test a ₹600+ free-delivery threshold and build a store-level break-even model to guide night-shift pauses in Hyderabad and Gurugram.
