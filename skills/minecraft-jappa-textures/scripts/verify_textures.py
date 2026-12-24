#!/usr/bin/env python3
"""
verify_textures.py — Standalone Minecraft PNG Texture Auditor (Jappa Style & Technical Checks).

Validates any directory or single PNG file (whether created by pixel_forge.py, quantized from
AI rasters, or painted manually in Aseprite/Blockbench):
- Exact dimensions (16x16, 32x32, or multiblock multiples of 16)
- Color mode (RGBA required) and alpha-channel presence for items
- Pure #000000 / #FFFFFF extreme detection
- Palette discipline (unique opaque color count)
- Single-pixel orphan noise ("dithering dust") ratio on opaque blocks
- Edge-to-edge seamlessness check (left<->right and top<->bottom color delta) for tiling blocks
"""

import argparse
import math
import os
import sys
from PIL import Image


def rgb_dist(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(c1, c2)))


def infer_kind(filepath: str, forced_kind: str) -> str:
    if forced_kind != "auto":
        return forced_kind
    norm = filepath.replace("\\", "/").lower()
    if "/item/" in norm or "/items/" in norm:
        return "item"
    if "/painting/" in norm:
        return "painting"
    if "/gui/" in norm:
        return "gui"
    return "block"


def audit_png(filepath: str, expected_size: int | None, forced_kind: str, allow_multiblock: bool) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    img = Image.open(filepath)
    w, h = img.size
    kind = infer_kind(filepath, forced_kind)

    if kind == "gui":
        if (w, h) not in ((256, 256), (176, 166)):
            warnings.append(f"Non-standard GUI dimensions {w}x{h} (expected 256x256 atlas or 176x166 panel).")
        return errors, warnings

    if img.mode != "RGBA":
        warnings.append(f"Image mode is '{img.mode}', recommended 'RGBA' for Minecraft packs.")
        img = img.convert("RGBA")

    if expected_size is not None and kind != "painting":
        if allow_multiblock:
            if w % expected_size != 0 or h % expected_size != 0:
                errors.append(f"Dimensions {w}x{h} are not multiples of {expected_size}px (multiblock rule).")
        else:
            if (w, h) != (expected_size, expected_size):
                errors.append(f"Dimensions {w}x{h} do not match required {expected_size}x{expected_size}.")
    elif kind == "painting":
        if w % 16 != 0 or h % 16 != 0:
            errors.append(f"Painting dimensions {w}x{h} must be multiples of 16px.")

    px = img.load()
    opaque_colors = set()
    opaque_count = 0
    transparent_count = 0
    pure_black = 0
    pure_white = 0
    orphan_pixels = 0

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                transparent_count += 1
                continue
            opaque_count += 1
            opaque_colors.add((r, g, b))
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            elif (r, g, b) == (255, 255, 255):
                pure_white += 1

            same_n = 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny] == (r, g, b, a):
                    same_n += 1
            if same_n == 0:
                orphan_pixels += 1

    if kind == "item" and transparent_count == 0:
        errors.append("Item sprite has 0 transparent pixels (solid background was not stripped).")

    if pure_black > 0:
        warnings.append(f"Contains {pure_black} pure #000000 black pixel(s); prefer cool dark hue-shifted shadows.")
    if pure_white > 0:
        warnings.append(f"Contains {pure_white} pure #FFFFFF white pixel(s); prefer warm ivory/ice highlights unless emissive.")

    max_colors = 26 if (w >= 32 or kind == "painting") else 18
    if len(opaque_colors) > max_colors:
        warnings.append(f"Uses {len(opaque_colors)} unique opaque colors (recommended <= {max_colors} for crisp Jappa ramps).")
    elif len(opaque_colors) < 4 and opaque_count > 0:
        warnings.append(f"Only {len(opaque_colors)} unique colors; may appear flat.")

    if kind == "block" and opaque_count > 0 and transparent_count == 0:
        orphan_ratio = orphan_pixels / opaque_count
        if orphan_ratio > 0.45:
            warnings.append(f"High isolated single-pixel ratio ({orphan_ratio:.0%}); group into 2-6px Jappa clusters.")

        # Seamlessness check across left<->right and top<->bottom seams
        lr_diff = sum(rgb_dist(px[0, y][:3], px[w - 1, y][:3]) for y in range(h)) / h
        tb_diff = sum(rgb_dist(px[x, 0][:3], px[x, h - 1][:3]) for x in range(w)) / w
        if lr_diff > 75.0 and tb_diff > 75.0:
            warnings.append(
                f"High edge seam contrast (L-R={lr_diff:.0f}, T-B={tb_diff:.0f}); verify 3x3 tiling if this is a seamless wall block."
            )

    return errors, warnings


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit Minecraft PNG textures for resolution, RGBA, Jappa palette, and tiling.")
    parser.add_argument("--path", required=True, help="File or directory containing PNG textures to audit.")
    parser.add_argument("--size", type=int, default=16, help="Expected square block/item size (default: 16; pass 0 to skip).")
    parser.add_argument(
        "--kind",
        choices=["auto", "block", "item", "painting", "gui"],
        default="auto",
        help="Override asset type detection (default: auto from folder path).",
    )
    parser.add_argument(
        "--allow-multiblock",
        action="store_true",
        help="Allow any multiple of --size (e.g. 32x32 for 2x2 multiblocks).",
    )
    parser.add_argument("--strict", action="store_true", help="Exit with non-zero code on warnings as well as errors.")
    args = parser.parse_args()

    targets: list[str] = []
    if os.path.isfile(args.path):
        targets.append(args.path)
    else:
        for root, _, files in os.walk(args.path):
            for fn in sorted(files):
                if fn.lower().endswith(".png"):
                    targets.append(os.path.join(root, fn))

    if not targets:
        print(f"No PNG files found at {args.path}", file=sys.stderr)
        sys.exit(1)

    exp_size = args.size if args.size > 0 else None
    total_err = 0
    total_warn = 0

    for fp in targets:
        errs, warns = audit_png(fp, exp_size, args.kind, args.allow_multiblock)
        total_err += len(errs)
        total_warn += len(warns)
        rel = os.path.relpath(fp, args.path) if os.path.isdir(args.path) else os.path.basename(fp)
        tag = "FAIL" if errs else ("WARN" if warns else "OK")
        print(f"[{tag}] {rel}")
        for e in errs:
            print(f"   x ERROR: {e}")
        for w_msg in warns:
            print(f"   ! WARN : {w_msg}")

    print(f"\nSummary: {len(targets)} texture(s) checked | {total_err} error(s) | {total_warn} warning(s)")
    if total_err > 0 or (args.strict and total_warn > 0):
        sys.exit(1)


if __name__ == "__main__":
    main()
