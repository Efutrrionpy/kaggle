# ===== ours (MT8): final-stage mass-band reorder of the top 8 =====
# After every re-ranking layer, a candidate whose exact neutral mass disagrees with the molecule's precursor (neutral
# mass from the annotated adducts, median over its spectra) is moved behind the candidates that agree, within the top 8
# only (stable inside each band; ranks 9-25 untouched). Bands use the deviation from the timsTOF offset the pipeline's
# own v8 mass prior assumes (exact - observed = -1.5 ppm): band 0 within MT8_B1 ppm, band 1 within MT8_B2, band 2
# beyond. On the host's timsTOF examples 99% of true precursors lie within about +-6 ppm of that centre. Charged or
# unparsable candidates count as band 0 (never moved down). A list whose top 8 has no band-0 candidate is left alone
# (its annotated adduct is probably wrong). Idea after hewulayu's MASS-TOP8 (cosmorin's train holdout: +0.0011).
# Fail loud: any error in this cell writes blank lists (score ~0), so a normal public score shows that it ran.
MT8_ON = True
MT8_TOP = 8
MT8_CENTER = -1.5            # ppm, (exact - observed neutral mass) / observed
MT8_B1, MT8_B2 = 6.0, 10.0   # band edges in ppm from the centre
MT8_START_MAX_H = 8.80       # session hours: later -> submission.csv kept (a planned no-change, not an error)
import json as _m8_j, os as _m8_o, time as _m8_t, traceback as _m8_tb

_M8_PROTON = 1.007276467
_M8_EM = 0.000548579909
_M8_E = dict(H=1.00782503223, C=12.0, N=14.00307400443, O=15.99491461957, Na=22.9897692820, K=38.9637064864,
             Cl=34.968852682)
_M8_ADDUCT = {                                       # neutral mass M = (mz * charge - delta) / nmol (as probe P1)
    '[M+H]+': (1, _M8_PROTON, 1), '[M-H]-': (1, -_M8_PROTON, 1), '[M+Na]+': (1, _M8_E['Na'] - _M8_EM, 1),
    '[M+K]+': (1, _M8_E['K'] - _M8_EM, 1), '[M+NH4]+': (1, _M8_E['N'] + 4 * _M8_E['H'] - _M8_EM, 1),
    '[M+CH2O2-H]-': (1, _M8_E['C'] + 2 * _M8_E['H'] + 2 * _M8_E['O'] - _M8_PROTON, 1),
    '[M+HCOO]-': (1, _M8_E['C'] + 2 * _M8_E['H'] + 2 * _M8_E['O'] - _M8_PROTON, 1),
    '[M+FA-H]-': (1, _M8_E['C'] + 2 * _M8_E['H'] + 2 * _M8_E['O'] - _M8_PROTON, 1),
    '[M+Cl]-': (1, _M8_E['Cl'] + _M8_EM, 1), '[M-H2O+H]+': (1, _M8_PROTON - 2 * _M8_E['H'] - _M8_E['O'], 1),
    '[M+H-H2O]+': (1, _M8_PROTON - 2 * _M8_E['H'] - _M8_E['O'], 1),
    '[M-2H2O+H]+': (1, _M8_PROTON - 4 * _M8_E['H'] - 2 * _M8_E['O'], 1),
    '[M-H2O-H]-': (1, -_M8_PROTON - 2 * _M8_E['H'] - _M8_E['O'], 1),
    '[M+CH3COO]-': (1, 2 * _M8_E['C'] + 3 * _M8_E['H'] + 2 * _M8_E['O'] + _M8_EM, 1),
    '[2M+H]+': (1, _M8_PROTON, 2), '[2M+Na]+': (1, _M8_E['Na'] - _M8_EM, 2), '[2M-H]-': (1, -_M8_PROTON, 2),
}


