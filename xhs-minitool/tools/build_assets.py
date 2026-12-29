#!/usr/bin/env python3
"""
Convert 22 Blender GLB city dioramas + 14-day Open-Meteo weather JSON into
Xiaohongshu MiniTool-compliant offline assets:
  - pkg/assets/weather-14d.js       (classic script, 14-day real forecast + climate fallback)
  - pkg/assets/cities/<slug>.js     (classic script, quantized Int16 meshes merged by material)
  - pkg/assets/tex/<hash>.webp      (deduplicated WebP signboard textures)
"""
import base64
import glob
import hashlib
import json
import math
import os
import re
import struct
import subprocess
import tempfile
import zipfile

ROOT = "/Users/daniel/workspace/blender"
MODELS_DIR = os.path.join(ROOT, "models")
PKG_DIR = os.path.join(ROOT, "xhs-minitool", "pkg")
CITIES_OUT = os.path.join(PKG_DIR, "assets", "cities")
TEX_OUT = os.path.join(PKG_DIR, "assets", "tex")
WEATHER_RAW = "/Users/daniel/.gemini/antigravity/brain/650da09b-818b-4398-a967-64d1ab1a7412/scratch/weather_14d_raw.json"
WEATHER_OUT = os.path.join(PKG_DIR, "assets", "weather-14d.js")

os.makedirs(CITIES_OUT, exist_ok=True)
os.makedirs(TEX_OUT, exist_ok=True)

# Materials that look best with smooth vertex normals (computed on load);
# architectural boxy meshes use flatShading=true for razor-sharp edges & 3x smaller vertices!
SMOOTH_MAT_PATTERNS = (
    "cloud", "foliage", "boug", "leaf", "leaves", "palm", "willow", "frond",
    "skin", "hair", "umbrella", "lantern", "pearl", "dome", "sphere", "globe",
    "water", "river", "lake", "sea", "wave", "trunk", "bark", "car_", "taxi",
    "keivan", "train_body", "wheel", "tire", "lamp_glow", "bamboo_glass",
    "bamboo_grid", "canton", "tower_ring", "statue", "buddha", "lotus", "ring",
    "arch", "maywind", "bridge_cable",
)

def is_smooth_mat(name):
    low = (name or "").lower()
    return any(p in low for p in SMOOTH_MAT_PATTERNS)

def is_anim_root(name):
    if not name:
        return False
    if name in ("Anim_Train", "Anim_Car_Taxi", "Anim_Car_KeiVan"):
        return True
    if re.match(r"^Anim_(Cloud|Lantern|Pedestrian)_\d+$", name):
        return True
    return False

def is_keep_child_name(name):
    return bool(name and (name.endswith("_Umbrella") or is_anim_root(name)))

# --- Minimal 4x4 matrix math (column-major glTF convention stored as row-major 4x4) ---
def mat4_identity():
    return [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]

def mat4_mul(a, b):
    out = [[0.0]*4 for _ in range(4)]
    for i in range(4):
        ai0, ai1, ai2, ai3 = a[i]
        for j in range(4):
            out[i][j] = ai0*b[0][j] + ai1*b[1][j] + ai2*b[2][j] + ai3*b[3][j]
    return out

def mat4_from_trs(t, r, s):
    x, y, z, w = r
    xx, yy, zz = x*x, y*y, z*z
    xy, xz, yz = x*y, x*z, y*z
    wx, wy, wz = w*x, w*y, w*z
    sx, sy, sz = s
    return [
        [(1.0 - 2.0*(yy + zz))*sx, 2.0*(xy - wz)*sy,         2.0*(xz + wy)*sz,         t[0]],
        [2.0*(xy + wz)*sx,         (1.0 - 2.0*(xx + zz))*sy, 2.0*(yz - wx)*sz,         t[1]],
        [2.0*(xz - wy)*sx,         2.0*(yz + wx)*sy,         (1.0 - 2.0*(xx + yy))*sz, t[2]],
        [0.0,                      0.0,                      0.0,                      1.0],
    ]

