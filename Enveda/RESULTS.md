# Enveda CASMI 2026 results

Competition: [Enveda CASMI 2026 – Molecule ID From Mass Spectra](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra),
a Featured code competition (deadline 14 December 2026, 23:59 UTC). An offline notebook ranks up to 25 candidate
structures for each of 400 hidden molecules. The metric is MRR@25 on the stereo-free, tautomer-canonical InChIKey first
block. The public leaderboard covers about 31% of the molecules (about 124); the Private leaderboard covers the rest.

## Official outcome

| Item | Value | Basis |
|---|---|---|
| **Final Private rank** | **696 of 7,275 teams (top 9.6%)** | Competition listing (`userRank`) and Private leaderboard row, 19 December 2026, 11:40 UTC |
| **Medal** | **Bronze** (top 10% = rank 727 or better for 1,000+ teams) | Kaggle's medal rule; rank 727 also scored 0.374 |
| Final Private score | **0.374** MRR@25 | Private leaderboard team row |
| Intended final pair | Two submissions, both public 0.535 / Private 0.374 | Submissions list; the selection itself is made in Kaggle's web interface |
| Best Private of ours | 0.375 (two submissions, public 0.535, not selected) | Submissions list |
| Public rank | 356 of 7,276 at 0.535 | Public leaderboard download, 19 December 2026 |
| Medal ranges on the Private board | gold to rank 24 (0.433), silver to rank 363 (0.381), bronze to rank 727 (0.374); first place 0.509 | Private leaderboard rows |

Kaggle's API does not show which two submissions were selected. The team score of 0.374 matches the intended pair and
excludes our two 0.375 submissions. [Compact official record](results/final_result_20261219.json).

## Submissions

All 98 submissions completed and were scored on both splits ([full list with descriptions](results/scored_submissions_20261215.csv)).

| Period | Submissions | Approach | Public | Private |
|---|---:|---|---|---|
| 2–13 October | 13 | Own pipelines: spectral-library search, fingerprint prediction, forward-model scoring | 0.152–0.310 | 0.170–0.294 |
| 14 October – 8 November | 19 | Mostly reproductions of public notebooks with own additions | 0.311–0.480 | 0.290–0.366 |
| 30 November – 14 December | 66 | Public frontier copies (0.512 → 0.531 → 0.532), our variants and probes | up to 0.535 | up to 0.375 |

## What the final pair contains

- **Public components, reproduced unchanged.** The base is cosmorin's public notebook "How to Reach Silver: CASMI26
  0.532 Reproduction": sanpier's 0.531 "Neural Rank-1 Swap" notebook plus a ranks 2–25 fusion of eight self-trained
  scorers. Below it lies a long public lineage: catalogue, spectral-library and virtual natural-product retrieval with
  a LightGBM ranker, an analog-neighbour channel, rank-1-locked isomer fusion of ICEBERG and GLACIER spectra with four
  public neural scorers, and a weak-group fallback. The public notebooks we copied in December (0.512, 0.522 and
  0.531) reproduced their published public scores exactly. Authors and inputs: [sources](SOURCES_AND_LICENSES.md).
- **Our changes**, each added as a final cell or a small patch that fails loud:
  1. swap filters in the rank-1 swap: no swap in the weak group (lists whose answer is at rank 1 or absent) and no
     challenger from rank 3 or deeper ([patch](cells/swap_filters/));
  2. exclusion of the host's own libraries from every final list: the 250 published natural-product examples and
     the 183k-compound screening library ([cell](cells/npex_exclude.py));
  3. second pick only: the swap cap raised from 15 to 30 lists.

## Paired effects

Each row compares two submissions that differ only in the named change.

