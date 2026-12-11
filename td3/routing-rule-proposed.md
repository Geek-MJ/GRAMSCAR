# Proposed routing rule for TD3

The supplied `atelier-routage.py` demonstrates routing with synthetic resources and example requests. The following policy is a new adaptation for the 20 real trace cases in TD3. It classifies questions by what they ask, before looking at a returned value.

| Question type | Cases | Model called |
| --- | --- | --- |
| Revenue with date or product filters and no age calculation | C01, C03, C04, C05, C06, C07, C12, C13, C14, C20 | `openai/gpt-oss-20b` |
| Revenue with an age condition on a reference date or on the order date | C02, C08, C09, C10, C11, C15, C16, C17, C18, C19 | `openai/gpt-oss-120b` |

Age questions can require joins across customers and orders and a calculation of completed years at the relevant date. The rule assigns that group to GPT-OSS-120B. Each question calls one model and accepts an executed result with an integer value in cents. A refusal or an unusable answer produces an abstention. This proposal has no fallback. In these traces, all 20 selected calls have one recorded attempt.

This setup measures one-model routing. The integer check verifies the format of a result. For example, on C19 it accepts the numeric answer 0, which differs from the reference of 1,990 cents. A customer-facing or payment use case also needs a quorum or a deterministic check against the source before delivery. Any such additional check would need its own evaluation.

The policy is implemented in [compute_part_a.py](compute_part_a.py) and the selected model can be checked for each case in [question-decisions.csv](question-decisions.csv). The baseline yields 19 correct answers and one wrong answer at 0.00649280 USD API equivalent for the 20 questions. Under the withdrawal, the 10 age questions abstain and the other 10 are correct. See [question-decisions-modified.csv](question-decisions-modified.csv).
