#!/usr/bin/env python3
"""
quantize_ai_texture.py — Convert High-Res AI Raster Outputs into True 16x16 / 32x32 Minecraft PNGs.

Fixes common AI raster artifacts (grid jitter, sub-pixel anti-aliasing blur, 5000+ noisy RGB
shades, and solid white/gray item backgrounds) by:
1. Sampling the inner 50% core of each target grid cell via median color (eliminates cell-edge blur).
2. Stripping solid corner background colors into clean RGBA transparency in '--mode item'.
3. Quantizing opaque pixels to a tight Jappa-sized palette (default: 10 colors).
4. Optionally exporting an +half-size wrap-offset image ('--offset-check') to inspect block seams.
"""

import argparse
import math
import os
from PIL import Image


def color_dist(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(c1, c2)))


def sample_grid_median(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    rgba = img.convert("RGBA")
    w, h = rgba.size
    out = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    out_px = out.load()
    src_px = rgba.load()

    cell_w = w / target_w
    cell_h = h / target_h

    for gy in range(target_h):
        for gx in range(target_w):
            # Sample inner 50% of the cell to avoid blurry cell transitions
            x0 = int(round((gx + 0.25) * cell_w))
            x1 = max(x0 + 1, int(round((gx + 0.75) * cell_w)))
            y0 = int(round((gy + 0.25) * cell_h))
            y1 = max(y0 + 1, int(round((gy + 0.75) * cell_h)))

            samples = []
            for sy in range(min(y0, h - 1), min(y1, h)):
                for sx in range(min(x0, w - 1), min(x1, w)):
                    samples.append(src_px[sx, sy])

            # Sort by luminance and pick the actual median sample (preserves crisp real hues)
            samples.sort(key=lambda c: (c[3], 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]))
            out_px[gx, gy] = samples[len(samples) // 2]

    return out


def strip_item_background(img: Image.Image, tolerance: float) -> Image.Image:
    w, h = img.size
    px = img.load()
    corners = [px[0, 0][:3], px[w - 1, 0][:3], px[0, h - 1][:3], px[w - 1, h - 1][:3]]
    bg_ref = sorted(corners, key=lambda c: sum(c))[len(corners) // 2]

    # Flood-fill from all border pixels matching the background reference color
    visited = set()
    stack = []
    for x in range(w):
        stack.extend([(x, 0), (x, h - 1)])
    for y in range(h):
        stack.extend([(0, y), (w - 1, y)])

    while stack:
        cx, cy = stack.pop()
        if (cx, cy) in visited:
            continue
        visited.add((cx, cy))
        r, g, b, a = px[cx, cy]
        if a == 0 or color_dist((r, g, b), bg_ref) <= tolerance:
            px[cx, cy] = (0, 0, 0, 0)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in visited:
                    stack.append((nx, ny))

    return img


def quantize_rgba(img: Image.Image, num_colors: int) -> Image.Image:
    w, h = img.size
    px = img.load()
    alpha_mask = [[px[x, y][3] > 127 for x in range(w)] for y in range(h)]

    # Build RGB composite over mid-neutral gray purely for clean Median-Cut quantization
    rgb_only = Image.new("RGB", (w, h), (128, 128, 128))
    rgb_px = rgb_only.load()
    opaque_coords = []
    for y in range(h):
        for x in range(w):
            if alpha_mask[y][x]:
                rgb_px[x, y] = px[x, y][:3]
                opaque_coords.append((x, y))

    if not opaque_coords:
        return img

    quantized_rgb = rgb_only.quantize(colors=num_colors, method=Image.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    q_px = quantized_rgb.load()

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out_px = out.load()
    for x, y in opaque_coords:
        r, g, b = q_px[x, y]
        # Clamp pure #000000 / #FFFFFF slightly to stay within Jappa value bounds
        if (r, g, b) == (0, 0, 0):
            r, g, b = (24, 24, 30)
        elif (r, g, b) == (255, 255, 255):
            r, g, b = (246, 242, 234)
        out_px[x, y] = (r, g, b, 255)

    return out


def make_offset_wrap(img: Image.Image) -> Image.Image:
    w, h = img.size
    hx, hy = w // 2, h // 2
    wrapped = Image.new("RGBA", (w, h))
    px_in = img.load()
    px_out = wrapped.load()
    for y in range(h):
        for x in range(w):
            px_out[(x + hx) % w, (y + hy) % h] = px_in[x, y]
    return wrapped


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Downscale and quantize high-res AI raster concepts into clean 16x16/32x32 Minecraft PNGs."
    )
    parser.add_argument("--input", required=True, help="Path to raw high-res AI image.")
    parser.add_argument("--output", required=True, help="Destination path for clean 16x16/32x32 PNG.")
    parser.add_argument(
        "--mode",
        choices=["block", "item"],
        default="block",
        help="'block' keeps full opaque tile; 'item' flood-strips outer solid background to RGBA.",
    )
    parser.add_argument(
        "--size",
        type=int,
        default=16,
        help="Target width in pixels (any multiple of 16: 16, 32, 48 for 3x3 multiblock, 64 for 4x4, etc.).",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=None,
        help="Optional target height in pixels for rectangular multiblocks (defaults to --size).",
    )
    parser.add_argument("--colors", type=int, default=10, help="Target quantized color count (default: 10).")
    parser.add_argument(
        "--bg-tolerance",
        type=float,
        default=32.0,
        help="RGB distance tolerance when stripping solid item background (default: 32.0).",
    )
    parser.add_argument(
        "--offset-check",
        default=None,
        help="Optional output path for a +half-size wrapped tile to check seam continuity.",
    )
    args = parser.parse_args()

    target_w = args.size
    target_h = args.height if args.height is not None else args.size
    if target_w <= 0 or target_h <= 0 or target_w % 16 != 0 or target_h % 16 != 0:
        raise SystemExit(f"Error: target dimensions {target_w}x{target_h} must be positive multiples of 16.")

    src = Image.open(args.input)
    sampled = sample_grid_median(src, target_w, target_h)
    if args.mode == "item":
        sampled = strip_item_background(sampled, args.bg_tolerance)
    final_img = quantize_rgba(sampled, args.colors)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    final_img.save(args.output)
    print(f"Saved quantized {target_w}x{target_h} {args.mode} texture -> {args.output}")

    if args.offset_check:
        os.makedirs(os.path.dirname(os.path.abspath(args.offset_check)), exist_ok=True)
        wrapped = make_offset_wrap(final_img)
        wrapped.save(args.offset_check)
        print(f"Saved +half wrap seam diagnostic -> {args.offset_check}")


if __name__ == "__main__":
    main()
