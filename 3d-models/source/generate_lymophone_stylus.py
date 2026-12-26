# -*- coding: utf-8 -*-
"""
LymoPhone Stylus Edition — 3D Printable Enclosure + Built-in Stylus Slot + Stylus
- School-printer-friendly (Zero supports, smooth Z=0 back + LYMO Wing Emblem)
- Fits ESP32-2432S028R / E32R28T (2.8" CYD), 40x20x5mm 1000mAh LiPo, Mini Speaker (P4)
- Integrated Right-Side Stylus Bay (Galaxy Note / S-Ultra style) + Sleek Horizontal-Print Stylus
"""

import os
import struct
import time
import numpy as np
from scipy.ndimage import distance_transform_edt, map_coordinates
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"C:\Users\justm1kaa\Desktop\LymoPhone_Case"
LOGO_PNG = r"C:\Users\justm1kaa\.gemini\antigravity\brain\02e4e422-fac3-4a53-be60-4a7893aa14d1\.user_uploaded\media_1796242135175_8b344023.png"
os.makedirs(OUT_DIR, exist_ok=True)

# ==============================================================================
# 1. DUAL SURFACE NETS MESHER (100% Watertight Closed Manifold)
# ==============================================================================
EDGE_PAIRS = [
    ((0, 0, 0), (1, 0, 0)), ((1, 0, 0), (1, 1, 0)), ((0, 1, 0), (1, 1, 0)), ((0, 0, 0), (0, 1, 0)),
    ((0, 0, 1), (1, 0, 1)), ((1, 0, 1), (1, 1, 1)), ((0, 1, 1), (1, 1, 1)), ((0, 0, 1), (0, 1, 1)),
    ((0, 0, 0), (0, 0, 1)), ((1, 0, 0), (1, 0, 1)), ((1, 1, 0), (1, 1, 1)), ((0, 1, 0), (0, 1, 1)),
]


def sdf_to_mesh(sdf, x_coords, y_coords, z_coords):
    sdf_p = np.pad(sdf, 1, mode='constant', constant_values=1.0)
    dx, dy, dz = float(x_coords[1] - x_coords[0]), float(y_coords[1] - y_coords[0]), float(z_coords[1] - z_coords[0])
    xp = np.concatenate([[x_coords[0] - dx], x_coords, [x_coords[-1] + dx]])
    yp = np.concatenate([[y_coords[0] - dy], y_coords, [y_coords[-1] + dy]])
    zp = np.concatenate([[z_coords[0] - dz], z_coords, [z_coords[-1] + dz]])

    sdf_p = np.where(sdf_p == 0.0, -1e-6, sdf_p)
    inside = sdf_p < 0.0

    c_sum = (
        inside[:-1, :-1, :-1].astype(np.int8) + inside[1:, :-1, :-1].astype(np.int8) +
        inside[1:,  1:, :-1].astype(np.int8) + inside[:-1, 1:, :-1].astype(np.int8) +
        inside[:-1, :-1,  1:].astype(np.int8) + inside[1:, :-1,  1:].astype(np.int8) +
        inside[1:,  1:,  1:].astype(np.int8) + inside[:-1, 1:,  1:].astype(np.int8)
    )
    active_mask = (c_sum > 0) & (c_sum < 8)
    act_ijk = np.argwhere(active_mask)
    n_verts = act_ijk.shape[0]

    cell_id = np.full(active_mask.shape, -1, dtype=np.int32)
    ix, iy, iz = act_ijk[:, 0], act_ijk[:, 1], act_ijk[:, 2]
    cell_id[ix, iy, iz] = np.arange(n_verts, dtype=np.int32)

    v_acc = np.zeros((n_verts, 3), dtype=np.float64)
    v_cnt = np.zeros((n_verts, 1), dtype=np.float64)

    for (ox0, oy0, oz0), (ox1, oy1, oz1) in EDGE_PAIRS:
        v0 = sdf_p[ix + ox0, iy + oy0, iz + oz0]
        v1 = sdf_p[ix + ox1, iy + oy1, iz + oz1]
        cross = (v0 < 0.0) != (v1 < 0.0)
        if not np.any(cross):
            continue
        denom = v1[cross] - v0[cross]
        t = np.clip(-v0[cross] / np.where(np.abs(denom) > 1e-12, denom, 1e-12), 0.0, 1.0)
        v_acc[cross, 0] += xp[ix[cross] + ox0] + t * ((ox1 - ox0) * dx)
        v_acc[cross, 1] += yp[iy[cross] + oy0] + t * ((oy1 - oy0) * dy)
        v_acc[cross, 2] += zp[iz[cross] + oz0] + t * ((oz1 - oz0) * dz)
        v_cnt[cross, 0] += 1.0

    verts = (v_acc / np.maximum(v_cnt, 1.0)).astype(np.float32)
    faces = []

    ex = inside[:-1, 1:-1, 1:-1] != inside[1:, 1:-1, 1:-1]
    ei, ej, ek = np.argwhere(ex).T
    ej += 1; ek += 1
    s0 = inside[ei, ej, ek]
    c0, c1, c2, c3 = cell_id[ei, ej-1, ek-1], cell_id[ei, ej, ek-1], cell_id[ei, ej, ek], cell_id[ei, ej-1, ek]
    faces.append(np.where(s0[:, None], np.stack([c0, c1, c2, c0, c2, c3], axis=1),
                          np.stack([c0, c2, c1, c0, c3, c2], axis=1)).reshape(-1, 3))

    ey = inside[1:-1, :-1, 1:-1] != inside[1:-1, 1:, 1:-1]
    ei, ej, ek = np.argwhere(ey).T
    ei += 1; ek += 1
    s0 = inside[ei, ej, ek]
    c0, c1, c2, c3 = cell_id[ei-1, ej, ek-1], cell_id[ei-1, ej, ek], cell_id[ei, ej, ek], cell_id[ei, ej, ek-1]
    faces.append(np.where(s0[:, None], np.stack([c0, c1, c2, c0, c2, c3], axis=1),
                          np.stack([c0, c2, c1, c0, c3, c2], axis=1)).reshape(-1, 3))

    ez = inside[1:-1, 1:-1, :-1] != inside[1:-1, 1:-1, 1:]
    ei, ej, ek = np.argwhere(ez).T
    ei += 1; ej += 1
    s0 = inside[ei, ej, ek]
    c0, c1, c2, c3 = cell_id[ei-1, ej-1, ek], cell_id[ei, ej-1, ek], cell_id[ei, ej, ek], cell_id[ei-1, ej, ek]
    faces.append(np.where(s0[:, None], np.stack([c0, c1, c2, c0, c2, c3], axis=1),
                          np.stack([c0, c2, c1, c0, c3, c2], axis=1)).reshape(-1, 3))

    return verts[np.concatenate(faces, axis=0)]


