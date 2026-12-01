"""Small glTF mesh batches. Flat faces, repeatable UVs, shared PBR textures and GPU instances."""

import io
import json
import struct
from collections import defaultdict

import numpy as np
from layout import right, unit, xyz


def linear(color):
    x = np.frombuffer(bytes.fromhex(color.lstrip("#")), dtype=np.uint8) / 255.0
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


class Scene:
    def __init__(self):
        self.groups = defaultdict(list)
        self.settings = {}
        self.instances = {}
        self.materials = []
        self.material_ids = {}
        self.images = []
        self.textures = []
        self.views = []
        self.accessors = []
        self.binary = bytearray()

    def view(self, data):
        self.binary.extend(bytes((-len(self.binary)) % 4))
        self.views.append({"buffer": 0, "byteOffset": len(self.binary), "byteLength": len(data)})
        self.binary.extend(data)
        return len(self.views) - 1

    def accessor(self, arr, typ, component, bounds=False):
        dtype = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[component]
        a = np.ascontiguousarray(arr, dtype=dtype)
        entry = {
            "bufferView": self.view(a.tobytes()),
            "type": typ,
            "componentType": component,
            "count": len(a),
        }
        if bounds:
            entry.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        self.accessors.append(entry)
        return len(self.accessors) - 1

    def texture(self, name, im, quality=85, *, png=False):
        buf = io.BytesIO()
        if png:
            im.save(buf, "PNG")
        else:
            im.save(buf, "WEBP", quality=quality, method=5)
        index = len(self.images)
        self.images.append({"name": name, "mimeType": "image/png" if png else "image/webp", "bufferView": self.view(buf.getvalue())})
        source = {"source": index} if png else {"extensions": {"EXT_texture_webp": {"source": index}}}
        self.textures.append({"sampler": 0, **source})
        return len(self.textures) - 1

    def material(
        self, name, color, rough=0.85, texture=None, normal=None, metal=0, emissive=None, alpha=False
    ):
        pbr = {"baseColorFactor": [*linear(color), 1], "metallicFactor": metal, "roughnessFactor": rough}
        if texture is not None:
            pbr["baseColorTexture"] = {"index": texture}
        m = {"name": name, "pbrMetallicRoughness": pbr, "doubleSided": True}
        if normal is not None:
            m["normalTexture"] = {"index": normal, "scale": 0.38}
        if emissive:
            m["emissiveFactor"] = linear(emissive).tolist()
        if alpha:
            m.update(alphaMode="MASK", alphaCutoff=0.46)
        self.material_ids[name] = len(self.materials)
        self.materials.append(m)
        return name

    def mesh(self, name, mat, p, f, uv=None, normals=None, color=None, **extras):
        p = np.asarray(p, float).reshape(-1, 3)
        f = np.asarray(f, int).reshape(-1, 3)
        if not len(f):
            return
        if normals is None:
            face = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
            normals = np.zeros_like(p)
            for i in range(3):
                np.add.at(normals, f[:, i], face)
            normals = unit(normals)
        self.groups[name, mat].append(
            (
                p,
                f,
                np.asarray(normals),
                None if uv is None else np.asarray(uv).reshape(-1, 2),
                None if color is None else np.asarray(color).reshape(-1, 3),
            )
        )
        self.settings[name] = extras

    def strip(self, name, mat, p, uv=None, mask=None, up=True, **extras):
        rows, cols = p.shape[:2]
        i = np.arange(rows - 1)[:, None] * cols + np.arange(cols - 1)[None, :]
        if mask is not None:
            i = i[mask]
        f = np.stack((i, i + 1, i + cols, i + 1, i + cols + 1, i + cols), -1).reshape(-1, 3)
        v = p.reshape(-1, 3)
        if up and len(f) and np.mean(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])[:, 1]) < 0:
            f = f[:, ::-1]
        self.mesh(name, mat, v, f, uv, **extras)

    def faces(self, name, mat, quads, uv=None, **extras):
        p = np.asarray(quads, float).reshape(-1, 4, 3)
        if not len(p):
            return
        f = np.arange(len(p))[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])
        self.mesh(name, mat, p, f, uv, **extras)

    def box(self, name, mat, center, t, length, width, height, **extras):
        """A cuboid in a horizontal forward/right frame, with hard edges."""
        t = unit(np.array(t))
        r = right(t)
        c = np.asarray(center)
        along = xyz(t, 0) * length / 2
        across = xyz(r, 0) * width / 2
        top = np.array([0, height / 2, 0])
        v = np.array(
            [
                c - along - across - top,
                c + along - across - top,
                c + along + across - top,
                c - along + across - top,
                c - along - across + top,
                c + along - across + top,
                c + along + across + top,
                c - along + across + top,
            ]
        )
        self.faces(
            name,
            mat,
            v[[[0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7], [4, 5, 6, 7], [1, 0, 3, 2]]][:, ::-1],
            **extras,
        )

    def beam(self, name, mat, a, b, width, depth=None, **extras):
        a, b = np.asarray(a), np.asarray(b)
        t = unit(b - a)
        cross = unit(np.cross(t, [0, 1, 0] if abs(t[1]) < 0.99 else [1, 0, 0])) * width / 2
        up = unit(np.cross(cross, t)) * (width if depth is None else depth) / 2
        section = np.array([-cross - up, cross - up, cross + up, -cross + up])
        v = np.r_[section + a, section + b]
        self.faces(
            name,
            mat,
            v[[[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]]][:, ::-1],
            **extras,
        )

    def write(self, path, *, lines=(), start=None, asset=None):
        nodes = []
        meshes = []
        for (name, mat), pieces in self.groups.items():
            offset = 0
            tri = []
            for p, f, *_ in pieces:
                tri.append(f + offset)
                offset += len(p)
            p = np.concatenate([q[0] for q in pieces])
            f = np.concatenate(tri).ravel()
            attrs = {
                "POSITION": self.accessor(p, "VEC3", 5126, True),
                "NORMAL": self.accessor(np.concatenate([q[2] for q in pieces]), "VEC3", 5126),
            }
            for k, sem, typ in [(3, "TEXCOORD_0", "VEC2"), (4, "COLOR_0", "VEC3")]:
                if pieces[0][k] is not None:
                    attrs[sem] = self.accessor(np.concatenate([q[k] for q in pieces]), typ, 5126)
            prim = {
                "attributes": attrs,
                "indices": self.accessor(f, "SCALAR", 5123 if len(p) <= 65535 else 5125),
                "material": self.material_ids[mat],
            }
            n = {"name": name, "mesh": len(meshes), "extras": self.settings[name]}
            if name in self.instances:
                transforms = self.instances[name]
                n["extensions"] = {
                    "EXT_mesh_gpu_instancing": {
                        "attributes": {
                            key: self.accessor(vals, "VEC4" if key == "ROTATION" else "VEC3", 5126)
                            for key, vals in transforms.items()
                        }
                    }
                }
            nodes.append(n)
            meshes.append({"name": name, "primitives": [prim]})
        for name, points, closed in lines:
            ids = np.arange(len(points))
            edges = np.column_stack([ids, np.roll(ids, -1)])
            if not closed:
                edges = edges[:-1]
            primitive = {
                "mode": 1,
                "attributes": {"POSITION": self.accessor(points, "VEC3", 5126, True)},
                "indices": self.accessor(edges.ravel(), "SCALAR", 5125),
            }
            nodes.append({"name": name, "mesh": len(meshes)})
            meshes.append({"primitives": [primitive]})
        if start is not None:
            position, forward = start
            # Quaternion taking glTF +Y to the start arrow in the horizontal plane.
            rotation = [forward[1] / np.sqrt(2), 0, -forward[0] / np.sqrt(2), 1 / np.sqrt(2)]
            nodes.append({"name": "Track_Start", "translation": position.tolist(), "rotation": rotation})
        ext = (["EXT_texture_webp"] if any(im["mimeType"] == "image/webp" for im in self.images) else []) + (["EXT_mesh_gpu_instancing"] if self.instances else [])
        data = {
            "asset": asset or {
                "version": "2.0",
                "generator": "Spec Builds Kuwait Motor Town",
                "copyright": "Spec Builds; map data © OpenStreetMap contributors; USGS SRTM; Poly Haven",
            },
            "extensionsUsed": ext,
            "extensionsRequired": ext,
            "scene": 0,
            "scenes": [{"nodes": list(range(len(nodes)))}],
            "nodes": nodes,
            "meshes": meshes,
            "materials": self.materials,
            "textures": self.textures,
            "images": self.images,
            "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
            "accessors": self.accessors,
            "bufferViews": self.views,
            "buffers": [{"byteLength": len(self.binary)}],
        }
        j = json.dumps(data, separators=(",", ":")).encode()
        j += b" " * ((-len(j)) % 4)
        b = bytes(self.binary)
        b += bytes((-len(b)) % 4)
        path.write_bytes(
            struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b))
            + struct.pack("<I4s", len(j), b"JSON")
            + j
            + struct.pack("<I4s", len(b), b"BIN\0")
            + b
        )