def _mt8_run(work='/kaggle/working', g=None):
    import numpy as np
    import pandas as pd
    from rdkit import Chem, RDLogger
    from rdkit.Chem import Descriptors
    RDLogger.DisableLog('rdApp.*')
    g = globals() if g is None else g
    t0 = _m8_t.time()
    el = (t0 - float(g['NB_T0'])) / 3600 if isinstance(g.get('NB_T0'), (int, float)) else 0.0
    if el > MT8_START_MAX_H:
        print(f'[mt8] NO CHANGE: session {el:.2f} h > {MT8_START_MAX_H} h', flush=True)
        return None
    test = pd.read_parquet(_m8_o.path.join(str(g['COMP']), 'test.parquet'), columns=['molecule_id', 'precursor_mz', 'adduct'])

    def neutral(mz, a):
        c, d, n = _M8_ADDUCT.get(a, (None, None, None))
        return np.nan if c is None else (float(mz) * c - d) / n
    test['M'] = [neutral(m, a) for m, a in zip(test.precursor_mz, test.adduct)]
    M = test.groupby(test.molecule_id.astype(str)).M.median().to_dict()
    sub_path = _m8_o.path.join(work, 'submission.csv')
    sub = pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    assert list(sub.columns) == ['molecule_id', 'smiles'], list(sub.columns)
    mc = {}

    def mass(s):                                     # neutral monoisotopic mass; None for charged / unparsable
        if s not in mc:
            try:
                m = Chem.MolFromSmiles(s)
                mc[s] = None if m is None or Chem.GetFormalCharge(m) != 0 else Descriptors.ExactMolWt(m)
            except Exception:
                mc[s] = None
        return mc[s]

    rows, st = [], dict(lists=len(sub), no_mass=0, no_band0=0, reordered=0, rank1_changed=0, demoted=0)
    for mid, x in zip(sub.molecule_id.astype(str), sub.smiles):
        L = [t for t in x.split(';') if t]
        nm = M.get(mid)
        if nm is None or not np.isfinite(nm) or nm <= 0:
            st['no_mass'] += 1
            rows.append(x)
            continue
        top, rest = L[:MT8_TOP], L[MT8_TOP:]
        bands = []
        for s in top:
            m = mass(s)
            if m is None:
                bands.append(0)
                continue
            d = abs((m - nm) / nm * 1e6 - MT8_CENTER)
            bands.append(0 if d <= MT8_B1 else (1 if d <= MT8_B2 else 2))
        if 0 not in bands:
            st['no_band0'] += 1
            rows.append(x)
            continue
        order = sorted(range(len(top)), key=lambda i: (bands[i], i))
        new = [top[i] for i in order] + rest
        if new != L:
            st['reordered'] += 1
            st['rank1_changed'] += new[0] != L[0]
            st['demoted'] += sum(b > 0 for b in bands)
        rows.append(';'.join(new))
    res = sub.assign(smiles=rows)
    assert len(res) == len(sub) and all(sorted(a.split(';')) == sorted(b.split(';')) for a, b in zip(sub.smiles, res.smiles))
    st.update(session_h=round(el, 3), seconds=round(_m8_t.time() - t0, 1))
    _m8_j.dump(st, open(_m8_o.path.join(work, 'mt8_audit.json'), 'w'), indent=1)
    sub.to_csv(_m8_o.path.join(work, 'submission_pre_mt8.csv'), index=False)
    res.to_csv(sub_path + '.mt8_tmp', index=False)
    _m8_o.replace(sub_path + '.mt8_tmp', sub_path)
    print('[mt8] applied:', _m8_j.dumps(st), flush=True)
    return st


if MT8_ON and __name__ != 'mt8_test':
    try:
        _mt8_run()
    except Exception:
        _m8_tb.print_exc()
        if not globals().get('IS_RERUN'):
            raise
        import pandas as _m8_pd
        _m8_s = _m8_pd.read_csv('/kaggle/working/submission.csv', dtype=str, keep_default_na=False)
        _m8_pd.DataFrame(dict(molecule_id=_m8_s.molecule_id, smiles='C')).to_csv('/kaggle/working/submission.csv', index=False)
        print('[mt8] failed: blank lists written (fail loud)', flush=True)
