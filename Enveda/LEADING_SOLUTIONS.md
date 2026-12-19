# Enveda CASMI 2026 final top ten

The table uses the **final Private leaderboard**, retrieved on **19 December 2026**. Scores are Private MRR@25.
[Compact official rows](results/top_ten_20261219.json) preserve the observation. Write-ups were searched in the
competition forum on 17 and 19 December 2026.

| Rank | Team | Private score | Substantive primary account located |
|---:|---|---:|---|
| 1 | MarvinTMB | 0.509 | [Author write-up](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/768119), [repository](https://github.com/CarsonBurke/casmi) |
| 2 | Ignis in Specu | 0.486 | [Author write-up](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/768161); code not yet public |
| 3 | Camaro | 0.473 | [Author write-up](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/768212) |
| 4 | Jensen's mole(cule)s | 0.465 | [Author write-up](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/768099) |
| 5 | Shehab Alshehabi | 0.463 | Not located; [author profile](https://www.kaggle.com/shehabalshehabi) |
| 6 | Kamil Machalica | 0.455 | [Author write-up](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/768179), [repository](https://github.com/machalx/casmi26-reproduction) |
| 7 | Cooler Team Name | 0.453 | Not located; five members, e.g. [omololafatokun](https://www.kaggle.com/omololafatokun) |
| 8 | DrHB | 0.453 | [Author write-up](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/769424), [repository](https://github.com/DrHB/casmi26-8th-place-solution), [interactive walkthrough](https://drhb.github.io/blog/posts/casmi-2026/) |
| 9 | pikachu | 0.451 | Not located; authors [jzhpfn](https://www.kaggle.com/jzhpfn), [aunderbtommy888](https://www.kaggle.com/aunderbtommy888) |
| 10 | eviltsundera | 0.449 | Not located; [author profile](https://www.kaggle.com/eviltsundera) |

## What the published methods say

These are author-reported methods and measurements, not experiments rerun for this study. Scores are public /
Private MRR@25 as the authors wrote them.

**1 — Own models, no public-tuned rules.** MarvinTMB moved from 2,452nd on the public board to first place. The
solution builds its own forward, inverse and de novo models and five "physics engines", and deliberately avoids
library-cosine shields, rank-1 locks and swap margins, ppm reordering, training-membership rules, natural-product
overrides and ranking-time popularity. Offline evaluation guided the work without being treated as the truth. The
author estimates that public notebooks built by "stacking hundreds of marginal changes and selecting based on public
score" start at about 0.377 Private.

**2 — End-to-end spectrum-to-SMILES models.** Ignis in Specu (0.551 / 0.486) samples candidate structures from
spectrum encoders attached to small language-model decoders, adds same-formula PubChem candidates, and ranks them
with a fixed-weight key over model likelihoods, GLACIER cosine and a fingerprint network. GLACIER was fine-tuned on
real spectra and used to simulate more than 29 million spectra; the fingerprint network trained on 31.5 million
spectra, mostly simulated. Rank 1 is never locked. A fusion with the public 0.531 stack scored 0.569 public but only
0.427 Private; the team measured public-stack fusions losing 0.06–0.17 from public to Private, against 0.03–0.07 for
their own models.

**3 — Broad candidates and validation-led selection.** Camaro (0.559 / 0.473) generates about 870 candidates per
molecule (a PubChem cascade, COCONUT and fragment recombination) and combines 135 models, including ICEBERG, GLACIER,
GrAFF-MS and a retrieval-augmented MS2 predictor. Selection relied on two external hold-outs, 100-fold nested scaffold
cross-validation, shuffle controls and leak audits; the author attributes the Private gain to validation rather than
to model count.

**4 — Many scorer families in structure-grouped folds.** Jensen's mole(cule)s (0.526 / 0.465) trained seven scorer
families inside structure-grouped folds, added LoRA transformer re-rankers trained with 1.5 million simulated spectra
and a de novo beam search, and used class-balanced cross-validation "to compare models rather than predict the
leaderboard". An unselected earlier stage scored 0.472 Private.

**6 — From-scratch models on open data.** Kamil Machalica (0.475 / 0.455) trained round-trip spectrum–structure
encoders, forward graph models and SMILES writers from scratch on the competition data and open libraries, ranked
retrieval and generation lists with separate LightGBM models, and validated on connectivity-grouped folds. A rerank
built on a public model scored 0.513 public but 0.359 Private.

**8 — Own validation panels and a forward simulator.** DrHB (0.453 Private in 7 h 33 min on one T4) built seven local
panels with 4,449 queries grouped by scaffold and tautomer connectivity, and did not use public scores to decide what
to keep. A bond-aware graph transformer simulates MS/MS spectra over a fragmentation graph, and a small axial
transformer compares the whole shortlist peak by peak. A more aggressive gate scored higher on public (0.508 against 0.506) but
lower on Private (0.441 against 0.453).

Further down, the [11th](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/768756)
(public 4,528th), [16th](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/768897)
and [18th](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/768144) place
write-ups follow the same pattern; the 18th-place team calls the public board "a veto, not a ruler".

## How they differ from our entry

The leading entries trained their own spectrum and structure models, often on millions of simulated spectra,
generated candidates for structures absent from catalogues, and chose final submissions with leakage-controlled
offline validation. They used the public board at most as a veto. Our entry built on the public notebook stack,
whose many small heuristics had been selected on a public split of about 124 molecules. Our own final-stage changes
gained on Private (+0.004), but on top of a base that the Private split had already discounted: the public-stack
copies we submitted lost 0.12–0.17 from public to Private, in line with the second-place team's measurement.
