# ===== ours (PIN2): keep the swapped-out leader at rank 2 =====
# sanpier's rank-1 swap puts the challenger first and the old leader second; the ranks 2-25 fusion that runs after it
# can move the old leader further down. In a swapped list the old leader is by far the likeliest alternative answer
# (it was the whole pipeline's choice), so this cell moves it back to rank 2 where it is still in the list below rank 2.
# Swapped lists are read from submission_pre_c2probe.csv (written by the swap step only when it fired); without that
# file nothing changes. Fail loud: any error in this cell writes blank lists (score ~0).
PIN2_ON = True
PIN2_START_MAX_H = 8.80      # session hours: later -> submission.csv kept (a planned no-change, not an error)
import json as _p2_j, os as _p2_o, time as _p2_t, traceback as _p2_tb


def _pin2_run(work='/kaggle/working', g=None):
    import pandas as pd
    g = globals() if g is None else g
    t0 = _p2_t.time()
    el = (t0 - float(g['NB_T0'])) / 3600 if isinstance(g.get('NB_T0'), (int, float)) else 0.0
    if el > PIN2_START_MAX_H:
        print(f'[pin2] NO CHANGE: session {el:.2f} h > {PIN2_START_MAX_H} h', flush=True)
        return None
    pre_path = _p2_o.path.join(work, 'submission_pre_c2probe.csv')
    if not _p2_o.path.isfile(pre_path):
        print('[pin2] NO CHANGE: the swap step did not fire', flush=True)
        return None
    pre = {str(m): [t for t in x.split(';') if t] for m, x in pd.read_csv(pre_path, dtype=str, keep_default_na=False).values}
    sub_path = _p2_o.path.join(work, 'submission.csv')
    sub = pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    assert list(sub.columns) == ['molecule_id', 'smiles'], list(sub.columns)
    rows, st = [], dict(lists=len(sub), swapped=0, pinned=0, leader_at_2=0, leader_gone=0)
    for mid, x in zip(sub.molecule_id.astype(str), sub.smiles):
        L = [t for t in x.split(';') if t]
        P = pre.get(mid)
        if not P or not L or P[0] == L[0]:
            rows.append(x)
            continue
        st['swapped'] += 1
        lead = P[0]
        if lead not in L[1:]:
            st['leader_gone'] += 1
            rows.append(x)
            continue
        if L.index(lead) == 1:
            st['leader_at_2'] += 1
            rows.append(x)
            continue
        st['pinned'] += 1
        rows.append(';'.join([L[0], lead] + [t for t in L[1:] if t != lead]))
    res = sub.assign(smiles=rows)
    assert len(res) == len(sub) and all(sorted(a.split(';')) == sorted(b.split(';')) for a, b in zip(sub.smiles, res.smiles))
    st.update(session_h=round(el, 3), seconds=round(_p2_t.time() - t0, 1))
    _p2_j.dump(st, open(_p2_o.path.join(work, 'pin2_audit.json'), 'w'), indent=1)
    res.to_csv(sub_path + '.pin2_tmp', index=False)
    _p2_o.replace(sub_path + '.pin2_tmp', sub_path)
    print('[pin2] applied:', _p2_j.dumps(st), flush=True)
    return st


if PIN2_ON and __name__ != 'pin2_test':
    try:
        _pin2_run()
    except Exception:
        _p2_tb.print_exc()
        if not globals().get('IS_RERUN'):
            raise
        import pandas as _p2_pd
        _p2_s = _p2_pd.read_csv('/kaggle/working/submission.csv', dtype=str, keep_default_na=False)
        _p2_pd.DataFrame(dict(molecule_id=_p2_s.molecule_id, smiles='C')).to_csv('/kaggle/working/submission.csv', index=False)
        print('[pin2] failed: blank lists written (fail loud)', flush=True)