def node_local_mat(node):
    if "matrix" in node:
        m = node["matrix"]
        return [
            [m[0], m[4], m[8],  m[12]],
            [m[1], m[5], m[9],  m[13]],
            [m[2], m[6], m[10], m[14]],
            [m[3], m[7], m[11], m[15]],
        ]
    t = node.get("translation", [0.0, 0.0, 0.0])
    r = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
    s = node.get("scale", [1.0, 1.0, 1.0])
    return mat4_from_trs(t, r, s)

def transform_pt(m, x, y, z):
    return (
        m[0][0]*x + m[0][1]*y + m[0][2]*z + m[0][3],
        m[1][0]*x + m[1][1]*y + m[1][2]*z + m[1][3],
        m[2][0]*x + m[2][1]*y + m[2][2]*z + m[2][3],
    )

def mat4_det3(m):
    return (
        m[0][0]*(m[1][1]*m[2][2] - m[1][2]*m[2][1])
        - m[0][1]*(m[1][0]*m[2][2] - m[1][2]*m[2][0])
        + m[0][2]*(m[1][0]*m[2][1] - m[1][1]*m[2][0])
    )

# --- glTF binary reader ---
COMP_FMT = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
COMP_SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
TYPE_CNT = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

def read_accessor(g, bin_blob, acc_idx):
    acc = g["accessors"][acc_idx]
    bv = g["bufferViews"][acc["bufferView"]]
    comp = acc["componentType"]
    cnt = TYPE_CNT[acc["type"]]
    csize = COMP_SIZE[comp]
    stride = bv.get("byteStride", cnt * csize)
    offset = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    fmt = "<" + COMP_FMT[comp] * cnt
    st = struct.Struct(fmt)
    n = acc["count"]
    out = [None] * n
    for i in range(n):
        pos = offset + i * stride
        vals = st.unpack_from(bin_blob, pos)
        out[i] = vals[0] if cnt == 1 else vals
    return out

def linear_to_srgb_hex(rgb):
    def c(v):
        v = max(0.0, min(1.0, float(v)))
        s = v * 12.92 if v <= 0.0031308 else 1.055 * (v ** (1.0 / 2.4)) - 0.055
        return max(0, min(255, int(round(s * 255))))
    return (c(rgb[0]) << 16) | (c(rgb[1]) << 8) | c(rgb[2])

# --- Texture WebP export + deduplication ---
TEX_CACHE = {}

