[← All studies](../README.md) &nbsp; / &nbsp; Study 04

# Enveda CASMI 2026
### Molecule Identification From Mass Spectra

| Final Private rank | Final Private MRR@25 ↑ | Public rank / score |
|:---|:---|:---|
| **696 / 7,275 · Bronze** | **0.374** | **356 / 7,276 · 0.535** |

Identifying unknown molecules, mostly natural products from biological
extracts, from timsTOF MS/MS spectra. For each of 400 hidden molecules an
offline notebook ranks up to 25 candidate structures, within about 9 hours on a
T4 GPU. Our entry extends the public notebook stack (candidate retrieval, a
learned ranker, and fusion of forward-simulated spectra with neural scorers)
with final-stage changes whose direction could be checked by leaderboard probes.

**Outcome.** The official final result is **Bronze** (top 9.6%). Measured on
paired submissions, our own changes added **+0.004 Private MRR@25** to the
public base: rank-1 swap filters +0.002 and the host-library exclusion +0.002.
The base itself had been selected on a public split of about 124 molecules: its
public climb from 0.440 to 0.531 between October and December brought no
Private gain.

<sub>Final Private leaderboard and competition listing inspected on 19 December 2026, 11:40 UTC: team rank 696, score 0.374; the bronze range (top 10%) ends at rank 727, which also scored 0.374. Kaggle's API does not show which two submissions were selected; the team score of 0.374 matches our intended final pair and excludes our two 0.375 submissions. The public leaderboard download lists 7,276 teams.</sub>

[Method](#method) · [Results](RESULTS.md) · [Costs](COSTS.md) · [Leading solutions](LEADING_SOLUTIONS.md) · [Reproduction](REPRODUCE.md)

## Method

![Enveda method: an unknown spectrum feeds public retrieval and fusion stages; our probe-checked final stage edits the 25 ranked structures](../assets/enveda-method.svg)

| Stage | Model or method | Origin |
|---|---|---|
| Candidate retrieval | Catalogue, spectral-library and virtual natural-product tiers; LightGBM ranker; analog-neighbour channel | Public notebooks |
| Isomer fusion | Forward-simulated spectra (ICEBERG, GLACIER) and four neural scorers; rank 1 locked | Public notebooks |
| Rank-1 swap | A neural challenger replaces the leader on at most 15 lists | Public notebook (sanpier) |
| **Swap filters** | No swap in the "weak" group, where the answer is at rank 1 or absent; no challenger from rank 3 or deeper | Ours |
| Ranks 2–25 fusion | Eight self-trained scorers re-rank positions 2–25 | Public notebook (cosmorin) |
| **Host-library exclusion** | Remove the host's 250 published examples and its 183k-compound screening library from every list | Ours, probe-checked |
| **Count-encoded probes** | Submissions whose public score counts the answers in one candidate class | Ours |

The training file contains the host's own libraries. Probe submissions that
wrote only those identities scored **0.000**: no public answer belongs to
either library, so removing them from every list can only move other
candidates up. The second final pick differs only in the swap cap (30 lists
instead of 15). Each of our final-stage cells *fails loud*: an error writes
blank lists, so a normal public score shows that the change ran in Kaggle's
hidden-set rerun.

Explored and not kept: our own contrastive spectrum–structure scorers, trained
against same-mass natural-product decoys, as blend or isomer-fusion members; a
forward-model isomer re-rank; a mass-accuracy reorder of the top 8; keeping the
swapped-out leader at rank 2; and a cosine-gated removal of multi-library
reference standards (best Private 0.375, not selected because the public split
could not confirm it).

## Results

| Submission | Public | Private |
|:---|---:|---:|
| **Final pair:** 0.532 base + swap filters + host-library exclusion (second pick: swap cap 30) | 0.535 | **0.374** |
| Best Private, not selected: + cosine-gated removal of reference standards | 0.535 | 0.375 |
| cosmorin's 0.532 base + our swap filters | 0.532 | 0.372 |
| sanpier's 0.531 notebook + our swap filters | 0.531 | 0.366 |
| sanpier's 0.531 notebook, unchanged | 0.531 | 0.364 |
| A public 0.512 notebook, unchanged (30 November) | 0.512 | 0.358 |
| Public-notebook reproduction (14 October) | 0.440 | 0.366 |

On the same base, the swap filters added +0.002 Private, the host-library
exclusion +0.002 (+0.003 public), and the cosine gate +0.001. The best Private
score among the 7,275 teams was 0.509; the gold range ended at 0.433.
[Detailed results and evidence](RESULTS.md).

## Validation

The public split held about 124 molecules, so moving one answer from rank 2 to
rank 1 changes the public score by 0.004. We therefore used the leaderboard for
questions with large, countable answers rather than for small A/B differences.
A probe writes only one class of candidates, and its public score counts the
answers in that class: writing only the host's published examples within
10 ppm of each molecule scored 0.000. A probe for a broader exclusion of
common reference standards predicted that answers would be lost; the submitted
variant then lost 0.098 public and 0.103 Private.

The weakness was the absence of a leakage-controlled local validation that
resembled the production pipeline. Changes dropped for small public losses
were neutral or positive on Private: our own scorers as a blend member (public
−0.023, Private ±0.000), our scorers as an isomer re-scorer with rank 1 unlocked
(public −0.003, Private +0.003), and a forward-model re-rank (public ±0.000,
Private +0.004). The leading teams validated their own models on
structure-grouped hold-outs and used the public board at most as a veto; see
[leading solutions](LEADING_SOLUTIONS.md).

## Recorded resource use

The assistant (Claude Code, Opus 5.5, with helper agents) recorded
**US$534.82 at API list prices** from 30 November to 19 December 2026,
including about **1.8M output tokens**; the account is a subscription, so this
is not an amount paid. All **98 submissions** were scored on Kaggle's hardware.
The October–November phase, local GPU hours and most advisor runs are
**untracked**. See [costs and coverage](COSTS.md).

## Code and reproduction

- [Results](RESULTS.md): official outcome, paired effects and probe evidence
- [Reproduction](REPRODUCE.md): rebuilding the final pair from the public base notebook
- [Final-stage cells](cells/): host-library exclusion, swap filters and the explored variants
- [Probe cells](probes/) and [build tools](tools/)
- [Sources and licenses](SOURCES_AND_LICENSES.md): the public notebooks, datasets and models this entry builds on

The base notebooks, their datasets and model weights belong to their public
authors and are not copied here; the competition data is not redistributed.