def verify_and_write_stl(filepath, triangles, header_text):
    quant = np.round(triangles.reshape(-1, 3) * 10000.0).astype(np.int64)
    _, inv = np.unique(quant, axis=0, return_inverse=True)
    faces = inv.reshape(-1, 3)
    non_deg = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 2] != faces[:, 0])
    triangles = triangles[non_deg]
    faces = faces[non_deg]

    dir_edges = np.vstack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    max_v = int(faces.max()) + 1
    fwd_s = np.sort(dir_edges[:, 0] * max_v + dir_edges[:, 1])
    rev_s = np.sort(dir_edges[:, 1] * max_v + dir_edges[:, 0])
    watertight = (len(fwd_s) == len(rev_s)) and np.array_equal(fwd_s, rev_s)

    v0, v1, v2 = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    cross = np.cross(v1 - v0, v2 - v0)
    norms = np.linalg.norm(cross, axis=1, keepdims=True)
    safe_norms = np.where(norms > 1e-12, norms, 1.0)
    normals = np.where(norms > 1e-12, cross / safe_norms, np.array([[0.0, 0.0, 1.0]], dtype=np.float32))
    vol_mm3 = float(np.sum(np.einsum('ij,ij->i', v0, cross)) / 6.0)

    if vol_mm3 < 0:
        triangles = triangles[:, [0, 2, 1], :]
        normals = -normals
        vol_mm3 = -vol_mm3

    ext = triangles.reshape(-1, 3).max(axis=0) - triangles.reshape(-1, 3).min(axis=0)
    hdr = header_text.encode('ascii', errors='ignore')[:80].ljust(80, b' ')
    n_tri = triangles.shape[0]
    stl_dtype = np.dtype([
        ('normal', '<f4', (3,)), ('v0', '<f4', (3,)), ('v1', '<f4', (3,)), ('v2', '<f4', (3,)), ('attr', '<u2')
    ])
    rec = np.zeros(n_tri, dtype=stl_dtype)
    rec['normal'] = normals
    rec['v0'], rec['v1'], rec['v2'] = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    with open(filepath, 'wb') as f:
        f.write(hdr)
        f.write(struct.pack('<I', n_tri))
        f.write(rec.tobytes())

    mb = os.path.getsize(filepath) / (1024 * 1024)
    print(f"[STL] {os.path.basename(filepath)}: {n_tri:,} tris ({mb:.1f} MB) | "
          f"Size: {ext[0]:.2f} x {ext[1]:.2f} x {ext[2]:.2f} mm | Watertight: {watertight}")
    return triangles, normals, ext, watertight


# ==============================================================================
# 2. SDF PRIMITIVES
# ==============================================================================
def sdf_rbox2d(X, Y, cx, cy, hx, hy, r):
    r = np.minimum(r, np.minimum(hx - 0.05, hy - 0.05))
    qx, qy = np.abs(X - cx) - (hx - r), np.abs(Y - cy) - (hy - r)
    return np.hypot(np.maximum(qx, 0.0), np.maximum(qy, 0.0)) + np.minimum(np.maximum(qx, qy), 0.0) - r


