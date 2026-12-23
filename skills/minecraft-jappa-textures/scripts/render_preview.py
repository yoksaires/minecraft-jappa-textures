#!/usr/bin/env python3
"""
render_preview.py — Closed-Loop Visual QA Renderer for Minecraft Block & Item Textures.

Renders an inspection board containing:
- Crisp 12x nearest-neighbor upscales of block faces
- Authentic Minecraft GUI isometric 3D block render (100% top / 88% left / 70% right lighting)
- 3x3 seamless tiling wall test (catches grid-cage borders and repeating crosses)
- Beveled Minecraft inventory slots at 10x, 4x (64x64), and 2x (32x32) scales for items
"""

import argparse
import os
from PIL import Image, ImageDraw


def render_iso_cube(top_img: Image.Image, left_img: Image.Image, right_img: Image.Image, pixel_scale: int = 9) -> Image.Image:
    s = top_img.width
    ps = max(2, (pixel_scale * 16) // s)
    w = s * ps * 2
    h = s * ps * 2
    out = Image.new("RGBA", (w + 4, h + 16), (0, 0, 0, 0))
    px_out = out.load()

    p_top = top_img.convert("RGBA").load()
    p_left = left_img.convert("RGBA").load()
    p_right = right_img.convert("RGBA").load()

    cx = (w + 4) // 2
    cy = (s * ps) // 2 + 4

    # Top face (100% brightness)
    for u in range(s * ps):
        for v in range(s * ps):
            r, g, b, a = p_top[u // ps, v // ps]
            if a == 0:
                continue
            sx = cx + (u - v)
            sy = cy + (u + v) // 2
            if 0 <= sx < out.width and 0 <= sy < out.height:
                px_out[sx, sy] = (r, g, b, a)
            if 0 <= sx + 1 < out.width and 0 <= sy < out.height:
                px_out[sx + 1, sy] = (r, g, b, a)

    # Front/Left face (88% directional brightness)
    for u in range(s * ps):
        for y in range(s * ps):
            r, g, b, a = p_left[u // ps, y // ps]
            if a == 0:
                continue
            shaded = (int(r * 0.88), int(g * 0.88), int(b * 0.88), a)
            sx = cx - s * ps + u
            sy = cy + (s * ps) // 2 + u // 2 + y
            if 0 <= sx < out.width and 0 <= sy < out.height:
                px_out[sx, sy] = shaded

    # Side/Right face (70% directional brightness)
    for v in range(s * ps):
        for y in range(s * ps):
            r, g, b, a = p_right[v // ps, y // ps]
            if a == 0:
                continue
            shaded = (int(r * 0.70), int(g * 0.70), int(b * 0.70), a)
            sx = cx + v
            sy = cy + s * ps - v // 2 + y
            if 0 <= sx < out.width and 0 <= sy < out.height:
                px_out[sx, sy] = shaded

    return out


def draw_mc_slot(canvas: Image.Image, x: int, y: int, slot_size: int) -> None:
    d = ImageDraw.Draw(canvas)
    b = max(3, slot_size // 18)
    d.rectangle([x, y, x + slot_size, y + slot_size], fill=(139, 139, 139, 255))
    d.rectangle([x, y, x + slot_size - b, y + b], fill=(55, 55, 55, 255))
    d.rectangle([x, y, x + b, y + slot_size - b], fill=(55, 55, 55, 255))
    d.rectangle([x + b, y + slot_size - b, x + slot_size, y + slot_size], fill=(255, 255, 255, 255))
    d.rectangle([x + slot_size - b, y + b, x + slot_size, y + slot_size], fill=(255, 255, 255, 255))


def make_3x3_grid(tile: Image.Image, target_px: int = 216) -> Image.Image:
    s = tile.width
    grid = Image.new("RGBA", (s * 3, s * 3))
    for gy in range(3):
        for gx in range(3):
            grid.paste(tile, (gx * s, gy * s))
    return grid.resize((target_px, target_px), Image.NEAREST)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render visual QA showcase for Minecraft blocks and items.")
    parser.add_argument("--block", help="Single cube_all block texture path.")
    parser.add_argument("--top", help="Top face texture path for multi-face blocks.")
    parser.add_argument("--front", help="Front face texture path for multi-face blocks.")
    parser.add_argument("--side", help="Side face texture path (defaults to --front if omitted).")
    parser.add_argument("--items", nargs="*", default=[], help="Zero or more item PNG paths.")
    parser.add_argument("--out", required=True, help="Output PNG path for the QA showcase board.")
    args = parser.parse_args()

    has_block = bool(args.block or (args.top and args.front))
    items = [Image.open(p).convert("RGBA") for p in args.items]

    board_w = max(1260, 90 + len(items) * 230)
    board_h = 800 if (has_block and items) else (400 if has_block else 420)
    board = Image.new("RGBA", (board_w, board_h), (30, 31, 36, 255))
    draw = ImageDraw.Draw(board)

    y_cursor = 45
    if has_block:
        if args.block:
            b_img = Image.open(args.block).convert("RGBA")
            faces = [b_img]
            top_i, front_i, side_i = b_img, b_img, b_img
            tiling_target = b_img
        else:
            top_i = Image.open(args.top).convert("RGBA")
            front_i = Image.open(args.front).convert("RGBA")
            side_i = Image.open(args.side).convert("RGBA") if args.side else front_i
            faces = [top_i, front_i, side_i]
            tiling_target = front_i

        # Individual face cards (192x192)
        for idx, f_im in enumerate(faces):
            fx = 45 + idx * 220
            draw.rectangle([fx - 4, y_cursor - 4, fx + 196, y_cursor + 196], fill=(18, 19, 22, 255))
            board.alpha_composite(f_im.resize((192, 192), Image.NEAREST), (fx, y_cursor))

        # 3x3 seamless tiling check
        gx = 45 + len(faces) * 220
        grid_3x3 = make_3x3_grid(tiling_target, target_px=216)
        draw.rectangle([gx - 4, y_cursor - 4, gx + 220, y_cursor + 220], fill=(18, 19, 22, 255))
        board.alpha_composite(grid_3x3, (gx, y_cursor))

        # Isometric 3D cube
        iso = render_iso_cube(top_i, front_i, side_i, pixel_scale=8)
        board.alpha_composite(iso, (gx + 245, max(10, y_cursor - 20)))

        y_cursor += 320
        if items:
            draw.rectangle([45, y_cursor - 35, board_w - 45, y_cursor - 33], fill=(62, 65, 76, 255))

    if items:
        for idx, i_img in enumerate(items):
            sx = 45 + idx * 225
            draw_mc_slot(board, sx, y_cursor, 184)
            board.alpha_composite(i_img.resize((152, 152), Image.NEAREST), (sx + 16, y_cursor + 16))

            # Real-game 64x64 and 32x32 readability slots
            draw_mc_slot(board, sx, y_cursor + 204, 76)
            board.alpha_composite(i_img.resize((64, 64), Image.NEAREST), (sx + 6, y_cursor + 210))
            draw_mc_slot(board, sx + 92, y_cursor + 224, 44)
            board.alpha_composite(i_img.resize((32, 32), Image.NEAREST), (sx + 98, y_cursor + 230))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    board.save(args.out)
    print(f"Rendered visual QA showcase -> {args.out}")


if __name__ == "__main__":
    main()
