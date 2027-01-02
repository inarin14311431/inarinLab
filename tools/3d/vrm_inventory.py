"""Inspect GLB metadata for local VRM/VRMA files. No names, URIs or paths are returned."""

import json
import math
import struct
import sys
from pathlib import Path

MAX_JSON_SIZE = 64 * 1024 * 1024


def require(ok):
    if not ok:
        raise ValueError("invalid field")


def mapping(value):
    require(isinstance(value, dict))
    return value


def array(value):
    require(isinstance(value, list))
    return value


def integer(value):
    require(type(value) is int and 0 <= value <= 0xFFFFFFFF)
    return value


def read_glb(path):
    """Read the initial JSON chunk only. Binary buffers and external resources are unused."""
    with path.open("rb") as stream:
        size = stream.seek(0, 2)
        stream.seek(0)
        magic, version, total, length, kind = struct.unpack("<4sIII4s", stream.read(20))
        require(magic == b"glTF" and version == 2 and total == size)
        require(kind == b"JSON" and 0 < length <= min(MAX_JSON_SIZE, size - 20))
        require(length % 4 == 0)
        return mapping(json.loads(stream.read(length).decode("utf-8")))


def triangles(doc):
    count = skipped = 0
    accessors = array(doc["accessors"])
    for mesh in array(doc["meshes"]):
        for prim in array(mapping(mesh)["primitives"]):
            if integer(mapping(prim).get("mode", 4)) != 4:
                skipped += 1
                continue
            ref = prim["indices"] if "indices" in prim else mapping(prim["attributes"])["POSITION"]
            points = integer(mapping(accessors[integer(ref)])["count"])
            require(points % 3 == 0)
            count += points // 3
    return count, skipped


def vrm(doc, extensions):
    modern = "VRMC_vrm" in extensions
    vrm_data = mapping(extensions["VRMC_vrm" if modern else "VRM"])
    # Only expose known version labels. Never echo arbitrary strings from input.
    version = vrm_data.get("specVersion")
    if version not in (("1.0",) if modern else ("0.0", "0.1", "0.2", "0.3", "0.4", "0.5")):
        version = "1.x" if modern else "0.x"
    bones = mapping(vrm_data["humanoid"])["humanBones"]
    if modern:
        bones = mapping(bones)
        expr = mapping(vrm_data.get("expressions", {}))
        expressions = sum(len(mapping(expr.get(k, {}))) for k in ("preset", "custom"))
        spring_data = mapping(extensions.get("VRMC_springBone", {}))
        groups = array(spring_data.get("springs", []))
        joints = sum(len(array(mapping(s)["joints"])) for s in groups)
        colliders = len(array(spring_data.get("colliders", [])))
    else:
        bones = array(bones)
        expressions = len(array(mapping(vrm_data.get("blendShapeMaster", {})).get("blendShapeGroups", [])))
        spring_data = mapping(vrm_data.get("secondaryAnimation", {}))
        groups = array(spring_data.get("boneGroups", []))
        # 0.x uses root bone groups. These cannot be counted as 1.0 joints.
        joints = colliders = None
    tri, skipped = triangles(doc)
    return dict(kind="VRM", spec_version=version, meshes=len(doc["meshes"]),
                triangles=tri, skipped_primitives=skipped, human_bones=len(bones),
                expressions=expressions, spring_groups=len(groups),
                spring_joint_entries=joints, colliders=colliders)


def vrma(doc, extensions):
    ext = mapping(extensions["VRMC_vrm_animation"])
    bones = mapping(mapping(ext["humanoid"])["humanBones"])
    expr = mapping(ext.get("expressions", {}))
    nodes = {integer(mapping(item)["node"]) for k in ("preset", "custom")
             for item in mapping(expr.get(k, {})).values()}
    animations = array(doc["animations"])
    anim = mapping(animations[0])
    channels = array(anim["channels"])
    targets = set()
    for channel in channels:
        target = mapping(mapping(channel)["target"])
        if "node" in target:
            targets.add(integer(target["node"]))
    accessors = array(doc["accessors"])
    times = []
    samplers = array(anim["samplers"])
    for sampler in samplers:
        index = integer(mapping(sampler)["input"])
        accessor = mapping(accessors[index])
        if "max" in accessor:
            t = array(accessor["max"])[0]
            require(type(t) in (float, int) and math.isfinite(t) and t >= 0)
            times.append(t)
    latest = max(times) if times and len(times) == len(samplers) else None
    return dict(kind="VRMA", human_bones=len(bones), animations=len(animations),
                channels=len(channels), expression_nodes=len(nodes),
                tracked_expression_nodes=len(nodes & targets), last_input_s=latest)


def inspect(path):
    doc = read_glb(path)
    extensions = mapping(doc["extensions"])
    kinds = {"VRM", "VRMC_vrm", "VRMC_vrm_animation"} & extensions.keys()
    require(len(kinds) == 1)
    if "VRMC_vrm_animation" in kinds:
        return vrma(doc, extensions)
    return vrm(doc, extensions)


def main(args):
    if not args or args in (["-h"], ["--help"]):
        print("Usage: python vrm_inventory.py FILE [FILE ...]")
        return 0 if args else 2
    records = []
    errors = 0
    for position, arg in enumerate(args, 1):
        try:
            info = inspect(Path(arg))
        except OSError:
            info = {"error": "unreadable"}
        except (ValueError, TypeError, KeyError, IndexError, struct.error, RecursionError, OverflowError):
            info = {"error": "invalid_or_unsupported"}
        errors += int("error" in info)
        records.append(dict(input_index=position, **info))
    result = dict(file_count=len(records), errors=errors, files=records)
    print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