def sdf_extrude_z(d2d, Z, z0, z1):
    dz = np.maximum(z0 - Z, Z - z1)
    return np.hypot(np.maximum(d2d, 0.0), np.maximum(dz, 0.0)) + np.minimum(np.maximum(d2d, dz), 0.0)


def sdf_cyl_z(X, Y, Z, cx, cy, r, z0, z1):
    return sdf_extrude_z(np.hypot(X - cx, Y - cy) - r, Z, z0, z1)


def sdf_cyl_y(X, Y, Z, cx, cz, r, y0, y1):
    d2 = np.hypot(X - cx, Z - cz) - r
    dy = np.maximum(y0 - Y, Y - y1)
    return np.hypot(np.maximum(d2, 0.0), np.maximum(dy, 0.0)) + np.minimum(np.maximum(d2, dy), 0.0)


def sdf_box3d(X, Y, Z, cx, cy, cz, hx, hy, hz):
    dx, dy, dz = np.abs(X - cx) - hx, np.abs(Y - cy) - hy, np.abs(Z - cz) - hz
    return np.sqrt(np.maximum(dx, 0.0)**2 + np.maximum(dy, 0.0)**2 + np.maximum(dz, 0.0)**2) + np.minimum(np.maximum(dx, np.maximum(dy, dz)), 0.0)


def build_logo_2d_sdf(X2D, Y2D, logo_cx, logo_cy, logo_size_mm=29.0):
    im = Image.open(LOGO_PNG).convert("RGBA").resize((1024, 1024), Image.Resampling.LANCZOS)
    alpha = np.array(im)[:, :, 3]
    pad = 128
    mask = np.pad(alpha > 80, pad, mode='constant', constant_values=False)
    mm_per_px = logo_size_mm / 1024.0
    sdf_grid_mm = (distance_transform_edt(~mask) - distance_transform_edt(mask)).astype(np.float32) * mm_per_px
    col = ((X2D - logo_cx) / logo_size_mm + 0.5) * 1023.0 + pad
    row = ((logo_cy - Y2D) / logo_size_mm + 0.5) * 1023.0 + pad
    coords = np.stack([row.ravel(), col.ravel()], axis=0)
    return map_coordinates(sdf_grid_mm, coords, order=1, mode='nearest').reshape(X2D.shape)


# ==============================================================================
# 3. DIMENSIONS (Right-Side Stylus Bay: X in [-27.8, +34.4] -> Width 62.2 mm)
# ==============================================================================
X_MIN, X_MAX = -27.8, 34.4
OUTER_CX = (X_MIN + X_MAX) / 2.0  # +3.3 mm
OUTER_W = X_MAX - X_MIN           # 62.2 mm
OUTER_H = 91.6
OUTER_R = 6.5

PCB_W_CL = 50.8
PCB_H_CL = 86.8
M3_X = 21.0
M3_Y = 39.0

STY_X = 29.5
STY_Z = 6.6
STY_CHAN_R = 2.75  # 5.5 mm tunnel for 4.8 mm stylus!

RES = 0.28
OFF = 0.0713
t0 = time.time()

# ------------------------------------------------------------------------------
# A. FRONT SHELL (STYLUS EDITION — Mirrored in X so flipping 180 deg around Y mates 1:1 with Back Shell!)
# ------------------------------------------------------------------------------
print("Building LymoPhone_Front_Shell_Stylus...")
XF_MIN, XF_MAX = -X_MAX, -X_MIN  # [-34.4, +27.8] -> flips to [-27.8, +34.4] when rotated 180 deg around Y!
XF_CX = -OUTER_CX                 # -3.3 mm
xf = np.arange(XF_MIN - 0.9, XF_MAX + 0.91, RES, dtype=np.float32) + OFF
yf = np.arange(-OUTER_H / 2 - 0.9, OUTER_H / 2 + 0.91, RES, dtype=np.float32) + OFF
zf = np.arange(-0.5, 7.1, RES, dtype=np.float32) + OFF
XF, YF, ZF = np.meshgrid(xf, yf, zf, indexing='ij')

front_r2d = sdf_rbox2d(XF, YF, XF_CX, 0.0, OUTER_W / 2, OUTER_H / 2, OUTER_R)
bevel_shrink = np.clip(0.75 - ZF, 0.0, 0.75) * 0.85
sdf_front = sdf_extrude_z(front_r2d + bevel_shrink, ZF, 0.0, 5.8)

# Interlocking lip
lip_2d = sdf_rbox2d(XF, YF, XF_CX, 0.0, (OUTER_W - 3.0) / 2, (OUTER_H - 3.0) / 2, 4.8)
sdf_front = np.minimum(sdf_front, sdf_extrude_z(lip_2d, ZF, 5.5, 6.5))

