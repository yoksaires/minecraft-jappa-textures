#!/usr/bin/env python3
"""
render_preview.py — Closed-Loop Visual QA Renderer for Minecraft Block & Item Textures.

Renders a symmetrical, pixel-aligned inspection board containing:
- Uniform 192x192 cards for block faces (exact integer nearest-neighbor scaling)
- Uniform 192x192 3x3 seamless tiling wall test (exact integer scaling, zero mixels)
- Uniform 192x192 unclipped isometric 3D Minecraft block render (100% / 88% / 70% face shading)
- Horizontally centered, pixel-accurate beveled Minecraft inventory slots (main + 64x64 + 32x32)
"""

import argparse
import os
from PIL import Image, ImageDraw


def render_iso_cube(
    top_img: Image.Image,
    left_img: Image.Image,
    right_img: Image.Image,
    half_width: int = 80,
) -> Image.Image:
    """
    Renders a gap-free, unclipped 2:1 isometric cube of exact size (2*half_width, 2*half_width)
    via inverse texel mapping. Default half_width=80 produces a 160x160 cube (exact 5x multiple of 16).
    """
    s = top_img.width
    L = half_width
    out = Image.new("RGBA", (2 * L, 2 * L), (0, 0, 0, 0))
    px_out = out.load()

    p_top = top_img.convert("RGBA").load()
    p_left = left_img.convert("RGBA").load()
    p_right = right_img.convert("RGBA").load()

    ax = L
    ay = 0

    for sy in range(2 * L):
        dy = sy - ay
        for sx in range(2 * L):
            dx = sx - ax

            # 1. Top diamond: u = dy + dx/2, v = dy - dx/2
            u_top = dy + dx * 0.5
            v_top = dy - dx * 0.5
            if 0.0 <= u_top < L and 0.0 <= v_top < L:
                tu = min(s - 1, int(u_top * s / L))
                tv = min(s - 1, int(v_top * s / L))
                r, g, b, a = p_top[tu, tv]
                if a > 0:
                    px_out[sx, sy] = (r, g, b, a)
                continue

            # 2. Left (Front) face: -L <= dx < 0, 0 <= dy - (L + dx/2) < L
            if -L <= dx < 0:
                y_rel = dy - (L + dx * 0.5)
                if 0.0 <= y_rel < L:
                    tu = min(s - 1, int((dx + L) * s / L))
                    ty = min(s - 1, int(y_rel * s / L))
                    r, g, b, a = p_left[tu, ty]
                    if a > 0:
                        px_out[sx, sy] = (int(r * 0.88), int(g * 0.88), int(b * 0.88), a)
                    continue

            # 3. Right (Side) face: 0 <= dx < L, 0 <= dy - (L - dx/2) < L
            if 0 <= dx < L:
                y_rel = dy - (L - dx * 0.5)
                if 0.0 <= y_rel < L:
                    tv = min(s - 1, int(dx * s / L))
                    ty = min(s - 1, int(y_rel * s / L))
                    r, g, b, a = p_right[tv, ty]
                    if a > 0:
                        px_out[sx, sy] = (int(r * 0.70), int(g * 0.70), int(b * 0.70), a)

    return out


