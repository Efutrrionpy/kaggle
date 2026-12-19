"""Build a one-change fast-commit variant of a base notebook.

usage: build_variant.py NAME CHANGE [CHANGE ...]
  CHANGE = append:PATH            append PATH's text as a new last code cell
         | replace:OLD=>NEW       replace OLD by NEW (exactly one code cell must contain OLD, once)
         | replacefile:OLDP=>NEWP the same with both texts read from files
VARIANT_BASE names the base notebook directory (an unwrapped inference.ipynb and its kernel-metadata.json).
Writes kaggle/NAME/inference.ipynb (exec-wrapped by make_fast_commit) and kaggle/NAME/kernel-metadata.json
(the base's, with id $KAGGLE_USERNAME/casmi26-NAME and a title that slugifies to it).
"""
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_fast_commit  # noqa: E402

BASE = Path(os.environ['VARIANT_BASE'])


def src_of(c):
    return ''.join(c['source']) if isinstance(c['source'], list) else c['source']


def main(name, *changes):
    nb = json.loads((BASE / 'inference.ipynb').read_text())
    for ch in changes:
        kind, arg = ch.split(':', 1)
        if kind == 'append':
            nb['cells'].append(dict(cell_type='code', execution_count=None, metadata={}, outputs=[],
                                    source=Path(arg).read_text()))
        elif kind in ('replace', 'replacefile'):
            old, new = arg.split('=>', 1)
            if kind == 'replacefile':                 # OLD_PATH=>NEW_PATH: texts read from files (multi-line patches)
                old, new = Path(old).read_text().rstrip('\n'), Path(new).read_text().rstrip('\n')
            hits = [c for c in nb['cells'] if c['cell_type'] == 'code' and old in src_of(c)]
            if not hits:                              # inside a packed (lzma + base85) cell: replace in the body and re-pack
                packed = [c for c in nb['cells'] if c['cell_type'] == 'code'
                          and old in (make_fast_commit.unpack(src_of(c)) or '')]
                assert len(packed) == 1, (old, 'packed hits', len(packed))
                body = make_fast_commit.unpack(src_of(packed[0]))
                assert body.count(old) == 1, (old, 'occurrences in packed body', body.count(old))
                packed[0]['source'] = make_fast_commit.repack(src_of(packed[0]), body.replace(old, new))
                continue
            assert len(hits) == 1 and src_of(hits[0]).count(old) == 1, (old, len(hits))
            hits[0]['source'] = src_of(hits[0]).replace(old, new)
        else:
            raise ValueError(ch)
    out = Path('kaggle') / name
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', suffix='.ipynb', delete=False) as f:
        json.dump(nb, f)
    make_fast_commit.main(f.name, str(out / 'inference.ipynb'))
    meta = json.loads((BASE / 'kernel-metadata.json').read_text())
    # Kaggle derives the slug from the title; a title that does not slugify to the id creates a differently named kernel
    meta.update(id=f"{os.environ['KAGGLE_USERNAME']}/casmi26-{name}", title='CASMI26 ' + name.replace('-', ' ').upper())
    (out / 'kernel-metadata.json').write_text(json.dumps(meta, indent=2))
    print('built', out)


if __name__ == '__main__':
    main(*sys.argv[1:])