# LCD cavity (centered at X=0 where PCB sits!)
lcd_cav_2d = sdf_rbox2d(XF, YF, 0.0, 0.0, PCB_W_CL / 2, PCB_H_CL / 2, 2.2)
sdf_front = np.maximum(sdf_front, -sdf_extrude_z(lcd_cav_2d, ZF, 1.8, 7.5))

for sx in (-M3_X, M3_X):
    for sy in (-M3_Y, M3_Y):
        sdf_front = np.minimum(sdf_front, sdf_cyl_z(XF, YF, ZF, sx, sy, 3.3, 1.6, 5.8))
        sdf_front = np.maximum(sdf_front, -sdf_cyl_z(XF, YF, ZF, sx, sy, 1.40, 2.0, 6.5))

# Chamfered 2.8" Screen Window (centered at X=0)
chamf = np.clip(1.4 - ZF, 0.0, 1.4)
win_2d = sdf_rbox2d(XF, YF, 0.0, 1.5, 45.2 / 2 + chamf, 60.2 / 2 + chamf, 2.5 + chamf * 0.5)
sdf_front = np.maximum(sdf_front, -sdf_extrude_z(win_2d, ZF, -0.5, 2.5))

# Earpiece slot (X=0, Y=37.5)
ear_2d = sdf_rbox2d(XF, YF, 0.0, 37.5, 7.0, 0.9, 0.85)
sdf_front = np.maximum(sdf_front, -sdf_extrude_z(ear_2d, ZF, -0.5, 0.75))

# Sleek decorative accent groove on front bezel above the stylus bay (flips to X=+28.6 when assembled!)
accent_2d = sdf_rbox2d(XF, YF, -28.6, 0.0, 0.65, 28.0, 0.6)
sdf_front = np.maximum(sdf_front, -sdf_extrude_z(accent_2d, ZF, -0.5, 0.50))

usb_notch = sdf_box3d(XF, YF, ZF, 0.0, -OUTER_H / 2, 5.8, 14.0, 4.5, 1.5)
sdf_front = np.maximum(sdf_front, -usb_notch)

front_stl = os.path.join(OUT_DIR, "LymoPhone_Front_Shell_Stylus.stl")
f_tris, f_norms, _, _ = verify_and_write_stl(
    front_stl, sdf_to_mesh(sdf_front, xf, yf, zf), "LymoPhone Front Shell Stylus Edition"
)
del XF, YF, ZF, sdf_front

# ------------------------------------------------------------------------------
# B. BACK SHELL (STYLUS EDITION — SMOOTH SCHOOL PRINT + LYMO WING + STYLUS TUNNEL)
# ------------------------------------------------------------------------------
print("Building LymoPhone_Back_Shell_Easy_Stylus...")
xb = np.arange(X_MIN - 0.9, X_MAX + 0.91, RES, dtype=np.float32) + OFF
yb = np.arange(-OUTER_H / 2 - 0.9, OUTER_H / 2 + 0.91, RES, dtype=np.float32) + OFF
zb = np.arange(-0.5, 13.1, RES, dtype=np.float32) + OFF
XB, YB, ZB = np.meshgrid(xb, yb, zb, indexing='ij')

back_r2d = sdf_rbox2d(XB, YB, OUTER_CX, 0.0, OUTER_W / 2, OUTER_H / 2, OUTER_R)
back_bevel = np.clip(0.9 - ZB, 0.0, 0.9) * 0.9
sdf_back = sdf_extrude_z(back_r2d + back_bevel, ZB, 0.0, 12.6)

rim_rec_2d = sdf_rbox2d(XB, YB, OUTER_CX, 0.0, (OUTER_W - 2.5) / 2, (OUTER_H - 2.5) / 2, 5.0)
sdf_back = np.maximum(sdf_back, -sdf_extrude_z(rim_rec_2d, ZB, 11.7, 13.0))

# PCB Pocket centered at X=0
pcb_2d = sdf_rbox2d(XB, YB, 0.0, 0.0, PCB_W_CL / 2, PCB_H_CL / 2, 1.8)
sdf_back = np.maximum(sdf_back, -sdf_extrude_z(pcb_2d, ZB, 11.0, 13.0))

comp_2d = sdf_rbox2d(XB, YB, 0.0, 0.0, 48.0 / 2, 84.0 / 2, 3.0)
sdf_back = np.maximum(sdf_back, -sdf_extrude_z(comp_2d, ZB, 6.2, 11.2))

# Battery Bay: 45 x 45 x 6.5 mm (fits 40x20x5mm 1000mAh LiPo + tape + wires)
bat_2d = sdf_rbox2d(XB, YB, 0.0, 13.5, 45.0 / 2, 45.0 / 2, 3.0)
sdf_back = np.maximum(sdf_back, -sdf_extrude_z(bat_2d, ZB, 2.0, 8.5))

# Speaker Chamber: 34 x 22 x 6.5 mm
spk_2d = sdf_rbox2d(XB, YB, 0.0, -23.0, 34.0 / 2, 22.0 / 2, 3.5)
sdf_back = np.maximum(sdf_back, -sdf_extrude_z(spk_2d, ZB, 2.0, 8.5))

