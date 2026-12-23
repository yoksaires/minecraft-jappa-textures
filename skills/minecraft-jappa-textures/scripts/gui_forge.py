#!/usr/bin/env python3
"""
gui_forge.py — Declarative 256x256 Minecraft Container GUI Atlas & Mockup Generator (Jappa Style).

Builds pixel-accurate Minecraft Java (Fabric / NeoForge AbstractContainerScreen) GUI container
textures from a JSON specification:
- Standard 176x166 container window at (0, 0) inside a 256x256 PNG atlas
- Exact vanilla player inventory slot grid: 3x9 at (8, 84) and hotbar 1x9 at (8, 142)
- Custom machine slots (normal, tech, boss_copper, boss_gold) keyed by exact Java Slot(x, y)
- Modular animated widgets automatically packed into atlas column x >= 176:
  * Vertical RF/FE energy bar fills
  * Smooth Jappa layered fluid tank fills (zero checkerboard dithering) + glass tick overlays
  * Horizontal directional progress arrows
  * 14x14 thermal/electric burn indicators & 3x3 status LEDs
- Exports:
  1. <name>_atlas.png          (256x256 drop-in game texture)
  2. <name>_active_preview.png (176x166 live running state preview)
  3. <name>_qa_board.png       (side-by-side 3x active screen + 2x full 256x256 atlas QA board)
  4. <name>_coordinates.json   (exact Java Slot & blit UV coordinates)
"""

import argparse
import json
import os
from PIL import Image, ImageDraw

THEMES = {
    "industrial_steel": {
        "outline": (31, 33, 44, 255),
        "hi_edge": (222, 232, 245, 255),
        "panel_top": (132, 143, 163, 255),
        "panel_top2": (121, 132, 152, 255),
        "panel_sh": (78, 87, 106, 255),
        "inv_hi": (235, 240, 247, 255),
        "inv_base": (184, 191, 202, 255),
        "inv_sh": (98, 106, 122, 255),
        "well_bg": (46, 48, 61, 255),
        "well_bg2": (41, 43, 55, 255),
        "well_dark": (27, 28, 37, 255),
        "well_lip": (102, 109, 126, 255),
        "slot_bg": (126, 133, 146, 255),
        "slot_dark": (50, 54, 66, 255),
        "slot_hi": (238, 243, 250, 255),
        "tslot_bg": (58, 62, 77, 255),
        "tslot_dark": (24, 25, 34, 255),
        "tslot_hi": (118, 128, 148, 255),
        "ghost": (78, 84, 104, 255),
    },
    "deepslate_copper": {
        "outline": (24, 23, 31, 255),
        "hi_edge": (146, 150, 166, 255),
        "panel_top": (82, 85, 99, 255),
        "panel_top2": (73, 76, 90, 255),
        "panel_sh": (48, 49, 61, 255),
        "inv_hi": (228, 224, 218, 255),
        "inv_base": (172, 169, 166, 255),
        "inv_sh": (92, 89, 88, 255),
        "well_bg": (35, 36, 46, 255),
        "well_bg2": (30, 31, 40, 255),
        "well_dark": (20, 20, 28, 255),
        "well_lip": (88, 92, 108, 255),
        "slot_bg": (122, 120, 118, 255),
        "slot_dark": (48, 46, 47, 255),
        "slot_hi": (232, 229, 224, 255),
        "tslot_bg": (49, 51, 64, 255),
        "tslot_dark": (19, 20, 27, 255),
        "tslot_hi": (104, 109, 126, 255),
        "ghost": (70, 74, 90, 255),
    },
    "vanilla_stone": {
        "outline": (36, 36, 40, 255),
        "hi_edge": (246, 246, 246, 255),
        "panel_top": (198, 198, 198, 255),
        "panel_top2": (188, 188, 188, 255),
        "panel_sh": (85, 85, 88, 255),
        "inv_hi": (246, 246, 246, 255),
        "inv_base": (198, 198, 198, 255),
        "inv_sh": (85, 85, 88, 255),
        "well_bg": (139, 139, 139, 255),
        "well_bg2": (130, 130, 130, 255),
        "well_dark": (55, 55, 55, 255),
        "well_lip": (242, 242, 242, 255),
        "slot_bg": (139, 139, 139, 255),
        "slot_dark": (55, 55, 55, 255),
        "slot_hi": (246, 246, 246, 255),
        "tslot_bg": (122, 122, 124, 255),
        "tslot_dark": (50, 50, 52, 255),
        "tslot_hi": (236, 236, 236, 255),
        "ghost": (96, 96, 100, 255),
    },
}

