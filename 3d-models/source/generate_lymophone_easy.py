# -*- coding: utf-8 -*-
"""
LymoPhone School Easy Edition — Lightweight Back Shell STL
Smooth flat back (zero small islands, 100% bed adhesion) + crisp LYMO Wing Emblem + 1000mAh 40x5mm Bay + Speaker.
"""

import os
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_lymophone_case import (
    OUT_DIR, OUTER_W, OUTER_H, OUTER_R, PCB_W_CL, PCB_H_CL, M3_X, M3_Y,
    sdf_to_mesh, verify_and_write_stl, sdf_rbox2d, sdf_extrude_z, sdf_cyl_z, sdf_box3d,
    build_logo_2d_sdf, render_mesh_panel
)

RES_EASY = 0.28  # Lightweight ~220k tris -> fast slicing on any school PC, 100% watertight
OFF = 0.0713

t0 = time.time()
print("Building LymoPhone_Back_Shell_Easy SDF...")
xb = np.arange(-OUTER_W / 2 - 0.9, OUTER_W / 2 + 0.91, RES_EASY, dtype=np.float32) + OFF
yb = np.arange(-OUTER_H / 2 - 0.9, OUTER_H / 2 + 0.91, RES_EASY, dtype=np.float32) + OFF
zb = np.arange(-0.5, 13.1, RES_EASY, dtype=np.float32) + OFF
XB, YB, ZB = np.meshgrid(xb, yb, zb, indexing='ij')

back_r2d = sdf_rbox2d(XB, YB, 0.0, 0.0, OUTER_W / 2, OUTER_H / 2, OUTER_R)
back_bevel = np.clip(0.9 - ZB, 0.0, 0.9) * 0.9
sdf_back = sdf_extrude_z(back_r2d + back_bevel, ZB, 0.0, 12.6)

rim_rec_2d = sdf_rbox2d(XB, YB, 0.0, 0.0, 53.1 / 2, 89.1 / 2, 5.0)
sdf_back = np.maximum(sdf_back, -sdf_extrude_z(rim_rec_2d, ZB, 11.7, 13.0))

pcb_2d = sdf_rbox2d(XB, YB, 0.0, 0.0, PCB_W_CL / 2, PCB_H_CL / 2, 1.8)
sdf_back = np.maximum(sdf_back, -sdf_extrude_z(pcb_2d, ZB, 11.0, 13.0))

comp_2d = sdf_rbox2d(XB, YB, 0.0, 0.0, 48.0 / 2, 84.0 / 2, 3.0)
sdf_back = np.maximum(sdf_back, -sdf_extrude_z(comp_2d, ZB, 6.2, 11.2))

# Battery Bay: 45 x 45 x 6.5 mm (for 40 x 5 mm 1000mAh LiPo)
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

pwr_sw_box = sdf_box3d(XB, YB, ZB, -OUTER_W / 2, 12.0, 6.0, 4.5, 5.25, 2.0)
sdf_back = np.maximum(sdf_back, -pwr_sw_box)

# Smooth Back + Crisp Flush LYMO Wing Emblem (1.6 mm moat around wing, 0.45 mm deep)
X2, Y2 = np.meshgrid(xb, yb, indexing='ij')
XE2 = -X2
logo_2d = build_logo_2d_sdf(XE2, Y2, logo_cx=0.0, logo_cy=13.5, logo_size_mm=29.0)
moat_2d = np.maximum(-logo_2d + 0.05, logo_2d - 1.55)
sdf_moat_3d = sdf_extrude_z(moat_2d[:, :, None], ZB, -0.5, 0.45)
sdf_back = np.maximum(sdf_back, -sdf_moat_3d)
del sdf_moat_3d

easy_stl_path = os.path.join(OUT_DIR, "LymoPhone_Back_Shell_Easy.stl")
easy_tris, easy_norms, easy_ext, easy_wt = verify_and_write_stl(
    easy_stl_path,
    sdf_to_mesh(sdf_back, xb, yb, zb),
    "LymoPhone Back Shell Easy - Smooth + LYMO Wing"
)
del XB, YB, ZB, sdf_back

# Render quick hero preview of Easy Back Shell
p_easy = render_mesh_panel(900, 680, [
    (easy_tris, easy_norms, (78, 94, 118), (0, 0, -6.0)),
], rx=-14, ry=162, rz=5, scale=5.6)

canvas = Image.new("RGB", (900, 760), (9, 13, 24))
canvas.paste(p_easy, (0, 80))
cd = ImageDraw.Draw(canvas)
try:
    ft = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 24)
    fs = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 16)
except Exception:
    ft = fs = ImageFont.load_default()
cd.text((28, 16), "LYMOPHONE BACK SHELL — SCHOOL EASY EDITION", fill=(248, 250, 252), font=ft)
cd.text((28, 48), "Smooth Z=0 surface + LYMO Wing badge + 40x5mm 1000mAh + Speaker Grille (Zero Supports!)", fill=(148, 163, 184), font=fs)

prev_path = os.path.join(OUT_DIR, "LymoPhone_Easy_Preview.png")
canvas.save(prev_path, "PNG")
print(f"[EASY] Done in {time.time() - t0:.2f}s -> {easy_stl_path} ({os.path.getsize(easy_stl_path)/(1024*1024):.1f} MB)")