wire_ch = sdf_box3d(XB, YB, ZB, 0.0, -10.5, 5.0, 6.0, 5.0, 3.0)
sdf_back = np.maximum(sdf_back, -wire_ch)

spk_ring_2d = np.abs(np.hypot(XB, YB + 23.0) - 11.1) - 1.1
sdf_back = np.minimum(sdf_back, sdf_extrude_z(spk_ring_2d, ZB, 2.0, 3.1))

for sx in (-M3_X, M3_X):
    for sy in (-M3_Y, M3_Y):
        sdf_back = np.minimum(sdf_back, sdf_cyl_z(XB, YB, ZB, sx, sy, 3.7, 1.8, 11.0))

for sx in (-M3_X, M3_X):
    for sy in (-M3_Y, M3_Y):
        sdf_back = np.maximum(sdf_back, -sdf_cyl_z(XB, YB, ZB, sx, sy, 1.70, -0.5, 12.0))
        sdf_back = np.maximum(sdf_back, -sdf_cyl_z(XB, YB, ZB, sx, sy, 3.10, -0.5, 2.4))

for slot_i in range(-3, 4):
    sy_slot = -23.0 + slot_i * 2.8
    slot_w = 18.0 if abs(slot_i) <= 1 else (15.0 if abs(slot_i) == 2 else 11.0)
    g_2d = sdf_rbox2d(XB, YB, 0.0, sy_slot, slot_w / 2, 0.80, 0.75)
    sdf_back = np.maximum(sdf_back, -sdf_extrude_z(g_2d, ZB, -0.5, 2.6))

usb_box = sdf_box3d(XB, YB, ZB, 0.0, -OUTER_H / 2, 10.0, 13.0, 5.0, 2.8)
sdf_back = np.maximum(sdf_back, -usb_box)

sd_top_box = sdf_box3d(XB, YB, ZB, 0.0, OUTER_H / 2, 9.8, 8.5, 5.0, 1.7)
sdf_back = np.maximum(sdf_back, -sd_top_box)

pwr_sw_box = sdf_box3d(XB, YB, ZB, X_MIN, 12.0, 6.0, 4.5, 5.25, 2.0)
sdf_back = np.maximum(sdf_back, -pwr_sw_box)

# BUILT-IN STYLUS TUNNEL (X = +29.5 mm, Z = 6.6 mm, Y = -47.0 to +34.0 mm)
sty_tunnel = sdf_cyl_y(XB, YB, ZB, STY_X, STY_Z, STY_CHAN_R, -48.0, 34.0)
sdf_back = np.maximum(sdf_back, -sty_tunnel)

# Bottom-right fingernail pull-out recess at Y = -45.8 mm so stylus cap pops out cleanly!
pull_notch = sdf_cyl_z(XB, YB, ZB, STY_X + 1.5, -OUTER_H / 2 + 1.0, 3.8, -0.5, 8.5)
sdf_back = np.maximum(sdf_back, -pull_notch)

# Smooth Back + Crisp LYMO Wing Emblem (centered at X=0 to align with speaker grille!)
X2, Y2 = np.meshgrid(xb, yb, indexing='ij')
XE2 = -X2
logo_2d = build_logo_2d_sdf(XE2, Y2, logo_cx=0.0, logo_cy=13.5, logo_size_mm=29.0)
moat_2d = np.maximum(-logo_2d + 0.05, logo_2d - 1.55)
sdf_moat_3d = sdf_extrude_z(moat_2d[:, :, None], ZB, -0.5, 0.45)
sdf_back = np.maximum(sdf_back, -sdf_moat_3d)
del sdf_moat_3d

back_stl = os.path.join(OUT_DIR, "LymoPhone_Back_Shell_Easy_Stylus.stl")
b_tris, b_norms, _, _ = verify_and_write_stl(
    back_stl, sdf_to_mesh(sdf_back, xb, yb, zb), "LymoPhone Back Shell Stylus Edition"
)
del XB, YB, ZB, sdf_back

# ------------------------------------------------------------------------------
# C. SLEEK BLACK 3D-PRINTABLE STYLUS (LymoPhone_Stylus.stl)
# Printed horizontally flat on Z=0 for maximum layer strength & crisp tip!
# ------------------------------------------------------------------------------
print("Building LymoPhone_Stylus...")
RES_S = 0.14  # Super crisp 0.14mm resolution for smooth tapered nib & grip rings!
xs = np.arange(-3.6, 3.61, RES_S, dtype=np.float32) + 0.031
ys = np.arange(-4.0, 80.5, RES_S, dtype=np.float32) + 0.031
zs = np.arange(-0.5, 5.4, RES_S, dtype=np.float32) + 0.031
XS, YS, ZS = np.meshgrid(xs, ys, zs, indexing='ij')

