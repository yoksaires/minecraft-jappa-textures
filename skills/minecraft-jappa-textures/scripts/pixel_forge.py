#!/usr/bin/env python3
"""
pixel_forge.py — Deterministic 16x16 / 32x32 Minecraft Texture Compiler & Jappa Style Linter.

Compiles a JSON pixel-matrix specification (named RGBA hex color ramps + space-separated
token rows) into crisp PNG assets and runs automated Jappa style checks:
- Pure #000000 / #FFFFFF extreme detection
- Palette size discipline
- Single-pixel orphan noise ("dithering dust") ratio
- Accidental 1px outer cage-border warning on tiling blocks
- Opacity / transparency margin validation for blocks vs. items
"""

import argparse
import json
import os
import sys
from PIL import Image


def parse_hex_color(hex_str: str) -> tuple[int, int, int, int]:
    s = hex_str.strip().lstrip("#")
    if len(s) == 6:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
    if len(s) == 8:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), int(s[6:8], 16))
    raise ValueError(f"Invalid hex color '{hex_str}' (expected #RRGGBB or #RRGGBBAA)")


def luminance(rgba: tuple[int, int, int, int]) -> float:
    r, g, b, _ = rgba
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def lint_texture(img: Image.Image, entry: dict) -> list[str]:
    warnings = []
    w, h = img.size
    px = img.load()
    kind = entry.get("kind", "block")
    framed = bool(entry.get("framed", False))
    translucent = bool(entry.get("translucent", False))
    granular = bool(entry.get("granular", False))

    opaque_colors = set()
    transparent_count = 0
    pure_black = 0
    pure_white = 0
    orphan_pixels = 0
    opaque_count = 0

    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if c[3] == 0:
                transparent_count += 1
                continue
            opaque_count += 1
            opaque_colors.add(c[:3])
            if c[:3] == (0, 0, 0):
                pure_black += 1
            elif c[:3] == (255, 255, 255):
                pure_white += 1

            # Check 4-connected neighbors for cluster membership
            same_neighbors = 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny] == c:
                    same_neighbors += 1
            if same_neighbors == 0:
                orphan_pixels += 1

    if pure_black > 0:
        warnings.append(
            f"Contains {pure_black} pure #000000 black pixel(s); prefer cool dark hue-shifted shadows."
        )
    if pure_white > 0:
        warnings.append(
            f"Contains {pure_white} pure #FFFFFF white pixel(s); prefer warm ivory/ice highlights unless emissive."
        )

    num_colors = len(opaque_colors)
    max_colors = 26 if (framed or entry.get("multi_material", False)) else 16
    if num_colors < 4:
        warnings.append(
            f"Only {num_colors} unique colors used; may read flat like pre-1.14 programmer art."
        )
    elif num_colors > max_colors:
        warnings.append(
            f"Uses {num_colors} unique colors (recommended <= {max_colors}); keep ramps tight and unified."
        )

    if opaque_count > 0 and not granular and kind == "block":
        orphan_ratio = orphan_pixels / opaque_count
        if orphan_ratio > 0.45:
            warnings.append(
                f"High single-pixel noise ratio ({orphan_ratio:.0%} isolated pixels). Group pixels into 2-6px Jappa clusters (or set 'granular': true for sand/gravel)."
            )

    if kind == "block":
        if transparent_count > 0 and not translucent:
            warnings.append(
                f"Block texture has {transparent_count} transparent pixel(s) without 'translucent': true."
            )
        if not framed and transparent_count == 0 and w >= 16:
            border_lums = []
            inner_lums = []
            for y in range(h):
                for x in range(w):
                    lum = luminance(px[x, y])
                    if x in (0, w - 1) or y in (0, h - 1):
                        border_lums.append(lum)
                    else:
                        inner_lums.append(lum)
            avg_border = sum(border_lums) / len(border_lums)
            avg_inner = sum(inner_lums) / len(inner_lums)
            if avg_inner - avg_border > 26.0:
                warnings.append(
                    "Outer 1px perimeter is significantly darker than interior on an unframed block; this can cause a visible grid-cage effect on tiled walls (set 'framed': true if intentional)."
                )
    elif kind == "item":
        if transparent_count == 0:
            warnings.append(
                "Item sprite has 0 transparent background pixels; items should sit on a transparent RGBA canvas."
            )

    return warnings


