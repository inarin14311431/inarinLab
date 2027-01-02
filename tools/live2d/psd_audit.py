"""Read-only inventory of RGB8 PSD v1 layers, optional manifest and previous PSD.

Use trusted local files. A layer digest covers encoded channel bytes, not a
decoded composite. Equal means identical stored data. Different compression
alone can change a digest. No image bytes or layer names in CLI output.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import zipfile


def layers(data):
    """Parse PSD layer records only, including group markers (no PSB or embedded documents)."""
    pos = 0

    def take(n):
        nonlocal pos
        if n < 0 or pos + n > len(data):
            raise ValueError("truncated PSD")
        pos += n
        return memoryview(data)[pos-n:pos]

    def read(fmt):
        fmt = ">" + fmt
        return struct.unpack(fmt, take(struct.calcsize(fmt)))

    def u32():
        return read("I")[0]

    signature, version, _, height, width, depth, mode = read("4sH6xHIIHH")
    if (signature, version, depth, mode) != (b"8BPS", 1, 8, 3):
        raise ValueError("expected 8-bit RGB PSD version 1")
    take(u32())
    take(u32())
    section = u32()
    end = pos + section
    if end > len(data) or section < 6:
        raise ValueError("no readable layer info")
    length = u32()
    stop = pos + length
    if length < 2 or stop > end:
        raise ValueError("invalid layer info")
    count = abs(read("h")[0])
    records = []
    for _ in range(count):
        y, x, bottom, right, n = read("iiiiH")
        channels = [read("hI") for _ in range(n)]
        if bytes(take(4)) != b"8BIM":
            raise ValueError("invalid blend mode signature")
        blend, opacity, clip, flags = read("4sBBBx")
        size = u32()
        extra = pos + size
        mask = u32()
        take(mask)
        take(u32())
        length = read("B")[0]
        name = bytes(take(length)).decode("mac_roman")
        take((-length-1) % 4)
        divider = 0
        while pos + 12 <= extra:
            sig, key, size = read("4s4sI")
            if sig not in (b"8BIM", b"8B64") or pos + size > extra:
                raise ValueError("invalid additional layer info")
            payload = take(size)
            if key == b"luni":
                n = struct.unpack(">I", payload[:4])[0]
                name = bytes(payload[4:4+2*n]).decode("utf-16-be").rstrip("\0")
            if key in (b"lsct", b"lsdk"):
                divider = struct.unpack(">I", payload[:4])[0]
            take(size % 2)
        take(extra-pos)
        records.append(dict(name=name, bbox=[x, y, right-x, bottom-y],
                            visible=not bool(flags & 2), clipping=bool(clip),
                            opacity=opacity, blend=blend.decode("ascii"),
                            mask=mask > 0, channels=channels, divider=divider))
    for layer in records:
        digest = hashlib.sha256()
        for channel, size in layer.pop("channels"):
            digest.update(struct.pack(">hI", channel, size))
            digest.update(take(size))
        layer["digest"] = digest.hexdigest()
    if not 0 <= stop - pos <= 3:
        raise ValueError("unexpected channel data length")
    parents = []
    for layer in reversed(records):
        if layer["divider"] in (1, 2):
            parents.append(layer["name"])
        elif layer["divider"] == 3:
            if not parents:
                raise ValueError("unexpected group end")
            parents.pop()
        else:
            layer["path"] = (*parents, layer["name"])
    if parents:
        raise ValueError("unclosed group")
    return [width, height], records


def inspect(data, manifest=None, previous=None):
    canvas, records = layers(data)
    groups = sum(r["divider"] in (1, 2) for r in records)
    ends = sum(r["divider"] == 3 for r in records)
    records = [r for r in records if r["divider"] == 0]
    names = [r["name"] for r in records]
    summary = dict(canvas=canvas, groups=groups, ends=ends, layers=len(records), hidden=sum(not r["visible"] for r in records),
                   masks=sum(r["mask"] for r in records), clipped=sum(r["clipping"] for r in records),
                   duplicate_names=len(records)-len(set(names)),
                   duplicate_paths=len(records)-len({r["path"] for r in records}))
    if manifest is not None:
        expected = manifest.get("psd_sha256")
        summary["sha256_match"] = hashlib.sha256(data).hexdigest() == expected if expected else None
        parts = manifest.get("parts")
        if isinstance(parts, list):
            ids = [p["id"] for p in parts]
            summary["parts"] = len(parts)
            summary["exact_ids"] = sorted(names) == sorted(ids)
            summary["order"] = "same" if ids == names else "reverse" if ids == names[::-1] else "other"
            if summary["exact_ids"] and not summary["duplicate_names"]:
                lookup = {r["name"]: r for r in records}
                for source, field in [("bbox", "bbox"), ("visible_default", "visible"), ("clipping", "clipping")]:
                    checks = [p[source] != lookup[p["id"]][field] for p in parts if source in p]
                    summary[source] = dict(checked=len(checks), mismatch=sum(checks))
    if previous is not None:
        _, old = layers(previous)
        old = [r for r in old if r["divider"] == 0]
        index = {r["path"]: r for r in old}
        if len(old) != len(index) or summary["duplicate_paths"]:
            raise ValueError("nonunique layer paths")
        pairs = [(r, index[r["path"]]) for r in records if r["path"] in index]
        summary["common"] = len(pairs)
        shifts = Counter(tuple(a-b for a,b in zip(r["bbox"],s["bbox"])) for r,s in pairs)
        summary["bbox_changes_xywh"] = [dict(delta=shift,count=n) for shift,n in shifts.most_common()]
        summary["channels_equal"] = sum(r["digest"] == s["digest"] for r, s in pairs)
        summary["position_only"] = sum(r["bbox"][:2] != s["bbox"][:2] and
                                       r["bbox"][2:] == s["bbox"][2:] and
                                       {k:v for k,v in r.items() if k != "bbox"} ==
                                       {k:v for k,v in s.items() if k != "bbox"} for r,s in pairs)
    return summary


def load(path):
    """Accept a PSD or a local ZIP with exactly one PSD and at most one manifest."""
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            files = archive.namelist()
            psd, = [p for p in files if p.lower().endswith(".psd")]
            meta = [p for p in files if Path(p).name.lower().startswith("manifest") and p.lower().endswith(".json")]
            if len(meta) > 1:
                raise ValueError("multiple manifests")
            return archive.read(psd), json.loads(archive.read(meta[0])) if meta else None
    return path.read_bytes(), None


def inventory(root):
    """Repeat the January 2027 sample selection in a local character tree.

    Work on a snapshot. Do not infer independent production versions from counts.
    """
    rows = []
    for character in ("ライラ", "カンナ", "シュユ", "カガチ", "アリサエマ", "シラモ（白雲）", "メイメイ"):
        base = root / character
        for item in sorted(base.rglob("*.zip" if character in ("ライラ", "カンナ") else "*.psd")):
            if character == "ライラ" and ("重複" in str(item.relative_to(base)) or not item.name.startswith("Lyra_")):
                continue
            data, meta = load(item)
            if character == "シュユ" and "master" in item.name:
                single, = item.parent.glob("manifest*.json")
                meta = json.loads(single.read_bytes())
            row = inspect(data, meta)
            row["character"] = character
            row["file_digest"] = hashlib.sha256(data).hexdigest()
            rows.append(row)

    def totals(group):
        selected = [v for v in group if "parts" in v]
        return dict(files=len(group), unique_files=len({v["file_digest"] for v in group}),
                    layers=sum(v["layers"] for v in group),
                    grouped=sum(bool(v["groups"]) for v in group),
                    repeated_names=sum(bool(v["duplicate_names"]) for v in group),
                    repeated_paths=sum(bool(v["duplicate_paths"]) for v in group),
                    pairs=len(selected), parts=sum(v["parts"] for v in selected),
                    id_mismatches=sum(not v["exact_ids"] for v in selected),
                    order=Counter(v["order"] for v in selected),
                    hash_matches=Counter(str(v["sha256_match"]) for v in selected),
                    fields={key:{m:sum(v.get(key,{}).get(m,0) for v in selected) for m in ("checked","mismatch")}
                            for key in ("bbox","visible_default","clipping")})
    return {"total":totals(rows), **{k: totals([v for v in rows if v["character"] == k])
                                      for k in sorted({v["character"] for v in rows})}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    if not args.file.exists():
        parser.error("input not found")
    if args.file.is_dir():
        if args.manifest or args.previous:
            parser.error("manifest and previous apply to single files only")
        print(json.dumps(inventory(args.file), ensure_ascii=False, indent=2))
        raise SystemExit
    data, manifest = load(args.file)
    if args.manifest:
        manifest = json.loads(args.manifest.read_bytes())
    previous = load(args.previous)[0] if args.previous else None
    print(json.dumps(inspect(data, manifest, previous), indent=2))