METALS = {
    "copper": [
        (71, 34, 30, 255),
        (117, 57, 45, 255),
        (158, 83, 59, 255),
        (196, 110, 75, 255),
        (224, 138, 94, 255),
        (242, 172, 126, 255),
    ],
    "gold": [
        (56, 33, 29, 255),
        (98, 59, 41, 255),
        (142, 91, 52, 255),
        (189, 131, 68, 255),
        (225, 177, 95, 255),
        (248, 224, 146, 255),
    ],
}

ENERGY_RAMPS = {
    "redstone_flux": [
        (64, 20, 35, 255),
        (124, 28, 48, 255),
        (182, 46, 58, 255),
        (226, 86, 68, 255),
        (242, 152, 84, 255),
        (248, 224, 146, 255),
    ],
    "ender_cyan": [
        (20, 44, 58, 255),
        (29, 78, 92, 255),
        (44, 122, 132, 255),
        (78, 172, 168, 255),
        (134, 218, 202, 255),
        (204, 246, 232, 255),
    ],
    "amethyst_purple": [
        (42, 22, 64, 255),
        (78, 38, 112, 255),
        (118, 62, 162, 255),
        (162, 98, 204, 255),
        (204, 148, 234, 255),
        (238, 206, 250, 255),
    ],
}

FLUID_RAMPS = {
    "bio_resin": [
        (38, 78, 56, 255),
        (64, 118, 78, 255),
        (98, 158, 98, 255),
        (147, 198, 128, 255),
        (196, 232, 168, 255),
    ],
    "coolant": [
        (24, 58, 82, 255),
        (38, 94, 128, 255),
        (58, 138, 172, 255),
        (104, 188, 214, 255),
        (174, 232, 246, 255),
    ],
    "lava": [
        (112, 28, 32, 255),
        (168, 52, 38, 255),
        (216, 96, 44, 255),
        (242, 158, 66, 255),
        (250, 224, 128, 255),
    ],
}


def draw_bevel_box(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, bg, tl, br):
    d.rectangle([x0, y0, x1, y1], fill=bg)
    d.line([(x0, y0), (x1 - 1, y0)], fill=tl)
    d.line([(x0, y0), (x0, y1 - 1)], fill=tl)
    d.line([(x0 + 1, y1), (x1, y1)], fill=br)
    d.line([(x1, y0 + 1), (x1, y1)], fill=br)


def draw_ghost_icon(d: ImageDraw.ImageDraw, sx: int, sy: int, ghost: str, col):
    if ghost == "cube":
        d.rectangle([sx + 4, sy + 4, sx + 11, sy + 11], outline=col)
    elif ghost == "crystal":
        d.polygon([(sx + 8, sy + 3), (sx + 12, sy + 8), (sx + 8, sy + 13), (sx + 4, sy + 8)], outline=col)
    elif ghost == "ingot":
        d.polygon([(sx + 4, sy + 6), (sx + 11, sy + 6), (sx + 13, sy + 10), (sx + 2, sy + 10)], outline=col)
    elif ghost == "bolt":
        d.line([(sx + 9, sy + 3), (sx + 5, sy + 8), (sx + 10, sy + 8), (sx + 6, sy + 13)], fill=col)
    elif ghost == "droplet":
        d.polygon([(sx + 8, sy + 3), (sx + 11, sy + 9), (sx + 8, sy + 12), (sx + 5, sy + 9)], outline=col)


