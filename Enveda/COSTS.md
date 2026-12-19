# Resource use and costs

These figures come from existing records, read on **19 December 2026**. No experiments were rerun to produce them.
The sources have different coverage; do not add them as if they were a complete, non-overlapping project bill.

## Assistant-model usage

Claude Code's cumulative usage counter for the main working session covers **30 November to 19 December 2026,
11:32 UTC**: research, submissions, monitoring, closeout and cleanup. Publishing this study is not included. The
amounts are list-price equivalents computed by Claude Code; the account is a subscription, so they are **not
amounts paid**.

| Recorded model | Uncached input | Cache reads | Cache writes | Output (thinking included) | List-price equivalent |
|---|---:|---:|---:|---:|---:|
| `claude-opus-5-5` | 11,261 | 722,995,313 | 40,534,684 | 1,673,043 (848,804) | US$498.51 |
| `claude-fable-5-2` | 140 | 47,818,940 | 1,433,247 | 94,770 (49,618) | US$36.29 |
| `claude-haiku-5-5` | 14 | 19,081 | 31,604 | 37,459 (31,404) | US$0.02 |
| **Total** | **11,415** | **770,833,334** | **41,999,535** | **1,805,272** | **US$534.82** |

The main session ran on Opus 5.5; the other two labels are helper agents and auxiliary calls inside the same session.
Repeated context is counted on every request as cache reads: these are not hundreds of millions of unique or
generated tokens. Thinking tokens are part of output and are not added twice.

Not covered:

- the earlier phase (2 October to 8 November 2026, 32 submissions), whose assistant usage is untracked here;
- 11 consultations of a separate advisor model (24 October to 9 December 2026): one was recorded at US$44.06 list
  price, the others are untracked.

## Kaggle compute

| Item | Amount | Coverage |
|---|---|---|
| Scored submissions | 98 | Each was rerun by Kaggle on the hidden set (offline T4 notebook, up to about 9 h), on Kaggle's hardware and without charge |
| Variant commits | about 35 GPU-seconds each | Exec-wrapped fast commits; full smoke commits took about 40 GPU-minutes |
| Weekly GPU quota | 6 h (1 December 2026) | Shared with another project on the same account; totals are not separable |

## Local compute and payments

| Item | Amount |
|---|---|
| Local hardware | 1× RTX 3090, 2–3× Tesla T10 and 32 CPU cores through a shared scheduler (training of our scorers, offline tests); hours not totalled |
| Cloud GPU (Colab or similar) | None used |
| Payments attributable to this competition | None recorded |