# Barrel profile along Y:
# Y in [-2.4..0.0]: Ergonomic Pull-Cap (R=2.68 mm)
# Y in [0.0..1.8]: Deep Fingernail Pull-Groove (carved down to R=1.95 mm -> 0.73 mm fingernail catch!)
# Y in [1.8..63]: Main Barrel (R=2.40 mm = 4.8 mm diam)
# Y in [63..77]: Smooth taper from 2.40 mm down to 0.90 mm nib
# Y in [77..78.5]: Rounded dome tip R=0.90 mm
taper_t = np.clip((YS - 63.0) / 14.0, 0.0, 1.0)
rad_y = 2.40 * (1.0 - taper_t) + 0.90 * taper_t

# Ergonomic Pull-Cap at Y in [-2.4..0.0] + Deep Fingernail Hook Groove at Y in [0.0..1.9]
in_cap = (YS < 0.0)
in_hook_groove = (YS >= 0.0) & (YS <= 1.9)
rad_y = np.where(in_cap, 2.68, rad_y)
# Smooth bevel on outer edge of cap (Y < -1.8)
cap_bevel = np.clip((-1.8 - YS) / 0.6, 0.0, 1.0) * 0.45
rad_y = np.where(in_cap, rad_y - cap_bevel, rad_y)
# Deep fingernail hook groove + secondary tactile notch at Y=2.8
rad_y = np.where(in_hook_groove, 1.92, rad_y)
tail_notch = np.clip(0.45 - np.abs(YS - 3.1), 0.0, 0.45) * 0.65

# 4 subtle grip grooves at Y = 48, 52, 56, 60 mm (0.28 mm deep)
grip_d = np.minimum(
    np.minimum(np.abs(YS - 48.0), np.abs(YS - 52.0)),
    np.minimum(np.abs(YS - 56.0), np.abs(YS - 60.0))
)
grip_carve = np.clip(0.55 - grip_d, 0.0, 0.55) * 0.50
rad_eff = rad_y - grip_carve - tail_notch

# Cylindrical distance centered at (X=0, Z=2.30)
d_cyl = np.hypot(XS, ZS - 2.30) - rad_eff
# Cap ends: flat rounded cap at Y=-2.4, hemisphere dome at Y=77.8
dy_ends = np.maximum(-2.4 - YS, YS - 77.8)
sdf_sty = np.hypot(np.maximum(d_cyl, 0.0), np.maximum(dy_ends, 0.0)) + np.minimum(np.maximum(d_cyl, dy_ends), 0.0)
# Spherical dome at tip Y=77.8
tip_sphere = np.sqrt(XS**2 + (YS - 77.8)**2 + (ZS - 2.30)**2) - 0.90
sdf_sty = np.where(YS > 77.8, tip_sphere, sdf_sty)
# Flat bed-contact bottom at Z >= 0.0 (creates crisp flat side along barrel so it NEVER rolls or fails on bed!)
sdf_sty = np.maximum(sdf_sty, -ZS)

sty_stl = os.path.join(OUT_DIR, "LymoPhone_Stylus.stl")
s_tris, s_norms, _, _ = verify_and_write_stl(
    sty_stl, sdf_to_mesh(sdf_sty, xs, ys, zs), "LymoPhone Precision Resistive Stylus"
)
del XS, YS, ZS, sdf_sty

# ==============================================================================
# 4. STUDIO 3D RENDER OF STYLUS EDITION
# ==============================================================================
print("Rendering Stylus Edition 4-panel preview...")


def rotate_pts(pts, rx_deg, ry_deg, rz_deg):
    rx, ry, rz = np.radians([rx_deg, ry_deg, rz_deg])
    cx, sx = np.cos(rx), np.sin(rx)
    cy, sy = np.cos(ry), np.sin(ry)
    cz, sz = np.cos(rz), np.sin(rz)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=np.float32)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float32)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=np.float32)
    M = Rx @ Ry @ Rz
    return pts @ M.T, M


