# Enveda CASMI 2026 Sources and Licenses

| Material | Origin |
|---|---|
| `cells/npex_exclude.py`, `cells/stdgate_exclude.py`, `cells/mt8_reorder.py`, `cells/pin2_old_leader.py`, `probes/*.py`, `tools/*.py` | Project implementations |
| `cells/swap_filters/sanpier_cell_old*.txt` | Single-line excerpts from sanpier's public notebook [CASMI26 LB 0.531 Neural Rank-1 Swap](https://www.kaggle.com/code/sanpier/casmi26-lb-0-531-neural-rank-1-swap), released on Kaggle under the Apache 2.0 license; used as patch anchors |
| `cells/swap_filters/sanpier_cell_new*.txt` | The same lines followed by our swap filters |
| `results/*` | Our submissions and official leaderboard observations |
| Base notebooks, datasets and model weights | Not included; listed below with their public sources |
| Competition data | Not included; governed by the [competition rules](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/rules) (data license CC BY-NC 4.0) |

## Public work this entry builds on

The final notebooks are cosmorin's public
[0.532 reproduction](https://www.kaggle.com/code/cosmorin/how-to-reach-silver-casmi26-0-532-reproduction) with our
cells. That notebook stands on a long public lineage, credited in the notebooks themselves:

- **cosmorin**: the ranks 2–25 fusion of eight self-trained scorers and their weights;
- **sanpier**: the [neural rank-1 swap](https://www.kaggle.com/code/sanpier/casmi26-lb-0-531-neural-rank-1-swap), a
  spectrum model and a catalogue;
- **kozykappa**: [six-scorer fusion with analog neighbours](https://www.kaggle.com/code/kozykappa/casmi26-lb-0-527-6-scorer-fusion-analog-n12);
- **jnliang**: the [e160 rank-1-locked fusion](https://www.kaggle.com/code/jnliang/casmi-e160-0524-strat-keep1-6p-h1n1)
  and the V9, V10, V11 and CrossPhys scorers;
- **omerfarukmerey** (STRAT weak-group logic), **jiyuhao1213** (v214), **José Pedro Solano** (v66ag retrieval and
  LightGBM pipeline, analog channel);
- **ishankarnick**: the [virtual natural-product tier](https://www.kaggle.com/code/ishankarnick/casmi26-lb-0-509-47-7m-virtual-natural-products)
  and the x1full scorer;
- **dmitriigluzdov**: natural-product tables, a popularity prior, a fold-safe fingerprint network and a panel
  benchmark;
- **taeyangg4**: an external GNPS library and a fragment re-ranker;
- **goodpjw2008** (APRIOR, UNIQ, E180X), **bgunshui** and **popwenman** (scorers), **samartalwar** (MassBank library);
- **ahmedberatozer**: ICEBERG and GLACIER datasets built from [coleygroup/ms-pred](https://github.com/coleygroup/ms-pred)
  (MIT license).

Datasets attached to the base notebook, each under the license stated on its Kaggle page:
`samartalwar/casmi-2026-spectral-library-massbankharmonized`, `sanpier/casmi-spectrum-model-v1`,
`sanpier/catalogue-experiment-saner`, `taeyangg4/casmi26-extlib-gnps-full`, `dmitriigluzdov/casmi26-fold-safe-fpnet`,
`taeyangg4/casmi26-fr3to25-clean`, `dmitriigluzdov/casmi26-natural-product-knowledge-table`,
`dmitriigluzdov/casmi26-natural-product-panel-benchmark`, `cosmorin/casmi26-neon-3neural-scorers`,
`dmitriigluzdov/casmi26-pubchem-popularity-prior`, `dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets`,
`jnliang/casmi26-scorer-v10-fwdfrag`, `jnliang/casmi26-scorer-v11-isomercross`, `bgunshui/casmi26-scorer-v2-model`,
`jnliang/casmi26-scorer-v7-crossphys`, `jnliang/casmi26-scorer-v7-xinst`, `ishankarnick/casmi-scorer-x1full`,
`ishankarnick/casmi26-vt0`, `ishankarnick/casmi26-vtlp`, `ishankarnick/casmi26-vtpid`, `ahmedberatozer/casmi26-glacier`,
`ahmedberatozer/casmi26-iceberg`, `jnliang/casmi26-scorer-v9-fwdfrag` and `metric/rdkit-2026-3-3-wheel`, plus the
notebook output of `popwenman/casmi26-scorer-train-v80`.

We added no NIST data or NIST-trained weights. The base notebook's external-library stage applies its own NIST filter
(`EXTLIB_NIST_CLEAN`, for the host's data rule). We did not audit every public dataset it loads. When we tested
another external library, we dropped its 3,359 NIST-derived rows; that variant was not kept.

## Method and result references

The [final top-ten comparison](LEADING_SOLUTIONS.md) links directly to author write-ups, code repositories and the
official standings. Its summaries are our own reading; no third-party write-up, weights or source code is copied here.