def forge_gui(spec_path: str, out_dir: str) -> None:
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    name = spec.get("name", "custom_machine_gui")
    theme_name = spec.get("theme", "industrial_steel")
    T = dict(THEMES.get(theme_name, THEMES["industrial_steel"]))
    trim_metal = METALS.get(spec.get("trim", "copper"), METALS["copper"])

    W, H = 176, 166
    split_y = int(spec.get("split_y", 78))

    atlas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(atlas)
    px = atlas.load()

    # 1. Main 176x166 Window Chassis
    d.rectangle([2, 0, W - 3, split_y], fill=T["panel_top"])
    d.rectangle([0, 2, W - 1, split_y], fill=T["panel_top"])
    for by in range(5, split_y - 3, 4):
        for bx in range(6, W - 6):
            if ((bx // 5) + by) % 3 == 0:
                px[bx, by] = T["panel_top2"]

    d.rectangle([0, split_y + 1, W - 1, H - 3], fill=T["inv_base"])
    d.rectangle([2, split_y + 1, W - 3, H - 1], fill=T["inv_base"])

    # Outer contour + 2px 3D bevels
    d.line([(2, 0), (W - 3, 0)], fill=T["outline"])
    d.line([(2, 1), (W - 4, 1)], fill=T["hi_edge"])
    d.line([(2, 2), (W - 5, 2)], fill=T["hi_edge"])

    d.line([(2, H - 1), (W - 3, H - 1)], fill=T["outline"])
    d.line([(3, H - 2), (W - 3, H - 2)], fill=T["inv_sh"])
    d.line([(4, H - 3), (W - 3, H - 3)], fill=T["inv_sh"])

    d.line([(0, 2), (0, H - 3)], fill=T["outline"])
    d.line([(1, 2), (1, split_y)], fill=T["hi_edge"])
    d.line([(2, 2), (2, split_y)], fill=T["hi_edge"])
    d.line([(1, split_y + 1), (1, H - 4)], fill=T["inv_hi"])
    d.line([(2, split_y + 1), (2, H - 5)], fill=T["inv_hi"])

    d.line([(W - 1, 2), (W - 1, H - 3)], fill=T["outline"])
    d.line([(W - 2, 3), (W - 2, split_y)], fill=T["panel_sh"])
    d.line([(W - 3, 4), (W - 3, split_y)], fill=T["panel_sh"])
    d.line([(W - 2, split_y + 1), (W - 2, H - 3)], fill=T["inv_sh"])
    d.line([(W - 3, split_y + 1), (W - 3, H - 3)], fill=T["inv_sh"])

    for cx, cy in [(1, 1), (W - 2, 1), (1, H - 2), (W - 2, H - 2)]:
        px[cx, cy] = T["outline"]
    px[2, 2] = T["hi_edge"]
    px[W - 3, H - 3] = T["inv_sh"]

    # Split seam
    d.line([(3, split_y - 1), (W - 4, split_y - 1)], fill=T["panel_sh"])
    d.line([(1, split_y), (W - 2, split_y)], fill=T["outline"])
    d.line([(3, split_y + 1), (W - 4, split_y + 1)], fill=T["inv_hi"])

    # Corner rivets
    if spec.get("rivets", True):
        for rx, ry in [(5, 5), (W - 7, 5), (5, split_y - 6), (W - 7, split_y - 6)]:
            px[rx, ry] = trim_metal[5]
            px[rx + 1, ry] = trim_metal[3]
            px[rx, ry + 1] = trim_metal[2]
            px[rx + 1, ry + 1] = trim_metal[0]

    # Header bar
    hdr = spec.get("header_plate", {"x": 46, "y": 4, "w": 84, "h": 9})
    if hdr:
        draw_bevel_box(
            d,
            hdr["x"],
            hdr["y"],
            hdr["x"] + hdr["w"] - 1,
            hdr["y"] + hdr["h"] - 1,
            T["well_bg"],
            T["well_dark"],
            T["well_lip"],
        )

    # Recessed processing chamber(s)
    for ch in spec.get("chambers", [{"x": 28, "y": 16, "w": 120, "h": 55}]):
        draw_bevel_box(
            d,
            ch["x"],
            ch["y"],
            ch["x"] + ch["w"] - 1,
            ch["y"] + ch["h"] - 1,
            T["well_bg"],
            T["well_dark"],
            T["well_lip"],
        )

    # Conduits (pipes connecting slots/bars)
    for cond in spec.get("conduits", []):
        x0, y0, x1, y1 = cond["x0"], cond["y0"], cond["x1"], cond["y1"]
        d.rectangle([x0, y0, x1, y1], fill=trim_metal[2])
        if (x1 - x0) >= (y1 - y0):
            d.line([(x0, y0), (x1, y0)], fill=trim_metal[4])
            d.line([(x0, y1), (x1, y1)], fill=trim_metal[0])
        else:
            d.line([(x0, y0), (x0, y1)], fill=trim_metal[4])
            d.line([(x1, y0), (x1, y1)], fill=trim_metal[0])

    coords_manifest = {
        "name": name,
        "image_width": W,
        "image_height": H,
        "atlas_size": [256, 256],
        "machine_slots": [],
        "player_inventory": {"main_start": [8, 84], "hotbar_start": [8, 142], "step": 18},
        "widgets": [],
    }

    # Machine Slots (x, y = Java Slot top-left of 16x16 item!)
    for sl in spec.get("slots", []):
        sx, sy = int(sl["x"]), int(sl["y"])
        skind = sl.get("kind", "tech")
        if skind in ("boss_copper", "boss_gold"):
            m = METALS["copper"] if skind == "boss_copper" else METALS["gold"]
            bx, by = sx - 5, sy - 5
            draw_bevel_box(d, bx, by, bx + 25, by + 25, m[3], m[5], m[1])
            draw_bevel_box(d, bx + 1, by + 1, bx + 24, by + 24, m[2], m[4], m[0])
            draw_bevel_box(d, bx + 2, by + 2, bx + 23, by + 23, T["tslot_bg"], T["tslot_dark"], T["tslot_hi"])
        elif skind == "tech":
            draw_bevel_box(d, sx - 1, sy - 1, sx + 16, sy + 16, T["tslot_bg"], T["tslot_dark"], T["tslot_hi"])
        else:
            draw_bevel_box(d, sx - 1, sy - 1, sx + 16, sy + 16, T["slot_bg"], T["slot_dark"], T["slot_hi"])

        if sl.get("ghost"):
            draw_ghost_icon(d, sx, sy, sl["ghost"], T["ghost"])

        coords_manifest["machine_slots"].append({"id": sl.get("id", ""), "slot_x": sx, "slot_y": sy, "kind": skind})

    # Player Inventory (exact vanilla coordinates)
    if spec.get("player_inventory", True):
        for r in range(3):
            for c in range(9):
                ix, iy = 7 + c * 18, 83 + r * 18
                draw_bevel_box(d, ix, iy, ix + 17, iy + 17, T["slot_bg"], T["slot_dark"], T["slot_hi"])
        for c in range(9):
            ix, iy = 7 + c * 18, 141
            draw_bevel_box(d, ix, iy, ix + 17, iy + 17, T["slot_bg"], T["slot_dark"], T["slot_hi"])

    # Atlas Sprite Packing Cursor (column x >= 176)
    u_base = 176
    v_cursor = 0
    live_overlays = []

    # Energy Bars
    for eb in spec.get("energy_bars", []):
        ex, ey = int(eb["x"]), int(eb["y"])
        ew, eh = int(eb.get("width", 12)), int(eb.get("height", 50))
        eramp = ENERGY_RAMPS.get(eb.get("palette", "redstone_flux"), ENERGY_RAMPS["redstone_flux"])
        # Housing + caps on main panel
        draw_bevel_box(d, ex - 1, ey - 3, ex + ew, ey - 1, trim_metal[3], trim_metal[5], trim_metal[0])
        draw_bevel_box(d, ex - 1, ey - 1, ex + ew, ey + eh, T["well_dark"], T["outline"], T["well_lip"])
        draw_bevel_box(d, ex - 1, ey + eh, ex + ew, ey + eh + 2, trim_metal[3], trim_metal[5], trim_metal[0])
        for ry in range(ey, ey + eh):
            rc = (34, 36, 47, 255) if (ry - ey) % 5 != 4 else T["well_dark"]
            d.line([(ex, ry), (ex + ew - 1, ry)], fill=rc)

        # Pack animated fill sprite at (u_base, v_cursor)
        au, av = u_base, v_cursor
        for py in range(eh):
            if py % 5 == 4:
                cl, cm, cr = eramp[0], eramp[1], eramp[0]
            else:
                frac = 1.0 - (py / max(1, eh - 1))
                if frac > 0.78:
                    cl, cm, cr = eramp[5], eramp[4], eramp[3]
                elif frac > 0.42:
                    cl, cm, cr = eramp[4], eramp[3], eramp[2]
                else:
                    cl, cm, cr = eramp[3], eramp[2], eramp[1]
            for px_i in range(ew):
                c_pick = cl if px_i < 2 else (cr if px_i >= ew - 2 else cm)
                px[au + px_i, av + py] = c_pick

        fill_ratio = float(eb.get("preview_fill", 0.8))
        fill_h = int(round(eh * fill_ratio))
        if fill_h > 0:
            live_overlays.append(((au, av + (eh - fill_h), au + ew, av + eh), (ex, ey + (eh - fill_h))))

        coords_manifest["widgets"].append(
            {"id": eb.get("id", "energy"), "type": "energy_bar", "screen_xy": [ex, ey], "atlas_uv": [au, av], "size": [ew, eh]}
        )
        v_cursor += eh + 2

    # Progress Arrows
    for pa in spec.get("progress_arrows", []):
        ax, ay = int(pa["x"]), int(pa["y"])
        aw, ah = 24, 16
        eramp = ENERGY_RAMPS.get(pa.get("palette", "ender_cyan"), ENERGY_RAMPS["ender_cyan"])
        # Empty sunken arrow on panel
        d.rectangle([ax, ay + 5, ax + 15, ay + 10], fill=T["well_dark"])
        for i in range(8):
            d.line([(ax + 16 + i, ay + i), (ax + 16 + i, ay + 15 - i)], fill=T["well_dark"])

        # Active arrow sprite in atlas
        au, av = u_base, v_cursor
        d.rectangle([au, av + 5, au + 15, av + 10], fill=eramp[2])
        d.line([(au, av + 6), (au + 15, av + 6)], fill=eramp[5])
        d.line([(au, av + 7), (au + 15, av + 7)], fill=eramp[4])
        d.line([(au, av + 10), (au + 15, av + 10)], fill=eramp[1])
        for i in range(8):
            xa = au + 16 + i
            d.line([(xa, av + i), (xa, av + 15 - i)], fill=eramp[3])
            px[xa, av + i] = eramp[5]
            px[xa, av + 15 - i] = eramp[1]

        fill_w = int(round(aw * float(pa.get("preview_fill", 0.7))))
        if fill_w > 0:
            live_overlays.append(((au, av, au + fill_w, av + ah), (ax, ay)))

        coords_manifest["widgets"].append(
            {"id": pa.get("id", "progress"), "type": "progress_arrow", "screen_xy": [ax, ay], "atlas_uv": [au, av], "size": [aw, ah]}
        )
        v_cursor += ah + 2

    # Fluid Tanks
    for ft in spec.get("fluid_tanks", []):
        fx, fy = int(ft["x"]), int(ft["y"])
        fw, fh = int(ft.get("width", 14)), int(ft.get("height", 50))
        framp = FLUID_RAMPS.get(ft.get("fluid", "bio_resin"), FLUID_RAMPS["bio_resin"])

        draw_bevel_box(d, fx - 1, fy - 3, fx + fw, fy - 1, trim_metal[3], trim_metal[5], trim_metal[0])
        draw_bevel_box(d, fx - 1, fy - 1, fx + fw, fy + fh, T["well_dark"], T["outline"], T["well_lip"])
        draw_bevel_box(d, fx - 1, fy + fh, fx + fw, fy + fh + 2, trim_metal[3], trim_metal[5], trim_metal[0])
        d.rectangle([fx, fy, fx + fw - 1, fy + fh - 1], fill=(30, 33, 43, 255))
        for ty in range(fy + 5, fy + fh - 2, 6):
            tl = 5 if ((ty - fy - 5) // 6) % 2 == 1 else 3
            d.line([(fx, ty), (fx + tl, ty)], fill=T["well_lip"])

        # Fluid fill sprite at (u_base, v_cursor) + Glass tick overlay at (u_base + fw + 2, v_cursor)
        au, av = u_base, v_cursor
        gu = u_base + fw + 2
        bubbles = {(4, 8), (5, 8), (8, 19), (4, 29), (7, 38)}
        for py in range(fh):
            for px_i in range(fw):
                if py == 0:
                    cf = framp[4] if px_i < fw - 3 else framp[3]
                elif px_i in (1, 2):
                    cf = framp[3] if py < (fh * 2 // 3) else framp[2]
                elif px_i >= fw - 3:
                    cf = framp[0]
                elif (px_i, py) in bubbles:
                    cf = framp[3]
                else:
                    w_off = 1 if (3 <= px_i <= fw - 5) else 0
                    cf = framp[2] if (py + w_off) < (fh // 3) else (framp[1] if (py + w_off) < (fh * 3 // 4) else framp[0])
                px[au + px_i, av + py] = cf

        for ty in range(5, fh - 2, 6):
            tl = 6 if ((ty - 5) // 6) % 2 == 1 else 3
            d.line([(gu, av + ty), (gu + tl, av + ty)], fill=(230, 238, 248, 215))

        fill_h = int(round(fh * float(ft.get("preview_fill", 0.68))))
        if fill_h > 0:
            live_overlays.append(((au, av, au + fw, av + fill_h), (fx, fy + (fh - fill_h))))
        live_overlays.append(((gu, av, gu + fw, av + fh), (fx, fy)))

        coords_manifest["widgets"].append(
            {
                "id": ft.get("id", "tank"),
                "type": "fluid_tank",
                "screen_xy": [fx, fy],
                "fluid_uv": [au, av],
                "glass_ticks_uv": [gu, av],
                "size": [fw, fh],
            }
        )
        v_cursor += fh + 2

    # Burn / Charge 14x14 Indicators (Furnace flame or electric bolt)
    for bi in spec.get("burn_indicators", []):
        bx, by = int(bi["x"]), int(bi["y"])
        bstyle = bi.get("style", "flame")
        # Empty dark silhouette on panel + lit sprite at (u_base, v_cursor)
        au, av = u_base, v_cursor
        eramp = ENERGY_RAMPS["redstone_flux"] if bstyle == "flame" else ENERGY_RAMPS["ender_cyan"]
        shape_pts = []
        if bstyle == "bolt":
            rows_14 = [
                ".......###....",
                "......###.....",
                ".....###......",
                "....###.......",
                "...########...",
                "..#########...",
                ".....####.....",
                "....####......",
                "...####.......",
                "..####........",
                "..###.........",
                ".###..........",
                ".##...........",
                ".#............",
            ]
        else:
            rows_14 = [
                "......#.......",
                ".....##..#....",
                "....###.##....",
                "...#######....",
                "...########...",
                "..#########...",
                "..##########..",
                ".###########..",
                ".###########..",
                ".###########..",
                "..#########...",
                "...#######....",
                "....#####.....",
                ".....###......",
            ]
        for ry, rstr in enumerate(rows_14):
            for rx_i, ch_c in enumerate(rstr):
                if ch_c == "#":
                    px[bx + rx_i, by + ry] = T["well_dark"]
                    c_idx = 5 if ry > 9 and 4 <= rx_i <= 8 else (4 if ry > 5 else (3 if ry > 2 else 2))
                    px[au + rx_i, av + ry] = eramp[c_idx]
                    shape_pts.append((rx_i, ry))

        bh = int(round(14 * float(bi.get("preview_fill", 0.75))))
        if bh > 0:
            live_overlays.append(((au, av + (14 - bh), au + 14, av + 14), (bx, by + (14 - bh))))

        coords_manifest["widgets"].append(
            {"id": bi.get("id", "burn"), "type": "burn_indicator", "screen_xy": [bx, by], "atlas_uv": [au, av], "size": [14, 14]}
        )
        v_cursor += 16

    # Status LEDs
    led_colors = {
        "green": ((147, 198, 128, 255), (210, 245, 185, 255)),
        "amber": ((225, 177, 95, 255), (248, 224, 146, 255)),
        "cyan": ((92, 173, 158, 255), (174, 238, 225, 255)),
    }
    for led in spec.get("status_leds", []):
        lx, ly = int(led["x"]), int(led["y"])
        draw_bevel_box(d, lx - 1, ly - 1, lx + 3, ly + 3, T["well_dark"], T["outline"], T["well_lip"])
        au, av = u_base, v_cursor
        c_mid, c_hi = led_colors.get(led.get("color", "green"), led_colors["green"])
        d.rectangle([au, av, au + 2, av + 2], fill=c_mid)
        px[au, av] = c_hi
        live_overlays.append(((au, av, au + 3, av + 3), (lx, ly)))
        coords_manifest["widgets"].append(
            {"id": led.get("id", "led"), "type": "status_led", "screen_xy": [lx, ly], "atlas_uv": [au, av], "size": [3, 3]}
        )
        v_cursor += 5

    # Build Active Preview + Symmetrical QA Board
    os.makedirs(out_dir, exist_ok=True)
    atlas_path = os.path.join(out_dir, f"{name}_atlas.png")
    active_path = os.path.join(out_dir, f"{name}_active_preview.png")
    qa_path = os.path.join(out_dir, f"{name}_qa_board.png")
    coords_path = os.path.join(out_dir, f"{name}_coordinates.json")

    atlas.save(atlas_path)

    live = atlas.crop((0, 0, W, H)).copy()
    for src_box, dst_xy in live_overlays:
        live.alpha_composite(atlas.crop(src_box), dst_xy)
    live.save(active_path)

    # Symmetrical QA Showcase Board (512px tall left & right framed cards)
    board = Image.new("RGBA", (1168, 608), (30, 31, 36, 255))
    db = ImageDraw.Draw(board)
    card_h = 512
    cy0 = (608 - card_h) // 2
    lx0, rx0 = 48, 48 + 528 + 32
    for cx0, cw in ((lx0, 528), (rx0, 512)):
        db.rectangle([cx0 - 6, cy0 - 6, cx0 + cw + 5, cy0 + card_h + 5], fill=(18, 19, 23, 255), outline=(52, 55, 66, 255), width=1)

    board.alpha_composite(live.resize((528, 498), Image.NEAREST), (lx0, cy0 + (card_h - 498) // 2))
    checker = Image.new("RGBA", (512, 512), (24, 25, 30, 255))
    dc = ImageDraw.Draw(checker)
    for gy in range(0, 512, 16):
        for gx in range(0, 512, 16):
            if ((gx // 16) + (gy // 16)) % 2 == 1:
                dc.rectangle([gx, gy, gx + 15, gy + 15], fill=(32, 34, 41, 255))
    checker.alpha_composite(atlas.resize((512, 512), Image.NEAREST), (0, 0))
    board.alpha_composite(checker, (rx0, cy0))
    board.save(qa_path)

    with open(coords_path, "w", encoding="utf-8") as f:
        json.dump(coords_manifest, f, indent=2)

    print(f"[GUI] {name}_atlas.png (256x256) -> {atlas_path}")
    print(f"[GUI] {name}_active_preview.png (176x166) -> {active_path}")
    print(f"[GUI] {name}_qa_board.png (1168x608) -> {qa_path}")
    print(f"[GUI] {name}_coordinates.json -> {coords_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate 256x256 Minecraft container GUI atlases, active mockups, and Java UV coordinates."
    )
    parser.add_argument("--spec", required=True, help="Path to JSON GUI specification file.")
    parser.add_argument("--out-dir", required=True, help="Output directory for generated PNGs and JSON manifest.")
    args = parser.parse_args()
    forge_gui(args.spec, args.out_dir)


if __name__ == "__main__":
    main()
