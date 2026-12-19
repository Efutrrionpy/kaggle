"""Turn a 0.512-lineage notebook into one whose commit run is short (fast path) and still exits cleanly.

The public fast path ends the commit with `raise SystemExit(...)`, which papermill records as ERROR, so the
version cannot be submitted. Here the SystemExit becomes `FAST_STOP = True`, and every code that follows it
(the rest of that cell and every later code cell) runs as
    if not globals().get('FAST_STOP', False):
        exec(compile(<original source, exact>, '<cell N>', 'exec'), globals())
so cell sources are preserved byte for byte (repr of the original string). In the competition scoring rerun
FAST_STOP is never set and every cell executes in the notebook's global namespace as before.

usage: make_fast_commit.py IN.ipynb OUT.ipynb
"""
import base64
import hashlib
import json
import lzma
import re
import sys

MARK = "    raise SystemExit('fast commit: sample file written, the scoring rerun runs every stage')\n"
FAST = "    FAST_STOP = True   # clean fast commit: later code is skipped, the scoring rerun runs it all\n"
PACK = re.compile(r"b85decode\('([^']+)'\)")       # V66AG-lineage cells: lzma + base85 source, sha256-asserted, exec'd


def wrap(src, name):
    return ("if not globals().get('FAST_STOP', False):\n"
            f"    exec(compile({src!r}, {name!r}, 'exec'), globals())\n")


def unpack(src):
    m = PACK.search(src)
    if not m or 'decompress' not in src:
        return None
    return lzma.decompress(base64.b85decode(m.group(1))).decode()


def repack(src, body):
    """Same packed cell with a new body: new base85 blob and the matching sha256 assert."""
    m = PACK.search(src)
    old = hashlib.sha256(unpack(src).encode()).hexdigest()
    assert src.count(old) == 1, 'packed cell: sha256 assert not found'
    out = src.replace(m.group(1), base64.b85encode(lzma.compress(body.encode())).decode(), 1)
    out = out.replace(old, hashlib.sha256(body.encode()).hexdigest(), 1)
    assert unpack(out) == body
    return out


def main(inp, out):
    nb = json.load(open(inp))
    seen = False
    n_wrapped = 0
    for i, c in enumerate(nb['cells']):
        if c['cell_type'] != 'code':
            continue
        src = ''.join(c['source']) if isinstance(c['source'], list) else c['source']
        if not seen:
            body = None if MARK in src else unpack(src)
            if MARK in src:
                head, tail = src.split(MARK, 1)
                src = head + FAST
                if tail.strip():
                    src += wrap(tail, f'<cell {i} tail>')
                seen = True
            elif body is not None and MARK in body:      # the marker sits inside a packed cell: transform and re-pack it
                head, tail = body.split(MARK, 1)
                src = repack(src, head + FAST + (wrap(tail, f'<cell {i} tail>') if tail.strip() else ''))
                seen = True
            elif "COMMIT_MODE = 'smoke'" in src:
                src = src.replace("COMMIT_MODE = 'smoke'", "COMMIT_MODE = 'fast' ", 1)
        else:
            src = wrap(src, f'<cell {i}>'); n_wrapped += 1
        c['source'] = src
        c['outputs'] = []
        c['execution_count'] = None
    assert seen, 'fast-commit SystemExit line not found'
    json.dump(nb, open(out, 'w'), indent=1)
    print('wrapped cells', n_wrapped)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
