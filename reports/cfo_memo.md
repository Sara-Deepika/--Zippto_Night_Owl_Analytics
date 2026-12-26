# Zippto Night Owl Analytics
## CFO Business Decision Memo

### Business Question
Are late-night orders making or losing money?

### Executive Summary
The analysis shows that late-night operations are currently loss-making after accounting for refunds and fixed night-store costs.

### 1. Night vs Day Economics

| Metric | Day | Night |
|---|---:|---:|
| Orders | 144,383 | 29,343 |
| Revenue | ₹2.01 Cr | ₹33.37 L |
| Contribution before store cost | ₹1.37 Cr | ₹13.46 L |
| Fixed night-store cost | ₹0 | ₹20.61 L |
| Final contribution | ₹1.37 Cr | -₹7.15 L |
| Margin per order | ₹94.88 | -₹24.36 |

### 2. City-wise Night Performance

| City | Night Margin per Order |
|---|---:|
| Bengaluru | -₹4.69 |
| Mumbai | -₹12.34 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |

Bengaluru is closest to break-even. Gurugram and Hyderabad have the weakest night economics.

### 3. Free Delivery Experiment

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Mean night orders per user | 0.6501 | 0.7467 |

Relative lift: 14.86%.

The increase is statistically significant (p-value approximately 1.66 × 10⁻¹⁰).

However, increased order volume does not automatically mean increased profit.

### 4. Recommendation

1. Do not expand night operations until unit economics improve.
2. Review fixed night-store operating costs.
3. Prioritise improvements in Gurugram and Hyderabad.
4. Investigate ways to improve rider and delivery economics.
5. Measure contribution margin alongside order growth when testing free delivery.

### 5. Final Conclusion

Night operations generated approximately ₹7.15 lakh in negative contribution after refunds and fixed night-store costs during the analysed period.

The business should improve night-time unit economics before expanding late-night operations.

### Analysis Scope
This report covers delivered orders from September 28, 2026 onwards for the unit economics calculation. Experiment results are based on assigned users and their night-order counts.
