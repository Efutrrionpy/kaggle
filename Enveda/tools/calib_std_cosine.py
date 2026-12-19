"""Calibrate a cosine gate for excluding reference standards (identities in >= MINLIB non-host training libraries).

Queries: the host's published-example spectra (timsTOF, like the hidden test). For each query molecule, every standard
within 10 ppm of its neutral mass gets its best same-polarity cosine to the query's spectra, using the probe-P1 binning
and only spectra from non-host libraries (so the query's own example spectra never match themselves). The query's own
identity is the "right" standard, the others are "wrong". Prints both distributions and, per threshold, the share of
right standards kept and wrong standards removed.
usage: calib_std_cosine.py [MINLIB]
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
TRAIN = ROOT / 'data/raw/train.parquet'
PROTON, EM = 1.007276467, 0.000548579909
E = dict(H=1.00782503223, C=12.0, N=14.00307400443, O=15.99491461957, Na=22.9897692820, K=38.9637064864,
         Cl=34.968852682, S=31.9720711744, P=30.97376199842, F=18.99840316207, Br=78.9183376, I=126.904473)
ADDUCT = {'[M+H]+': (1, PROTON, 1), '[M-H]-': (1, -PROTON, 1), '[M+Na]+': (1, E['Na'] - EM, 1), '[M+K]+': (1, E['K'] - EM, 1),
          '[M+NH4]+': (1, E['N'] + 4 * E['H'] - EM, 1), '[M+HCOO]-': (1, E['C'] + 2 * E['H'] + 2 * E['O'] - PROTON, 1),
          '[M+Cl]-': (1, E['Cl'] + EM, 1), '[M+H-H2O]+': (1, PROTON - 2 * E['H'] - E['O'], 1),
          '[M-H2O+H]+': (1, PROTON - 2 * E['H'] - E['O'], 1)}


def fmass(f):
    if not isinstance(f, str):
        return np.nan
    t = 0.0
    for el, k in re.findall(r'([A-Z][a-z]?)(\d*)', f):
        if el not in E:
            return np.nan
        t += E[el] * (int(k) if k else 1)
    return t


def vec(mzs, ints, pmz, spread):
    mzs, ints = np.asarray(mzs, dtype=np.float64), np.asarray(ints, dtype=np.float64)
    if len(mzs) != len(ints):
        return None
    keep = (mzs < float(pmz) - 1.0) & (ints > 0)
    mzs, ints = mzs[keep], np.sqrt(ints[keep])
    if not len(mzs):
        return None
    b = np.rint(mzs / 0.01).astype(np.int64)
    if spread:
        b, ints = np.concatenate([b - 1, b, b + 1]), np.concatenate([ints, ints, ints])
    s = pd.Series(ints).groupby(b).max()
    v = s.to_numpy()
    return dict(zip(s.index.tolist(), (v / np.linalg.norm(v)).tolist()))


def main(minlib='5'):
    minlib = int(minlib)
    meta = pq.read_table(TRAIN, columns=['ingest_lib', 'inchikey14', 'molecular_formula', 'ionization_mode', 'adduct', 'precursor_mz']).to_pandas()
    meta['row'] = np.arange(len(meta))
    host = meta.ingest_lib.isin(['enveda-180', 'enveda-np-examples'])
    n = meta[~host][['inchikey14', 'ingest_lib']].drop_duplicates().groupby('inchikey14').ingest_lib.nunique()
    std = set(n.index[n >= minlib])
    q = meta[meta.ingest_lib == 'enveda-np-examples'].copy()
    q['M'] = [(m * ADDUCT[a][0] - ADDUCT[a][1]) / ADDUCT[a][2] if a in ADDUCT else np.nan for m, a in zip(q.precursor_mz, q.adduct)]
    qm = q.groupby('inchikey14').M.median()
    idn = meta[~host & meta.inchikey14.isin(std)].drop_duplicates('inchikey14')[['inchikey14', 'molecular_formula']]
    idn['mass'] = idn.molecular_formula.map({f: fmass(f) for f in idn.molecular_formula.dropna().unique()})
    idn = idn.dropna(subset=['mass']).sort_values('mass').reset_index(drop=True)
    masses = idn.mass.to_numpy()
    windows, need = {}, set()
    for ik, M in qm.items():
        if not np.isfinite(M):
            continue
        lo, hi = np.searchsorted(masses, [M * (1 - 1e-5), M * (1 + 1e-5)])
        windows[ik] = idn.inchikey14.iloc[lo:hi].tolist()
        need.update(windows[ik])
    print(f'standards (>= {minlib} libs): {len(std)}; query identities with a window: {len(windows)}; window members: {len(need)}', flush=True)
    rows_lib = meta[~host & meta.inchikey14.isin(need)].row.to_numpy()
    rows_q = q.row.to_numpy()
    want = np.sort(np.concatenate([rows_lib, rows_q]))
    key, pol, isq = dict(zip(meta.row, meta.inchikey14)), dict(zip(meta.row, meta.ionization_mode)), set(rows_q.tolist())
    lib, qv, start, ptr = {}, {}, 0, 0
    for batch in pq.ParquetFile(TRAIN).iter_batches(batch_size=65536, columns=['ms2_mzs', 'ms2_normalized_intensities', 'precursor_mz']):
        end = start + batch.num_rows
        j = np.searchsorted(want, end)
        if j > ptr:
            mzs, ins, pmz = batch.column(0).to_pylist(), batch.column(1).to_pylist(), batch.column(2).to_numpy(zero_copy_only=False)
            for r in want[ptr:j]:
                i = r - start
                if r in isq:
                    v = vec(mzs[i], ins[i], pmz[i], spread=True)
                    if v is not None:
                        qv.setdefault(key[r], []).append((pol[r], v))
                else:
                    v = vec(mzs[i], ins[i], pmz[i], spread=False)
                    if v is not None:
                        lib.setdefault(key[r], []).append((pol[r], v))
            ptr = j
        start = end
    right, wrong = [], []
    for ik, keys in windows.items():
        for k in keys:
            best = 0.0
            for qp, qq in qv.get(ik, []):
                for lp, ll in lib.get(k, []):
                    if qp == lp:
                        best = max(best, sum(w * qq[b] for b, w in ll.items() if b in qq))
            (right if k == ik else wrong).append(best)
    right, wrong = np.array(right), np.array(wrong)
    print(f'right standards {len(right)}: cosine pct 1/5/10/25/50 = {np.round(np.percentile(right, [1, 5, 10, 25, 50]), 3).tolist()}')
    print(f'wrong standards {len(wrong)}: cosine pct 50/75/90/95/99 = {np.round(np.percentile(wrong, [50, 75, 90, 95, 99]), 3).tolist()}')
    for t in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7):
        print(f'  gate {t:.1f}: right kept {np.mean(right >= t):.3f}  wrong removed {np.mean(wrong < t):.3f}')


if __name__ == '__main__':
    main(*sys.argv[1:])
