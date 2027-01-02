"""Read-only check of embedded images in the P2D1 files from P2D-AUDIT-MEIMEI.

Run with Python 3.10+ and Pillow (tested on Python 3.15 and Pillow 13).
    python p2d_audit.py Meimei_M06.p2d Meimei_M09.p2d
Use trusted local inputs. This checks the layout observed in this study,
not the validity of every possible P2D format. No rendering or extraction.
"""
import argparse
from collections import Counter
from io import BytesIO
import json
from pathlib import Path

from PIL import Image


def inspect_p2d(data):
    """Return counts by record type, actual image format and linear scale."""
    if data[:4] != b'P2D1' or len(data) < 8:
        raise ValueError('expected P2D1 header')
    start = 8 + int.from_bytes(data[4:8], 'little')
    if not 8 < start < len(data):
        raise ValueError('invalid metadata length')
    obj = json.loads(data[8:start])
    if not (obj.get('layers') and obj.get('config') and obj.get('shapes')):
        raise ValueError('missing layer, configuration or shape data')
    counts = Counter()
    pos = 0
    for group in ('layers', 'views'):
        for i, row in enumerate(obj.get(group, [])):
            a, n = row['offset'], row['length']
            w, h = row['w'], row['h']
            if not all(type(x) is int for x in (a, n, w, h)):
                raise ValueError(f'{group}[{i}] expected integer fields')
            if a != pos or min(n, w, h) <= 0 or start + a + n > len(data):
                raise ValueError(f'{group}[{i}] invalid interval or dimensions')
            with Image.open(BytesIO(data[start+a:start+a+n]), formats=['PNG', 'WEBP']) as im:
                scale = im.width // w
                if row['mime'] != 'image/' + im.format.lower():
                    raise ValueError(f'{group}[{i}] MIME mismatch')
                if scale not in (1, 2, 4) or (w*scale, h*scale) != im.size:
                    raise ValueError(f'{group}[{i}] scale outside the study')
                im.load()
                counts[f'{group}_{im.format}_{scale}x'] += 1
            pos += n
    if start + pos != len(data):
        raise ValueError('unexpected trailing bytes')
    return counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', type=Path, nargs='+')
    args = parser.parse_args()
    total = Counter()
    records = []
    for number, path in enumerate(args.files, 1):
        stats = inspect_p2d(path.read_bytes())
        records.append({'input': number, 'counts': stats})
        total.update(stats)
    print(json.dumps({'files': records, 'total': total}, sort_keys=True, indent=2))