def compile_spec(spec_path: str, out_dir: str, flat: bool = False, slice_size: int = 0) -> int:
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    raw_pal = spec.get("palette", {})
    palette: dict[str, tuple[int, int, int, int]] = {".": (0, 0, 0, 0)}
    for tok, hex_val in raw_pal.items():
        palette[tok] = parse_hex_color(hex_val)

    textures = spec.get("textures", [])
    if not textures:
        print("Error: spec contains no 'textures' entries.", file=sys.stderr)
        return 1

    total_warnings = 0
    for entry in textures:
        name = entry["name"]
        kind = entry.get("kind", "block")
        rows = entry["rows"]
        height = len(rows)
        if height == 0 or height % 16 != 0:
            raise ValueError(f"Texture '{name}' has {height} rows; expected a positive multiple of 16 (16, 32, 48, 64, ...).")

        first_tokens = rows[0].strip().split()
        width = len(first_tokens)
        if width == 0 or width % 16 != 0:
            raise ValueError(f"Texture '{name}' has {width} cols; expected a positive multiple of 16 (16, 32, 48, 64, ...).")

        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        px = img.load()
        for y, row in enumerate(rows):
            tokens = row.strip().split()
            if len(tokens) != width:
                raise ValueError(
                    f"Texture '{name}' row {y} has {len(tokens)} tokens; expected {width}."
                )
            for x, tok in enumerate(tokens):
                if tok not in palette:
                    raise KeyError(f"Texture '{name}' references undefined palette token '{tok}'.")
                px[x, y] = palette[tok]

        dest_folder = out_dir if flat else os.path.join(out_dir, kind)
        os.makedirs(dest_folder, exist_ok=True)
        out_path = os.path.join(dest_folder, f"{name}.png")
        img.save(out_path)

        warnings = lint_texture(img, entry)
        total_warnings += len(warnings)
        status = "OK" if not warnings else f"{len(warnings)} style warning(s)"
        print(f"[{kind.upper()}] {name}.png ({width}x{height}) -> {out_path} [{status}]")
        for w_msg in warnings:
            print(f"   ! {w_msg}")

        # Optional multiblock auto-slicing into tile_size x tile_size sub-block PNGs
        eff_slice = slice_size or int(entry.get("slice_size", 0))
        if eff_slice > 0 and (width > eff_slice or height > eff_slice) and width % eff_slice == 0 and height % eff_slice == 0:
            cols = width // eff_slice
            row_tiles = height // eff_slice
            for rt in range(row_tiles):
                for ct in range(cols):
                    tile = img.crop((ct * eff_slice, rt * eff_slice, (ct + 1) * eff_slice, (rt + 1) * eff_slice))
                    tile_path = os.path.join(dest_folder, f"{name}_r{rt}_c{ct}.png")
                    tile.save(tile_path)
            print(f"   -> Sliced {width}x{height} multiblock into {row_tiles}x{cols} tiles ({eff_slice}x{eff_slice} each)")

    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compile JSON pixel matrices into 16x16 / 32x32 / WxH multiblock Minecraft PNGs with Jappa style linting."
    )
    parser.add_argument("--spec", required=True, help="Path to JSON texture specification file.")
    parser.add_argument("--out-dir", required=True, help="Output directory for generated PNGs.")
    parser.add_argument(
        "--flat",
        action="store_true",
        help="Write all PNGs directly into --out-dir instead of block/ and item/ subfolders.",
    )
    parser.add_argument(
        "--slice",
        type=int,
        default=0,
        help="Optional tile size (e.g. 16) to auto-slice multiblock textures (32x32, 48x48, 64x64) into individual sub-block PNGs.",
    )
    args = parser.parse_args()
    sys.exit(compile_spec(args.spec, args.out_dir, args.flat, args.slice))


if __name__ == "__main__":
    main()
