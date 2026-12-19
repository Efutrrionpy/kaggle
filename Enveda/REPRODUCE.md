# Reproducing the final pair

The final pair consists of the public base notebook plus three changes from this folder. Kaggle reruns the notebook
on the hidden set when it is submitted, so reproduction means rebuilding the notebook, committing it on Kaggle and
submitting the committed version. The competition data, the base notebook and its datasets stay on Kaggle and are not
copied here.

## Requirements

- A Kaggle account that has accepted the competition rules, and the Kaggle CLI.
- Python 3 (standard library only for the build tools).
- The base: cosmorin's public notebook
  [How to Reach Silver: CASMI26 0.532 Reproduction](https://www.kaggle.com/code/cosmorin/how-to-reach-silver-casmi26-0-532-reproduction),
  with its attached public datasets ([sources](SOURCES_AND_LICENSES.md)).

## Build

```bash
kaggle kernels pull cosmorin/how-to-reach-silver-casmi26-0-532-reproduction -p base -m
# set "is_private": true in base/kernel-metadata.json (Kaggle refuses a public copy of this metadata)
mv base/*.ipynb base/inference.ipynb   # the tools expect this name; point "code_file" at it as well
sed "s/^NPEX_LIBS = ('enveda-np-examples',)/NPEX_LIBS = ('enveda-np-examples', 'enveda-180')/" \
    cells/npex_exclude.py > npex_final.py
export VARIANT_BASE=base KAGGLE_USERNAME=<your-kaggle-user>
F=cells/swap_filters
python tools/build_variant.py v101-k532-npex-e180 \
    "replacefile:$F/sanpier_cell_old1.txt=>$F/sanpier_cell_new1.txt" \
    "replacefile:$F/sanpier_cell_old2.txt=>$F/sanpier_cell_new2.txt" \
    "append:npex_final.py"
python tools/build_variant.py v102-k532-v89fl-npex-e180 \
    "replacefile:$F/sanpier_cell_old1.txt=>$F/sanpier_cell_new1.txt" \
    "replacefile:$F/sanpier_cell_old2.txt=>$F/sanpier_cell_new2.txt" \
    "replace:C2_CAP = {'a': 15,=>C2_CAP = {'a': 30," \
    "append:npex_final.py"
```

Quote every `replacefile:` argument: unquoted, the shell reads `=>` as a redirect and truncates the target file.

- The two `replacefile:` patches add the swap filters to sanpier's rank-1 swap cell: no swap in the weak group, no
  challenger deeper than rank 2.
- `npex_final.py` removes the identities of the host's published examples and screening library from every final
  list.
- The second pick also raises the swap cap of the main arm from 15 to 30 lists.

`build_variant.py` writes `kaggle/NAME/inference.ipynb` and its metadata. `make_fast_commit.py` wraps every cell after
the base's fast-commit stop in `exec(compile(<original source>, ...))`: the Kaggle commit run finishes in about 35
GPU-seconds, while the scoring rerun executes every cell unchanged.

```bash
kaggle kernels push -p kaggle/v101-k532-npex-e180
```

Then submit the committed version from the competition's submission page. Expected scores: public 0.535 and Private
0.374 for both picks.

## Verification

On 19 December 2026 these files rebuilt both final notebooks from the base. 41 of the 42 code cells were identical to
the submitted notebooks, including the patched swap cell and the cap change. The exclusion cell differs
only by a later option, `NPEX_MINLIB` (off by default), and one extra logged field. The notebooks stored on Kaggle
remain the authoritative copies.

## Other cells and tools

| File | Purpose | Submitted as |
|---|---|---|
| [cells/stdgate_exclude.py](cells/stdgate_exclude.py) | Remove reference standards whose best cosine to the query is below 0.3 | Best Private 0.375, not selected |
| [cells/mt8_reorder.py](cells/mt8_reorder.py) | Mass-accuracy reorder of the top 8 | ±0.000 on both splits |
| [cells/pin2_old_leader.py](cells/pin2_old_leader.py) | Keep the swapped-out leader at rank 2 | ±0.000 on both splits |
| [probes/](probes/) | Count-encoded probes: published examples (P1e), reference standards (P1f), missed training identities (P1D) | Probe submissions |
| [tools/calib_std_cosine.py](tools/calib_std_cosine.py) | Calibrate the cosine gate on the host's example spectra; expects the competition's `train.parquet` in `data/raw/` | Local analysis |

Append a cell with `append:PATH` to test it on the same base. Each cell writes a small JSON audit file next to
`submission.csv`. The probes replace the submission with their probe lists, so their public score is a count, not a
model score.