def draw_mc_slot(canvas: Image.Image, x: int, y: int, slot_size: int) -> None:
    """Draws an exact slot_size x slot_size Minecraft GUI slot with clean mitered bevel corners."""
    d = ImageDraw.Draw(canvas)
    b = max(2, slot_size // 18)
    x0, y0 = x, y
    x1, y1 = x + slot_size - 1, y + slot_size - 1

    # Base fill (#8B8B8B) — naturally leaves authentic neutral b x b corners at TR and BL
    d.rectangle([x0, y0, x1, y1], fill=(139, 139, 139, 255))
    # Top & Left dark shadow (#373737)
    d.rectangle([x0, y0, x1 - b, y0 + b - 1], fill=(55, 55, 55, 255))
    d.rectangle([x0, y0, x0 + b - 1, y1 - b], fill=(55, 55, 55, 255))
    # Bottom & Right bright highlight (#FFFFFF)
    d.rectangle([x0 + b, y1 - b + 1, x1, y1], fill=(255, 255, 255, 255))
    d.rectangle([x1 - b + 1, y0 + b, x1, y1], fill=(255, 255, 255, 255))


def draw_card_frame(draw: ImageDraw.ImageDraw, x: int, y: int, size: int, pad: int = 4) -> None:
    draw.rectangle(
        [x - pad, y - pad, x + size + pad - 1, y + size + pad - 1],
        fill=(18, 19, 23, 255),
        outline=(52, 55, 66, 255),
        width=1,
    )


def make_3x3_grid(tile: Image.Image, card_size: int = 192) -> Image.Image:
    """Builds a 3x3 tiling grid using pure integer scaling (e.g. 48x48 -> 192x192 at 4x)."""
    s = tile.width
    grid = Image.new("RGBA", (s * 3, s * 3))
    for gy in range(3):
        for gx in range(3):
            grid.paste(tile, (gx * s, gy * s))
    return grid.resize((card_size, card_size), Image.NEAREST)


def render_slot_column(board: Image.Image, sprite: Image.Image, sx: int, sy: int, main_size: int = 192) -> None:
    """Renders a 192x192 main inventory slot + centered, baseline-aligned 80x80 and 48x48 mini slots."""
    draw_mc_slot(board, sx, sy, main_size)
    inner_main = 160
    pad_main = (main_size - inner_main) // 2
    board.alpha_composite(sprite.resize((inner_main, inner_main), Image.NEAREST), (sx + pad_main, sy + pad_main))

    # Mini readability slots (4x = 64px inside 76px slot; 2x = 32px inside 44px slot)
    s4_slot, s4_img = 76, 64
    s2_slot, s2_img = 44, 32
    mini_gap = 16
    pair_w = s4_slot + mini_gap + s2_slot
    pair_x = sx + (main_size - pair_w) // 2

    # Shared bottom baseline so both mini-slots sit level on the floor
    baseline_y = sy + main_size + 18 + s4_slot
    s4_y = baseline_y - s4_slot
    s2_y = baseline_y - s2_slot

    draw_mc_slot(board, pair_x, s4_y, s4_slot)
    p4 = (s4_slot - s4_img) // 2
    board.alpha_composite(sprite.resize((s4_img, s4_img), Image.NEAREST), (pair_x + p4, s4_y + p4))

    s2_x = pair_x + s4_slot + mini_gap
    draw_mc_slot(board, s2_x, s2_y, s2_slot)
    p2 = (s2_slot - s2_img) // 2
    board.alpha_composite(sprite.resize((s2_img, s2_img), Image.NEAREST), (s2_x + p2, s2_y + p2))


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

    CARD = 192
    GAP = 28
    MARGIN = 48

    top_cards: list[Image.Image] = []
    iso_cube_for_slot: Image.Image | None = None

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

        for f_im in faces:
            top_cards.append(f_im.resize((CARD, CARD), Image.NEAREST))

        top_cards.append(make_3x3_grid(tiling_target, card_size=CARD))

        # 3D Isometric block inside a matching 192x192 dark showcase card
        iso_160 = render_iso_cube(top_i, front_i, side_i, half_width=80)
        iso_card = Image.new("RGBA", (CARD, CARD), (24, 25, 30, 255))
        iso_card.alpha_composite(iso_160, ((CARD - 160) // 2, (CARD - 160) // 2))
        top_cards.append(iso_card)
        iso_cube_for_slot = iso_160

    # Prepare bottom slot sprites: if both block and items exist, include the 3D block-in-slot first
    # so the player sees how the block looks in the hotbar AND top/bottom columns align!
    slot_sprites: list[Image.Image] = []
    if has_block and items and iso_cube_for_slot is not None:
        # Pad 160x160 iso cube slightly to 176x176 so it sits with standard MC block-item slot margin
        padded_iso = Image.new("RGBA", (176, 176), (0, 0, 0, 0))
        padded_iso.alpha_composite(iso_cube_for_slot, (8, 8))
        slot_sprites.append(padded_iso)
    slot_sprites.extend(items)

    top_w = len(top_cards) * CARD + max(0, len(top_cards) - 1) * GAP if top_cards else 0
    bot_w = len(slot_sprites) * CARD + max(0, len(slot_sprites) - 1) * GAP if slot_sprites else 0
    content_w = max(top_w, bot_w, CARD)
    board_w = content_w + 2 * MARGIN

    top_section_h = CARD if top_cards else 0
    bot_section_h = (CARD + 18 + 76) if slot_sprites else 0
    divider_gap = 64 if (top_cards and slot_sprites) else 0
    board_h = 2 * MARGIN + top_section_h + divider_gap + bot_section_h

    board = Image.new("RGBA", (board_w, board_h), (30, 31, 36, 255))
    draw = ImageDraw.Draw(board)

    y_cursor = MARGIN
    if top_cards:
        top_x0 = (board_w - top_w) // 2
        for idx, card_img in enumerate(top_cards):
            cx = top_x0 + idx * (CARD + GAP)
            draw_card_frame(draw, cx, y_cursor, CARD, pad=4)
            board.alpha_composite(card_img, (cx, y_cursor))
        y_cursor += CARD

    if top_cards and slot_sprites:
        div_y = y_cursor + divider_gap // 2
        draw.rectangle([MARGIN - 4, div_y, board_w - MARGIN + 3, div_y + 1], fill=(58, 61, 72, 255))
        y_cursor += divider_gap

    if slot_sprites:
        bot_x0 = (board_w - bot_w) // 2
        for idx, sp in enumerate(slot_sprites):
            sx = bot_x0 + idx * (CARD + GAP)
            render_slot_column(board, sp, sx, y_cursor, main_size=CARD)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    board.save(args.out)
    print(f"Rendered visual QA showcase ({board_w}x{board_h}) -> {args.out}")


if __name__ == "__main__":
    main()