def make_fine_box_mesh(cx, cy, cz, wx, wy, wz, step=2.5):
    nx = max(2, int(np.ceil(wx / step)))
    ny = max(2, int(np.ceil(wy / step)))
    nz = max(2, int(np.ceil(wz / step)))
    xs = np.linspace(cx - wx / 2, cx + wx / 2, nx + 1, dtype=np.float32)
    ys = np.linspace(cy - wy / 2, cy + wy / 2, ny + 1, dtype=np.float32)
    zs = np.linspace(cz - wz / 2, cz + wz / 2, nz + 1, dtype=np.float32)
    tris = []

    def add_grid(U, V, W_const, axis, flip):
        u0, u1 = U[:-1], U[1:]
        v0, v1 = V[:-1], V[1:]
        uu0, vv0 = np.meshgrid(u0, v0, indexing='ij')
        uu1, vv1 = np.meshgrid(u1, v1, indexing='ij')
        ww = np.full_like(uu0, W_const)

        def pt(u, v, w):
            if axis == 'z':
                return np.stack([u, v, w], axis=-1)
            elif axis == 'y':
                return np.stack([u, w, v], axis=-1)
            return np.stack([w, u, v], axis=-1)

        p00, p10 = pt(uu0, vv0, ww).reshape(-1, 3), pt(uu1, vv0, ww).reshape(-1, 3)
        p11, p01 = pt(uu1, vv1, ww).reshape(-1, 3), pt(uu0, vv1, ww).reshape(-1, 3)
        if not flip:
            tris.extend([np.stack([p00, p10, p11], axis=1), np.stack([p00, p11, p01], axis=1)])
        else:
            tris.extend([np.stack([p00, p11, p10], axis=1), np.stack([p00, p01, p11], axis=1)])

    add_grid(xs, ys, cz + wz / 2, 'z', False)
    add_grid(xs, ys, cz - wz / 2, 'z', True)
    add_grid(xs, zs, cy + wy / 2, 'y', True)
    add_grid(xs, zs, cy - wy / 2, 'y', False)
    add_grid(ys, zs, cx + wx / 2, 'x', False)
    add_grid(ys, zs, cx - wx / 2, 'x', True)
    T = np.concatenate(tris, axis=0)
    cr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nm = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-9)
    return T, nm


def render_mesh_panel(panel_w, panel_h, mesh_items, rx, ry, rz, scale=4.3, bg_top=(17, 24, 39), bg_bot=(10, 15, 28)):
    ss = 2
    W, H = panel_w * ss, panel_h * ss
    t_grad = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    bg = np.zeros((H, W, 3), dtype=np.uint8)
    for c in range(3):
        bg[:, :, c] = (bg_top[c] * (1 - t_grad) + bg_bot[c] * t_grad).astype(np.uint8)
    img = Image.fromarray(bg)
    draw = ImageDraw.Draw(img)

    all_v, all_c, all_z = [], [], []
    light1 = np.array([-0.42, 0.52, 0.74], dtype=np.float32)
    light1 /= np.linalg.norm(light1)
    light2 = np.array([0.55, -0.35, 0.75], dtype=np.float32)
    light2 /= np.linalg.norm(light2)
    half_v = light1 + np.array([0.0, 0.0, 1.0], dtype=np.float32)
    half_v /= np.linalg.norm(half_v)

    for tris, norms, base_rgb, off in mesh_items:
        t_sh = tris + np.array(off, dtype=np.float32)[None, None, :]
        v_rot, M = rotate_pts(t_sh.reshape(-1, 3), rx, ry, rz)
        v_rot = v_rot.reshape(-1, 3, 3)
        n_rot = norms @ M.T

        vis = n_rot[:, 2] > -0.02
        v_rot, n_rot = v_rot[vis], n_rot[vis]

        diff1 = np.clip(n_rot @ light1, 0.0, 1.0)
        diff2 = np.clip(n_rot @ light2, 0.0, 1.0)
        spec = np.clip(n_rot @ half_v, 0.0, 1.0) ** 24
        shade = 0.30 + 0.58 * diff1 + 0.22 * diff2

        base = np.array(base_rgb, dtype=np.float32)[None, :]
        cols = np.clip(base * shade[:, None] + 80.0 * spec[:, None], 0, 255).astype(np.uint8)
        all_v.append(v_rot)
        all_c.append(cols)
        all_z.append(v_rot[:, :, 2].mean(axis=1))

    V = np.concatenate(all_v, axis=0)
    C = np.concatenate(all_c, axis=0)
    Z = np.concatenate(all_z, axis=0)

    order = np.argsort(Z)
    V, C = V[order], C[order]
    persp = 1.0 / np.clip(1.0 - V[:, :, 2] / 460.0, 0.68, 1.45)
    px = (W * 0.5 + V[:, :, 0] * scale * ss * persp).astype(np.int32)
    py = (H * 0.53 - V[:, :, 1] * scale * ss * persp).astype(np.int32)

    for i in range(V.shape[0]):
        draw.polygon([(px[i, 0], py[i, 0]), (px[i, 1], py[i, 1]), (px[i, 2], py[i, 2])],
                     fill=(int(C[i, 0]), int(C[i, 1]), int(C[i, 2])))
    return img.resize((panel_w, panel_h), Image.Resampling.LANCZOS)


# Rotate Front Shell 180 deg around Y-axis (X -> -X, Z -> 18.4 - Z) — exact physical flip!
front_assembled_tris = f_tris.copy()
front_assembled_tris[:, :, 0] = -front_assembled_tris[:, :, 0]
front_assembled_tris[:, :, 2] = 18.4 - front_assembled_tris[:, :, 2]
fa_cr = np.cross(front_assembled_tris[:, 1] - front_assembled_tris[:, 0],
                 front_assembled_tris[:, 2] - front_assembled_tris[:, 0])
front_assembled_norms = fa_cr / np.maximum(np.linalg.norm(fa_cr, axis=1, keepdims=True), 1e-9)