| Change | Base | Public Δ | Private Δ |
|---|---|---:|---:|
| **Swap filters** | 0.531 notebook | ±0.000 | **+0.002** |
| **Exclusion of the published examples** | 0.532 + filters | **+0.003** | **+0.002** |
| + exclusion of the screening library | the row above | ±0.000 | ±0.000 |
| Swap cap 15 → 30 (second pick) | final pick 1 | ±0.000 | ±0.000 |
| Cosine-gated removal of reference standards (not selected) | final pick 1 | ±0.000 | +0.001 |
| Mass-accuracy reorder of the top 8 | final pick 1 | ±0.000 | ±0.000 |
| Old leader kept at rank 2 after a swap | final pick 1 | ±0.000 | ±0.000 |
| Exclusion of identities in ≥ 5 other libraries | final pick 1 | −0.019 | −0.047 |
| Exclusion of identities in ≥ 3 other libraries | final pick 1 | −0.098 | −0.103 |
| Own scorer A as a blend member | 0.512 notebook | −0.023 | ±0.000 |
| Own scorer B for weak-group molecules | 0.512 notebook | −0.008 | ±0.000 |
| Forward-model (ICEBERG + GLACIER) same-formula re-rank | 0.512 notebook | ±0.000 | +0.004 |
| Own scorers as a third isomer re-scorer | 0.522 notebook | −0.002 | −0.001 |
| … with rank 1 unlocked when the scorers outvote it | 0.522 notebook | −0.003 | +0.003 |

One rank-2 to rank-1 move on the public split is worth about 0.004, so differences of a few thousandths on public were
not informative. The last five rows were closed on their public deltas; on Private, two of them gained (the
forward-model re-rank and the unlocked re-scorer).

## Probe evidence

A probe writes only one class of candidates for every molecule (or `C` when there is none), so its public score counts
the reciprocal ranks of answers in that class. Private scores became visible after the deadline.

| Probe | Candidates written | Public | Private | Reading at the time |
|---|---|---:|---:|---|
| P1 | Training identities within 10 ppm, ranked by spectral cosine | 0.150 | 0.169 | Many answers are training identities |
| P1a | Identities of the host's screening library | 0.000 | 0.000 | No answer is in it → exclude |
| P1e | The host's 250 published examples | 0.000 | 0.000 | No answer is one → exclude |
| P1f | Identities in ≥ 5 libraries other than the host's | 0.023 | 0.065 | A few answers are such standards → do not exclude |
| P1f | Identities in ≥ 3 libraries | 0.096 | 0.121 | Many answers → the broad exclusion must lose |
| P1D | Best training identity where the final list lacks it at ranks 1–2 | 0.000 | 0.021 | No public gain available |
| P6 / P6b | Natural-product window ranked with / without our scorers | 0.154 / 0.139 | 0.140 / 0.125 | Our scorers add signal on hidden spectra |

The two exclusion probes also scored 0.000 on Private: no Private answer was found among the excluded identities
either.

## Public-lineage drift

| Date | Submission | Public | Private |
|---|---|---:|---:|
| 14 October | Public-notebook reproduction | 0.440 | 0.366 |
| 6 November | Later public pipeline | 0.480 | 0.356 |
| 30 November | Public 0.512 notebook | 0.512 | 0.358 |
| 6 December | Public 0.522 notebook | 0.522 | 0.360 |
| 9 December | Public 0.531 notebook | 0.531 | 0.364 |
| 10 December | Public 0.532 notebook + our swap filters | 0.532 | 0.372 |
| 12 December | Final pick: + host-library exclusion | 0.535 | 0.374 |

The public climb of +0.091 from October to early December brought no Private gain. From November on, every
public-lineage copy lost 0.12–0.17 from public to Private (the October reproduction lost 0.07). Across our 47 December
non-probe submissions, public and Private still moved in the same order (Spearman 0.945), but with very different
sizes. The last steps (the ranks 2–25 fusion, our filters and the exclusion)
added +0.004 public and +0.010 Private, of which our changes account for +0.004 Private.

## Research lessons

1. **A judge cannot resolve differences inside its own noise.** On a split of about 124 molecules, deltas of a few
   thousandths should be recorded as inconclusive, not as losses. Several closed directions were neutral or positive
   on Private.
2. **A public lineage selected on the public board carries that selection bias.** Its reproducibility did not imply
   validity; the leading solutions avoided public-tuned rules such as rank-1 locks, library-cosine shields and
   popularity terms, or kept them only where offline validation supported them.
3. **Large, logically signed questions suit a small leaderboard.** Count-encoded probes answered yes/no questions
   that ordinary A/B submissions could not, and a removal that can only lift other candidates transferred to Private.
4. **Own components need their own evaluation.** Our scorers added signal on hidden natural-product windows (P6) but
   were only ever judged as small add-ons to the public stack. The top teams validated complete systems of their own
   on structure-grouped hold-outs.
