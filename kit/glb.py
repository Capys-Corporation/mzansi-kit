"""Read (and, for the tests, write back) a finished GLB with numpy only."""
import json
import struct

import numpy as np

_COMPONENT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read(path):
    """(json document, binary chunk)."""
    with open(path, "rb") as handle:
        data = handle.read()
    magic, _, total = struct.unpack("<4sII", data[:12])
    if magic != b"glTF" or total != len(data):
        raise ValueError("not a whole GLB file")
    doc, blob, at = None, b"", 12
    while at < len(data):
        size, kind = struct.unpack("<I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + size]
        if kind == b"JSON":
            doc = json.loads(body)
        elif kind[:3] == b"BIN":
            blob = body
        at += 8 + size
    return doc, bytearray(blob)


def write(path, doc, blob):
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    blob = bytes(blob) + b"\0" * (-len(blob) % 4)
    total = 12 + 8 + len(text) + 8 + len(blob)
    with open(path, "wb") as handle:
        handle.write(struct.pack("<4sII", b"glTF", 2, total))
        handle.write(struct.pack("<I4s", len(text), b"JSON") + text)
        handle.write(struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def view(doc, blob, index):
    """A writable numpy window on one accessor."""
    acc = doc["accessors"][index]
    bv = doc["bufferViews"][acc["bufferView"]]
    kind = np.dtype(_COMPONENT[acc["componentType"]]).newbyteorder("<")
    width = _WIDTH[acc["type"]]
    start = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride") or kind.itemsize * width
    return np.ndarray((acc["count"], width), dtype=kind, buffer=blob, offset=start,
                      strides=(stride, kind.itemsize))


def _local(node):
    if "matrix" in node:
        return np.array(node["matrix"], float).reshape(4, 4).T
    out = np.eye(4)
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    turn = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    out[:3, :3] = turn @ np.diag(node.get("scale", (1, 1, 1)))
    out[:3, 3] = node.get("translation", (0, 0, 0))
    return out


def world_matrices(doc, moved=None):
    """moved: {node: {"translation" or "rotation": value}} to use instead of what the file stands in."""
    nodes = doc.get("nodes", [])
    out = {}

    def walk(i, parent):
        out[i] = parent @ _local({**nodes[i], **(moved or {}).get(i, {})})
        for child in nodes[i].get("children", []):
            walk(child, out[i])

    scene = doc["scenes"][doc.get("scene", 0)]
    for root in scene["nodes"]:
        walk(root, np.eye(4))
    return out


def moved(doc, blob, clip, share):
    """What the nodes do at a moment (0 start .. 1 end) of a movement, for world_matrices."""
    out = {}
    for channel in clip["channels"]:
        sampler = clip["samplers"][channel["sampler"]]
        times = view(doc, blob, sampler["input"])[:, 0]
        values = view(doc, blob, sampler["output"])
        at = times[0] + share * (times[-1] - times[0])
        i = int(np.argmin(np.abs(times - at)))
        target = channel["target"]
        out.setdefault(target["node"], {})[target["path"]] = [float(v) for v in values[i]]
    return out


def skinning(doc, blob, node, prim, worlds):
    """(4 x 4 matrix for every corner, the weights) of a skinned part."""
    skin = doc["skins"][node["skin"]]
    binds = view(doc, blob, skin["inverseBindMatrices"]).astype(float).reshape(-1, 4, 4).transpose(0, 2, 1)
    turns = np.stack([worlds[j] @ b for j, b in zip(skin["joints"], binds)])
    joints = view(doc, blob, prim["attributes"]["JOINTS_0"]).astype(int)
    weights = view(doc, blob, prim["attributes"]["WEIGHTS_0"]).astype(float)
    if doc["accessors"][prim["attributes"]["WEIGHTS_0"]]["componentType"] != 5126:
        weights = weights / np.iinfo(_COMPONENT[doc["accessors"][prim["attributes"]["WEIGHTS_0"]]["componentType"]]).max
    return np.einsum("ij,ijkl->ikl", weights, turns[joints]), weights


def triangles(doc, blob, pose=None):
    """All triangles in world space: pos (n,3,3), uv (n,3,2), normal (n,3,3),
    glass (n,), node (n,) node names. A person comes in the pose the file stands in, or in `pose`."""
    pos, uvs, normals, glass, names = [], [], [], [], []
    worlds = world_matrices(doc, pose)
    for i, matrix in worlds.items():
        node = doc["nodes"][i]
        if "mesh" not in node:
            continue
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            if prim.get("mode", 4) != 4:
                raise ValueError("not triangles")
            p = view(doc, blob, prim["attributes"]["POSITION"]).astype(float)
            t = view(doc, blob, prim["attributes"]["TEXCOORD_0"]).astype(float)
            n = view(doc, blob, prim["attributes"]["NORMAL"]).astype(float)
            if "skin" in node:
                turns, _ = skinning(doc, blob, node, prim, worlds)
                p = np.einsum("ijk,ik->ij", turns[:, :3, :3], p) + turns[:, :3, 3]
                n = np.einsum("ijk,ik->ij", turns[:, :3, :3], n)
            else:
                p = p @ matrix[:3, :3].T + matrix[:3, 3]
                n = n @ np.linalg.inv(matrix[:3, :3])
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            idx = view(doc, blob, prim["indices"])[:, 0].astype(int).reshape(-1, 3)
            material = doc["materials"][prim["material"]]
            pos.append(p[idx])
            uvs.append(t[idx])
            normals.append(n[idx])
            glass += [material.get("alphaMode") == "BLEND"] * len(idx)
            names += [node["name"]] * len(idx)
    return (np.concatenate(pos), np.concatenate(uvs), np.concatenate(normals),
            np.array(glass), np.array(names))