def export_webp(img_bytes, mime):
    h = hashlib.sha256(img_bytes).hexdigest()[:12]
    fname = f"{h}.webp"
    if h in TEX_CACHE:
        return fname
    out_path = os.path.join(TEX_OUT, fname)
    ext = ".jpg" if "jpeg" in (mime or "") else ".png"
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "src" + ext)
        with open(src, "wb") as f:
            f.write(img_bytes)
        # Resize oversized textures to max 512px while keeping aspect ratio
        resized = os.path.join(td, "res.png")
        subprocess.run(
            ["sips", "-Z", "512", "-s", "format", "png", src, "--out", resized],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        subprocess.run(
            ["/opt/homebrew/bin/cwebp", "-quiet", "-q", "80", "-m", "6", resized, "-o", out_path],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    TEX_CACHE[h] = os.path.getsize(out_path)
    return fname

def zigzag16(v):
    # Map signed delta in [-32768, 32767] to [0, 65535]
    return ((v << 1) ^ (v >> 15)) & 0xFFFF

def encode_u16_byte_planar(arr):
    """Split uint16 array into [all low bytes][all high bytes] so DEFLATE crushes 0x00 high bytes."""
    n = len(arr)
    out = bytearray(n * 2)
    for i, v in enumerate(arr):
        out[i] = v & 0xFF
        out[n + i] = (v >> 8) & 0xFF
    return out

def pack_geometry_chunks(verts_pos, verts_uv, indices, has_uv, max_chunk_bytes=88000):
    """
    Weld vertices at 12-bit (0..4095) quantized resolution (~1.9mm on 8m diorama),
    drop degenerate triangles, encode positions as planar delta-zigzag byte-split
    and indices as delta-zigzag byte-split for 2x+ DEFLATE compression with ZERO WASM!
    """
    if not indices or not verts_pos:
        return []
    QMAX = 4095.0
    xs = [p[0] for p in verts_pos]
    ys = [p[1] for p in verts_pos]
    zs = [p[2] for p in verts_pos]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_z, max_z = min(zs), max(zs)
    sx = max(max_x - min_x, 1e-5)
    sy = max(max_y - min_y, 1e-5)
    sz = max(max_z - min_z, 1e-5)

    vmap = {}
    q_pos = []
    q_uv = []
    remap = [0] * len(verts_pos)
    for i, p in enumerate(verts_pos):
        qx = max(0, min(4095, int(round((p[0] - min_x) / sx * QMAX))))
        qy = max(0, min(4095, int(round((p[1] - min_y) / sy * QMAX))))
        qz = max(0, min(4095, int(round((p[2] - min_z) / sz * QMAX))))
        if has_uv:
            u, v = verts_uv[i]
            qu = max(-32767, min(32767, int(round(u * 2048.0))))
            qv = max(-32767, min(32767, int(round(v * 2048.0))))
            key = (qx, qy, qz, qu, qv)
        else:
            key = (qx, qy, qz)
        idx = vmap.get(key)
        if idx is None:
            idx = len(q_pos)
            vmap[key] = idx
            q_pos.append((qx, qy, qz))
            if has_uv:
                q_uv.append((qu, qv))
        remap[i] = idx

    tris = []
    for k in range(0, len(indices) - 2, 3):
        a = remap[indices[k]]
        b = remap[indices[k + 1]]
        c = remap[indices[k + 2]]
        if a != b and b != c and a != c:
            tris.append((a, b, c))
    if not tris:
        return []

    max_tris_per_chunk = max(100, max_chunk_bytes // 6)
    max_verts_per_chunk = max(100, max_chunk_bytes // (10 if has_uv else 6))
    chunks = []
    cur_vmap = {}
    cur_pos = []
    cur_uv = []
    cur_idx = []

    def flush():
        if not cur_idx:
            return
        # Planar delta-encoded positions: [dx..., dy..., dz...] -> byte-planar uint16
        nv = len(cur_pos)
        pos_deltas = [0] * (nv * 3)
        px = py = pz = 0
        for vi, (qx, qy, qz) in enumerate(cur_pos):
            pos_deltas[vi] = zigzag16(qx - px)
            pos_deltas[nv + vi] = zigzag16(qy - py)
            pos_deltas[2 * nv + vi] = zigzag16(qz - pz)
            px, py, pz = qx, qy, qz
        pos_bytes = encode_u16_byte_planar(pos_deltas)

        # Delta-encoded indices -> byte-planar uint16
        ni = len(cur_idx)
        idx_deltas = [0] * ni
        prev_i = 0
        for ii, iv in enumerate(cur_idx):
            idx_deltas[ii] = zigzag16(iv - prev_i)
            prev_i = iv
        idx_bytes = encode_u16_byte_planar(idx_deltas)

        uv_b64 = ""
        if has_uv:
            uv_deltas = [0] * (nv * 2)
            pu = pv = 0
            for vi, (qu, qv) in enumerate(cur_uv):
                uv_deltas[vi] = zigzag16(qu - pu)
                uv_deltas[nv + vi] = zigzag16(qv - pv)
                pu, pv = qu, qv
            uv_bytes = encode_u16_byte_planar(uv_deltas)
            uv_b64 = base64.b64encode(uv_bytes).decode("ascii")

        chunks.append({
            "b": [round(min_x, 4), round(min_y, 4), round(min_z, 4), round(sx, 4), round(sy, 4), round(sz, 4)],
            "p": base64.b64encode(pos_bytes).decode("ascii"),
            "i": base64.b64encode(idx_bytes).decode("ascii"),
            "u": uv_b64,
            "tc": ni // 3,
            "vc": nv,
        })

    for (a, b, c) in tris:
        if len(cur_idx) // 3 >= max_tris_per_chunk or len(cur_pos) + 3 >= min(65530, max_verts_per_chunk):
            flush()
            cur_vmap = {}
            cur_pos = []
            cur_uv = []
            cur_idx = []
        for orig_v in (a, b, c):
            lv = cur_vmap.get(orig_v)
            if lv is None:
                lv = len(cur_pos)
                cur_vmap[orig_v] = lv
                cur_pos.append(q_pos[orig_v])
                if has_uv:
                    cur_uv.append(q_uv[orig_v])
            cur_idx.append(lv)
    flush()
    return chunks

def convert_glb(glb_path):
    slug = os.path.splitext(os.path.basename(glb_path))[0]
    with open(glb_path, "rb") as f:
        data = f.read()
    jlen = struct.unpack("<I", data[12:16])[0]
    g = json.loads(data[20:20+jlen])
    bin_off = 20 + jlen
    blen = struct.unpack("<I", data[bin_off:bin_off+4])[0]
    bin_blob = data[bin_off+8:bin_off+8+blen]

    # Export images -> WebP
    img_files = []
    for im in g.get("images", []):
        bv = g["bufferViews"][im["bufferView"]]
        off = bv.get("byteOffset", 0)
        raw = bin_blob[off:off+bv["byteLength"]]
        img_files.append(export_webp(raw, im.get("mimeType", "image/png")))

    def tex_file(tex_info):
        if not tex_info:
            return ""
        tex = g["textures"][tex_info["index"]]
        return img_files[tex["source"]]

    # Materials
    mats_out = []
    mat_has_uv = []
    for mi, m in enumerate(g.get("materials", [])):
        name = m.get("name", f"mat_{mi}")
        pbr = m.get("pbrMetallicRoughness", {})
        bc = pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0])
        col_hex = linear_to_srgb_hex(bc[:3])
        opacity = round(float(bc[3]), 3) if len(bc) > 3 else 1.0
        alpha_mode = m.get("alphaMode", "OPAQUE")
        if alpha_mode == "OPAQUE":
            opacity = 1.0
        rough = round(float(pbr.get("roughnessFactor", 0.7)), 3)
        metal = round(float(pbr.get("metallicFactor", 0.0)), 3)
        ef = m.get("emissiveFactor", [0.0, 0.0, 0.0])
        em_hex = linear_to_srgb_hex(ef)
        em_ext = m.get("extensions", {}).get("KHR_materials_emissive_strength", {})
        em_int = round(float(em_ext.get("emissiveStrength", 1.0 if em_hex else 0.0)), 3)
        ds = 1 if m.get("doubleSided", False) else 0
        btex = tex_file(pbr.get("baseColorTexture"))
        etex = tex_file(m.get("emissiveTexture"))
        has_uv = bool(btex or etex)
        smooth = 1 if is_smooth_mat(name) else 0
        mats_out.append([name, col_hex, rough, metal, em_hex, em_int, opacity, ds, btex, etex, smooth])
        mat_has_uv.append(has_uv)

    # Static geometry accumulator by material index
    static_by_mat = {}  # mat_idx -> [pos_list, uv_list, idx_list]

    def append_mesh_to_bucket(bucket, mesh_idx, xform):
        flip = mat4_det3(xform) < 0.0
        mesh = g["meshes"][mesh_idx]
        for pr in mesh["primitives"]:
            mi = pr.get("material", 0)
            has_uv = mat_has_uv[mi]
            pos_raw = read_accessor(g, bin_blob, pr["attributes"]["POSITION"])
            uv_raw = read_accessor(g, bin_blob, pr["attributes"]["TEXCOORD_0"]) if (has_uv and "TEXCOORD_0" in pr["attributes"]) else None
            if "indices" in pr:
                idx_raw = read_accessor(g, bin_blob, pr["indices"])
            else:
                idx_raw = list(range(len(pos_raw)))
            entry = bucket.setdefault(mi, [[], [], []])
            base = len(entry[0])
            for p in pos_raw:
                entry[0].append(transform_pt(xform, p[0], p[1], p[2]))
            if has_uv:
                if uv_raw:
                    entry[1].extend(uv_raw)
                else:
                    entry[1].extend([(0.0, 0.0)] * len(pos_raw))
            if flip:
                for k in range(0, len(idx_raw) - 2, 3):
                    entry[2].extend((base + idx_raw[k], base + idx_raw[k+2], base + idx_raw[k+1]))
            else:
                for iv in idx_raw:
                    entry[2].append(base + iv)

    anim_nodes_out = []

    def build_anim_node(node_idx, parent_world_is_ident=True):
        node = g["nodes"][node_idx]
        name = node.get("name", "")
        t = node.get("translation", [0.0, 0.0, 0.0])
        r = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
        s = node.get("scale", [1.0, 1.0, 1.0])
        local_bucket = {}
        children_out = []

        def collect_into_local(ci, rel_mat):
            cn = g["nodes"][ci]
            cname = cn.get("name", "")
            if is_keep_child_name(cname):
                # Keep named animated child (like *_Umbrella) as a separate child node
                children_out.append(build_anim_node(ci))
                return
            cm = mat4_mul(rel_mat, node_local_mat(cn))
            if "mesh" in cn:
                append_mesh_to_bucket(local_bucket, cn["mesh"], cm)
            for gc in cn.get("children", []):
                collect_into_local(gc, cm)

        if "mesh" in node:
            append_mesh_to_bucket(local_bucket, node["mesh"], mat4_identity())
        for ci in node.get("children", []):
            collect_into_local(ci, mat4_identity())

        pr_list = []
        for mi, (vp, vu, vi) in sorted(local_bucket.items()):
            for ch in pack_geometry_chunks(vp, vu, vi, mat_has_uv[mi]):
                pr_list.append([mi, ch["b"], ch["p"], ch["i"], ch["u"]])

        obj = {"n": name}
        if any(abs(v) > 1e-5 for v in t):
            obj["t"] = [round(v, 4) for v in t]
        if any(abs(r[k] - (1.0 if k == 3 else 0.0)) > 1e-5 for k in range(4)):
            obj["r"] = [round(v, 5) for v in r]
        if any(abs(v - 1.0) > 1e-5 for v in s):
            obj["s"] = [round(v, 4) for v in s]
        if pr_list:
            obj["pr"] = pr_list
        if children_out:
            obj["ch"] = children_out
        return obj

    def walk(node_idx, parent_mat):
        node = g["nodes"][node_idx]
        name = node.get("name", "")
        if is_anim_root(name):
            # Note: parent_mat for top-level anim roots in Blender glTF is identity; verify!
            an = build_anim_node(node_idx)
            # If parent_mat wasn't identity, wrap it? Let's check if parent_mat is non-identity.
            is_id = all(abs(parent_mat[i][j] - (1.0 if i == j else 0.0)) < 1e-4 for i in range(4) for j in range(4))
            if not is_id:
                # Flatten parent matrix into a wrapper group so animated local transform stays accurate
                an["pm"] = [round(parent_mat[i][j], 5) for j in range(4) for i in range(4)]
            anim_nodes_out.append(an)
            return
        world = mat4_mul(parent_mat, node_local_mat(node))
        if "mesh" in node:
            append_mesh_to_bucket(static_by_mat, node["mesh"], world)
        for ci in node.get("children", []):
            walk(ci, world)

    scene_idx = g.get("scene", 0)
    for root_idx in g["scenes"][scene_idx].get("nodes", []):
        walk(root_idx, mat4_identity())

    static_prims = []
    tot_tris = 0
    tot_verts = 0
    max_b64_decoded = 0
    for mi, (vp, vu, vi) in sorted(static_by_mat.items()):
        for ch in pack_geometry_chunks(vp, vu, vi, mat_has_uv[mi]):
            static_prims.append([mi, ch["b"], ch["p"], ch["i"], ch["u"]])
            tot_tris += ch["tc"]
            tot_verts += ch["vc"]
            for s in (ch["p"], ch["i"], ch["u"]):
                if s:
                    max_b64_decoded = max(max_b64_decoded, len(s) * 3 // 4)

    def count_anim(nodes):
        nonlocal tot_tris, tot_verts, max_b64_decoded
        dc = 0
        for n in nodes:
            for pr in n.get("pr", []):
                dc += 1
                idx_len = len(pr[3]) * 3 // 4
                pos_len = len(pr[2]) * 3 // 4
                tot_tris += idx_len // 6
                tot_verts += pos_len // 6
                for s in (pr[2], pr[3], pr[4]):
                    if s:
                        max_b64_decoded = max(max_b64_decoded, len(s) * 3 // 4)
            dc += count_anim(n.get("ch", []))
        return dc

    anim_dc = count_anim(anim_nodes_out)
    payload = {
        "m": mats_out,
        "st": static_prims,
        "an": anim_nodes_out,
    }
    js_str = "window.__registerCityModel(" + json.dumps(slug) + "," + json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + ");\n"
    out_js = os.path.join(CITIES_OUT, f"{slug}.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write(js_str)
    return slug, len(js_str), len(static_prims) + anim_dc, tot_tris, tot_verts, max_b64_decoded

def build_weather_js():
    with open(WEATHER_RAW, "r", encoding="utf-8") as f:
        raw = json.load(f)
    slugs = raw["cities"]
    items = raw["data"]
    first = items[0]
    hourly_times = first["hourly"]["time"]
    daily_dates = first["daily"]["time"]
    # Compact hourly times: start date + count (each step is +1h in Asia/Shanghai)
    cities_map = {}
    for slug, d in zip(slugs, items):
        h = d["hourly"]
        dy = d["daily"]
        cities_map[slug] = {
            # Hourly arrays (360 ints/rounded floats)
            "t": [round(v) if v is not None else 15 for v in h["temperature_2m"]],
            "a": [round(v) if v is not None else 15 for v in h["apparent_temperature"]],
            "hu": [round(v) if v is not None else 60 for v in h["relative_humidity_2m"]],
            "c": [int(v) if v is not None else 0 for v in h["weather_code"]],
            "w": [round(v) if v is not None else 8 for v in h["wind_speed_10m"]],
            "cl": [round(v) if v is not None else 20 for v in h["cloud_cover"]],
            "pp": [round(v) if v is not None else 0 for v in h["precipitation_probability"]],
            # Daily arrays (15 entries)
            "dmax": [round(v) if v is not None else 18 for v in dy["temperature_2m_max"]],
            "dmin": [round(v) if v is not None else 10 for v in dy["temperature_2m_min"]],
            "dc": [int(v) if v is not None else 0 for v in dy["weather_code"]],
            "sr": [s[-5:] for s in dy["sunrise"]],
            "ss": [s[-5:] for s in dy["sunset"]],
        }
    out_obj = {
        "startDate": daily_dates[0],
        "days": daily_dates,
        "hourlyStart": hourly_times[0],
        "hourlyCount": len(hourly_times),
        "cities": cities_map,
    }
    js = "window.__WEATHER_14D__=" + json.dumps(out_obj, separators=(",", ":"), ensure_ascii=False) + ";\n"
    with open(WEATHER_OUT, "w", encoding="utf-8") as f:
        f.write(js)
    return len(js)

def main():
    w_bytes = build_weather_js()
    print(f"Weather 14-day JS: {w_bytes/1024:.1f} KB")
    tot_js = 0
    max_b64 = 0
    for p in sorted(glob.glob(os.path.join(MODELS_DIR, "*.glb"))):
        slug, sz, dc, tris, verts, mb = convert_glb(p)
        tot_js += sz
        max_b64 = max(max_b64, mb)
        print(f"  {slug:12s} js={sz/1024:6.1f}KB  dc={dc:3d}  tris={tris:6d}  verts={verts:6d}  maxB64={mb/1024:4.1f}KB")
    tot_tex = sum(TEX_CACHE.values())
    print(f"\nSummary:")
    print(f"  22 city JS total (uncompressed): {tot_js/1024/1024:.2f} MiB")
    print(f"  Deduplicated WebP textures ({len(TEX_CACHE)} files): {tot_tex/1024:.1f} KB")
    print(f"  Max single Base64 decoded: {max_b64/1024:.1f} KB (limit: 100 KB)")
    # Test zip size of assets/
    test_zip = "/tmp/xhs_assets_test.zip"
    with zipfile.ZipFile(test_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for root, _, files in os.walk(os.path.join(PKG_DIR, "assets")):
            for fn in files:
                fp = os.path.join(root, fn)
                zf.write(fp, os.path.relpath(fp, PKG_DIR))
    print(f"  Compressed assets/ ZIP size: {os.path.getsize(test_zip)/1024/1024:.2f} MiB (limit: 10.00 MiB)")
    os.remove(test_zip)

if __name__ == "__main__":
    main()
