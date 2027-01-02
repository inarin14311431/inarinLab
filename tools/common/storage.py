"""Offline storage inventory. Reports may contain private paths. No mutation by default."""
from __future__ import annotations
import argparse
import collections
import csv
import hashlib
import json
import os
import shutil
import stat
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def special(s):
    # Junctions, cloud placeholders, symlinks, offline files, devices.
    return bool(getattr(s, 'st_file_attributes', 0) & 0x441400 or stat.S_ISLNK(s.st_mode))


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for buf in iter(lambda: f.read(2**20), b''):
            h.update(buf)
    return h.hexdigest()


def table(path, fields, rows):
    with path.open('x', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(fields)
        w.writerows(rows)


def scan(args):
    root = args.root.resolve(strict=True)
    dest = args.out.resolve()
    if dest.is_relative_to(root):
        raise ValueError('Choose an output directory outside the scan tree')
    dest.mkdir(parents=True, exist_ok=False)
    before = shutil.disk_usage(root)
    rows, omitted, errors, empty = [], [], [], []
    folders, ext, sizes = collections.Counter(), collections.Counter(), collections.Counter()
    seen = set()
    git = []
    def visit(d):
        try:
            with os.scandir(d) as listing:
                entries = sorted(listing, key=lambda e: e.name)
            if not entries:
                empty.append(str(d.relative_to(root)))
            for item in entries:
                p = Path(item.path)
                rel = p.relative_to(root).as_posix()
                if item.name == '.git':
                    git.append(d.relative_to(root).as_posix())
                if item.name == '.git' or rel in args.exclude:
                    omitted.append((rel, 'excluded'))
                    continue
                try:
                    st = item.stat(follow_symlinks=False)
                    if special(st):
                        omitted.append((rel, 'link/offline'))
                    elif stat.S_ISDIR(st.st_mode):
                        visit(p)
                    elif stat.S_ISREG(st.st_mode):
                        if os.name == 'nt':
                            st = p.lstat()  # Windows DirEntry can lack file ID/link count.
                        if special(st) or not stat.S_ISREG(st.st_mode):
                            raise ValueError('changed type')
                        n = st.st_size
                        key = (st.st_dev, st.st_ino) if st.st_ino else rel
                        same = key in seen
                        seen.add(key)
                        rows.append([rel, n, st.st_mtime_ns, str(key), st.st_nlink, int(same), ''])
                        sizes[n] += 1
                        ext[p.suffix.lower()] += n
                        for parent in p.parents:
                            folders[parent.relative_to(root).as_posix()] += n
                            if parent == root:
                                break
                except (OSError, ValueError) as e:
                    errors.append((rel, str(e)))
        except OSError as e:
            errors.append((str(d), str(e)))
    visit(root)
    cols = ['path', 'bytes', 'mtime_ns', 'file_id', 'nlink', 'alias', 'sha256']
    table(dest/'sizes.csv', cols, rows)
    table(dest/'top100.csv', cols, sorted(rows, key=lambda x: -x[1])[:100])
    table(dest/'extensions.csv', ['extension','bytes'], ext.most_common())
    table(dest/'folders.csv', ['folder','bytes'], folders.most_common())
    table(dest/'excluded.csv', ['path','reason'], omitted)
    table(dest/'empty.csv', ['folder'], ((s,) for s in empty))
    table(dest/'git.csv', ['folder'], ((s,) for s in git))
    print('files', len(rows), 'logical bytes', folders['.'], 'hash bytes',
          sum(n*k for n,k in sizes.items() if k>1), flush=True)
    def check(r):
        p = root/r[0]
        try:
            st = p.lstat()
            if special(st) or not stat.S_ISREG(st.st_mode):
                raise ValueError('changed type')
            sha = digest(p)
            end = p.lstat()
            if any((x.st_size, x.st_mtime_ns) != (r[1], r[2]) or
                   (x.st_ino and str((x.st_dev, x.st_ino)) != r[3]) for x in (st, end)):
                raise ValueError('changed during scan')
            r[-1] = sha
        except (OSError, ValueError) as e:
            errors.append((r[0], str(e)))
    groups = collections.defaultdict(list)
    if not args.sizes_only:
        # Limit the number of futures for large working directories.
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            for i in range(0, len(rows), 2048):
                for _ in pool.map(check, (r for r in rows[i:i+2048]
                                          if sizes[r[1]]>1 or args.hash_all)):
                    pass
        for r in rows:
            if r[-1]:
                groups[r[-1]].append(r)
    table(dest/'inventory.csv', cols, rows)
    table(dest/'errors.csv', ['path','error'], errors)
    dup = sorted((g for g in groups.values() if len(g)>1),
                 key=lambda g: -g[0][1]*(len(g)-1))
    table(dest/'duplicates.csv', cols, (r for g in dup for r in g))
    stats = dict(root=str(root), exclusions=args.exclude, disk_before=before._asdict(),
                 files=len(rows), logical_bytes=folders['.'], errors=len(errors),
                 unique_file_bytes=sum(r[1] for r in rows if not r[5]),
                 hash_mode='none' if args.sizes_only else 'all' if args.hash_all else 'same-size',
                 groups=len(dup), duplicate_members=sum(map(len, dup)),
                 extra_paths=sum(len(g)-1 for g in dup),
                 extra_files=sum(len({r[3] for r in g})-1 for g in dup),
                 extra_bytes=sum(g[0][1]*(len({r[3] for r in g})-1) for g in dup))
    (dest/'summary.json').write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding='utf8')
    print(stats, flush=True)
    if errors:
        raise SystemExit('Partial scan. Review errors.csv before making decisions.')


