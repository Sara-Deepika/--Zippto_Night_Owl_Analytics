# 🌙 Zippto Night Owl – Business Analytics Project

## 1. Project Overview

This project analyzes whether Zippto's late-night grocery delivery orders are profitable.

The analysis compares night orders (00:00–04:00 IST) with day orders and evaluates a free-delivery experiment.

## 2. Business Problem

Are late-night orders making or losing money?

The project studies order performance, revenue, refunds, delivery costs, store operating costs and customer behaviour.

## 3. Business Objectives

- Analyze total delivered orders.
- Calculate net GMV by city.
- Identify night and day order patterns.
- Calculate contribution margin per order.
- Compare city-wise night profitability.
- Analyze night repeat customers.
- Calculate refund rates.
- Evaluate the free-delivery experiment.
- Build an interactive dashboard.

## 4. Technology Stack

- Python
- Pandas
- NumPy
- SQL / SQLite
- SciPy
- Streamlit
- Plotly
- Matplotlib

## 5. Project Structure

```text
Zippto_Night_Owl/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── src/
├── dashboard/
├── outputs/
├── reports/
│   ├── cfo_memo.md
│   └── ai_judgment.md
│
├── requirements.txt
├── run_analysis.py
└── README.md
```

## 6. Key Findings

| Metric | Result |
|---|---:|
| Night order share | 16.89% |
| Night AOV | ₹475.08 |
| Day AOV | ₹575.30 |
| Night contribution margin/order | -₹24.36 |
| Day contribution margin/order | ₹94.88 |
| Night repeat rate | 85.72% |
| Free-delivery experiment lift | 14.85% |

## 7. Business Recommendation

Improve night-time unit economics before scaling free delivery or expanding night operations.

Review city-wise operating costs, store utilisation and contribution margin.

## 8. How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the analysis:

```bash
python run_analysis.py
```

Start the Streamlit dashboard:

```bash
python -m streamlit run dashboard/app.py
```

## 9. Reports

- CFO Decision Memo: `reports/cfo_memo.md`
- AI Judgment Report: `reports/ai_judgment.md`

## 10. Conclusion

The analysis indicates that night orders currently have negative contribution margin per order under the supplied cost assumptions.

The free-delivery experiment shows increased order activity, but higher order volume does not necessarily mean higher profit.

The recommendation is to improve night-time unit economics before scaling.