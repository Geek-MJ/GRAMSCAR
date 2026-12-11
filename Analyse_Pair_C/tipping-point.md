# Person 1 — Tipping Point Analysis

## 1. Configurations

We compare two configurations for a customer-facing revenue assistant:

- **GPT-OSS-20B:** lower API cost, but 2 incorrect answers out of 20.
- **Original TD2 Routing:** higher API cost, but 0 incorrect answers and 0 abstentions in the observed batch.

| Metric | GPT-OSS-20B | Original TD2 Routing |
|---|---:|---:|
| API cost per question (USD) | 0.000198001 | 0.0002494215 |
| Incorrect answers | 2/20 | 0/20 |
| Abstentions | 0/20 | 0/20 |

## 2. Total Cost Formula

Let:
- \(E\) be the business cost of one incorrect answer, in USD.
- \(A = 2\) USD be the cost of one abstention.

The expected total cost per question is:

\[
C = C_{\text{API}}+
P(\text{wrong})E+
P(\text{abstention})A
\]

For GPT-OSS-20B:

\[
C_{20B}=0.000198001+\frac{2}{20}E+\frac{0}{20}\times2
\]

For Original TD2 Routing:

\[
C_{Routing}=0.0002494215+\frac{0}{20}E+\frac{0}{20}\times2
\]

## 3. Tipping Point Calculation

The tipping point is the error cost at which both configurations have the same total cost.

Set the two costs equal:

\[
0.000198001+0.1E=0.0002494215
\]

Therefore:

\[
E=\frac{0.0002494215-0.000198001}{0.1}
\]

\[
\boxed{E=0.000514205\text{ USD}}
\]

The tipping point is **USD 0.000514205 per incorrect answer**.

## 4. Decision on Each Side

- **If \(E < 0.000514205\):** GPT-OSS-20B has the lower total cost because its API cost is lower and the cost of an incorrect answer is relatively small.
- **If \(E > 0.000514205\):** Original TD2 Routing has the lower total cost because its lower observed error rate compensates for its higher API cost.
- **If \(E = 0.000514205\):** Both configurations have the same total cost.

Using the illustrative business assumption of USD 200 per incorrect answer:

\[
C_{20B}=20.000198001\text{ USD/question}
\]

\[
C_{Routing}=0.0002494215\text{ USD/question}
\]

Under this assumption, Original TD2 Routing is substantially cheaper.

## 5. Limitations

This result is based on 20 designed test questions. The observed zero-error result for routing does not prove that its real-world error rate is zero. The routing rule was also evaluated on the same dataset used during its development.

The calculation excludes the incremental cost of the independent SQL verification required before delivering a customer-facing answer. This verification cost could change the tipping point.

Therefore, the recommendation is conditional on the independent verification being effective and affordable. A new held-out evaluation is needed before production deployment.