def checked_file(root, name):
    rel = Path(name)
    if (not name or rel.anchor or rel.as_posix() != name or '..' in rel.parts or
            ':' in name or '\\' in name or any(p.endswith((' ', '.')) for p in rel.parts)):
        raise ValueError('unsafe relative path')
    p = root
    for part in rel.parts:
        if (p/'.git').exists() or part.lower() in ('.git', 'node_modules', '.venv'):
            raise ValueError('repository or dependencies')
        p /= part
        st = p.lstat()
        if special(st):
            raise ValueError('link or placeholder')
    if not stat.S_ISREG(st.st_mode) or not p.resolve().is_relative_to(root) or st.st_nlink != 1:
        raise ValueError('not an independent local file')
    return p


def check_pair(root, row):
    if row.get('review') != 'unreferenced-copy' or not row.get('reason', '').strip():
        raise ValueError('review required')
    src = checked_file(root, row['remove'])
    keep = checked_file(root, row['keep'])
    if (src.parent.name.lower() not in {'downloads', 'duplicates', '05_重複候補_保管'}
            or src.suffix.lower() not in {'.zip', '.safetensors', '.7z'}
            or keep.suffix.lower() != src.suffix.lower() or src.samefile(keep)):
        raise ValueError('unsupported pair')
    def signature(p):
        s = p.lstat()
        return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_nlink
    initial = (signature(src), signature(keep))
    if not initial[0][2] == initial[1][2] == int(row['bytes']) > 0:
        raise ValueError('size mismatch')
    if not digest(src) == row['sha256'] == digest(keep):
        raise ValueError('hash mismatch')
    if initial != (signature(src), signature(keep)):
        raise ValueError('changed during review')
    return src


def cleanup(args):
    root = args.root.resolve(strict=True)
    out = args.out.resolve()
    if out.is_relative_to(root) or any((d/'.git').exists() for d in (root, *root.parents)):
        raise ValueError('use a separate report folder and a non-repository root')
    rows = json.loads(args.plan.read_text(encoding='utf-8-sig'))
    if not isinstance(rows, list) or not rows:
        raise ValueError('empty plan')
    targets = {checked_file(root, r['remove']) for r in rows}
    if len(targets) != len(rows) or any(checked_file(root, r['keep']) in targets for r in rows):
        raise ValueError('duplicate or chained target')
    out.mkdir(parents=True, exist_ok=False)
    with (out/'restore.json').open('x', encoding='utf8') as log:
        json.dump(rows, log, ensure_ascii=False, indent=2)
        log.flush()
        os.fsync(log.fileno())
    with (out/'events.jsonl').open('x', encoding='utf8') as log:
        for r in rows:
            src = check_pair(root, r)
            if args.apply:
                src.unlink()
            log.write(json.dumps(dict(path=r['remove'], removed=args.apply))+'\n')
            log.flush()
            os.fsync(log.fileno())
    print('Removed' if args.apply else 'Dry run', len(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--exclude', action='append', default=[], help='exact relative path using /')
    parser.add_argument('--jobs', type=int, default=3)
    parser.add_argument('--plan', type=Path, help='reviewed JSON pairs, dry run by default')
    parser.add_argument('--apply', action='store_true', help='permanently remove reviewed duplicates only')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--hash-all', action='store_true')
    modes.add_argument('--sizes-only', action='store_true')
    args = parser.parse_args()
    if args.apply and not args.plan:
        parser.error('--apply requires --plan')
    if args.plan:
        if args.exclude or args.hash_all or args.sizes_only:
            parser.error('scan options are not used with a plan')
        cleanup(args)
    else:
        scan(args)


if __name__ == '__main__':
    main()