pcb_t, pcb_n = make_fine_box_mesh(0.0, 0.0, 11.8, 50.0, 86.0, 1.6)
lcd_t, lcd_n = make_fine_box_mesh(0.0, 1.5, 14.8, 44.5, 59.5, 2.0)
bat_t, bat_n = make_fine_box_mesh(0.0, 13.5, 4.6, 20.0, 40.0, 5.0)  # Exact 40x20x5mm battery!
spk_t, spk_n = make_fine_box_mesh(0.0, -23.0, 4.2, 20.0, 14.0, 3.8)

# Stylus partially pulled out at bottom-right!
p1 = render_mesh_panel(860, 500, [
    (b_tris, b_norms, (71, 85, 105), (-3.3, 0, -9.0)),
    (s_tris, s_norms, (30, 34, 44), (STY_X - 3.3, -60.0, STY_Z - 2.3 - 9.0)),
    (pcb_t, pcb_n, (234, 179, 8), (-3.3, 0, -9.0)),
    (lcd_t, lcd_n, (14, 165, 233), (-3.3, 0, -9.0)),
    (front_assembled_tris, front_assembled_norms, (52, 65, 85), (-3.3, 0, -9.0)),
], rx=-20, ry=28, rz=-8, scale=4.1)

# Panel 2: Back Shell + Stylus sticking out slightly from bottom-right bay!
p2 = render_mesh_panel(860, 500, [
    (b_tris, b_norms, (78, 94, 118), (-3.3, 0, -6.0)),
    (s_tris, s_norms, (26, 30, 38), (STY_X - 3.3, -55.0, STY_Z - 2.3 - 6.0)),
], rx=-18, ry=156, rz=6, scale=4.1)

# Panel 3: Inside Back Shell (40x20x5mm Green Battery + Orange Speaker + Stylus Tunnel)
p3 = render_mesh_panel(860, 500, [
    (b_tris, b_norms, (78, 94, 118), (-3.3, 0, -5.0)),
    (bat_t, bat_n, (34, 197, 94), (-3.3, 0, -5.0)),
    (spk_t, spk_n, (249, 115, 22), (-3.3, 0, -5.0)),
    (s_tris, s_norms, (26, 30, 38), (STY_X - 3.3, -45.5, STY_Z - 2.3 - 5.0)),
], rx=-22, ry=-24, rz=10, scale=4.1)

# Panel 4: Close-Up of Stylus Pull-Cap (with fingernail hook groove) & Full Stylus!
p4 = render_mesh_panel(860, 500, [
    (s_tris, s_norms, (52, 58, 74), (0.0, -34.0, -2.3)),
], rx=-32, ry=42, rz=50, scale=5.8)

canvas = Image.new("RGB", (1800, 1160), (9, 13, 24))
cdraw = ImageDraw.Draw(canvas)
try:
    f_title = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 28)
    f_sub = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 18)
    f_lbl = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 19)
    f_tag = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 15)
except Exception:
    f_title = f_sub = f_lbl = f_tag = ImageFont.load_default()

cdraw.text((40, 22), "LYMOPHONE STYLUS EDITION  •  GALAXY NOTE STYLE", fill=(248, 250, 252), font=f_title)
cdraw.text((40, 58), "62.2 x 91.6 x 18.4 mm  |  Built-in Side Stylus Bay + Precision Black Stylus  |  40x20x5mm 1000mAh + Speaker  |  School-Printer Ready",
           fill=(148, 163, 184), font=f_sub)

panels = [
    (40,  100, p1, "1. FRONT + STYLUS BAY", "Sleek right accent bezel + bottom-right stylus pull-out"),
    (900, 100, p2, "2. SMOOTH BACK + LYMO WING + STYLUS", "Zero supports, crisp LYMO badge & 7-slot speaker grille"),
    (40,  630, p3, "3. INTERNAL: 40x20x5mm LIPO + SPEAKER + BAY", "Green: 1000mAh | Orange: Speaker | Right: Stylus tunnel"),
    (900, 630, p4, "4. BLACK PRECISION STYLUS (80mm)", "Flat-bottom horizontal print + grip rings + R0.9mm nib"),
]

for x0, y0, pim, title_s, sub_s in panels:
    canvas.paste(pim, (x0, y0))
    cdraw.rounded_rectangle([x0, y0, x0 + 860, y0 + 500], radius=14, outline=(51, 65, 85), width=2)
    cdraw.rectangle([x0 + 14, y0 + 12, x0 + 700, y0 + 64], fill=(15, 23, 42))
    cdraw.text((x0 + 22, y0 + 14), title_s, fill=(56, 189, 248), font=f_lbl)
    cdraw.text((x0 + 22, y0 + 39), sub_s, fill=(203, 213, 225), font=f_tag)

prev_path = os.path.join(OUT_DIR, "LymoPhone_Stylus_Preview.png")
canvas.save(prev_path, "PNG")
print(f"[STYLUS EDITION] Done in {time.time() - t0:.2f}s -> {prev_path}")
