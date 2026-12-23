---
name: minecraft-jappa-textures
description: >-
  Create, critique, post-process, and write AI generation prompts for authentic
  modern vanilla Minecraft (1.14+ Jappa style) 16x16 and 32x32 block and item
  textures. Use when the user asks for custom Minecraft block or item pixel-art
  textures, resource-pack sprites, vanilla-faithful texture prompts, AI raster
  downscaling/quantization to 16x16, or visual review of Minecraft textures.
---

# Minecraft Jappa-Style Texture Skill

Produce game-ready Minecraft block and item textures that match Mojang's modern
post-1.14 visual language established by Jasper Boerstra (**Jappa**), avoiding
generic 2D indie pixel-art mistakes (mixels, cage-grid borders on blocks,
checkerboard dithering, pillow shading, and muddy black/white value ramps).

## Scope & Routing

- **Use when:** generating `16x16` (or `32x32` faithful) block faces and item
  icons, writing prompts for external or built-in AI image generators, converting
  high-res AI concepts into pixel-perfect Minecraft PNGs, or critiquing custom
  textures against vanilla standards.
- **Pair with (if installed):** `minecraft-resource-pack` or `minecraft-modding`
  when wiring finished `.png` files into `pack.mcmeta`, `blockstates/`, or
  `models/` JSONs. Do not use this skill for high-res promotional banners or
  non-pixel splash art.

---

## Core Non-Negotiables (Read First)

Before drawing a single pixel or writing a prompt, enforce the split between
**Blocks** and **Items** (full details in [Jappa Style Rules](./references/jappa-style-rules.md)):

1. **Blocks vs. Items are NOT interchangeable:**
   - **Blocks (`16x16` opaque tiles):** Fill 100% of the canvas edge-to-edge.
     **Never** wrap natural or continuous building blocks (stone, dirt, ores,
     planks, bricks) in a `1px` dark outer border—that creates a harsh grid cage
     on walls. Only crafted framed/workstation blocks use a `1px` *inner bevel*
     or recessed groove.
   - **Items (`16x16` RGBA sprites):** Centered on a transparent background with
     `1–2px` margin, enclosed in a **`1px` dark hue-shifted colored outline**
     (never pure `#000000`), lit strictly from the **top-left**. Thin `1px`
     strings, threads, or wires must **not** be outlined on both sides (leave
     them `1px` thin using saturated dark color pixels).
2. **Lighting depends on block face orientation:**
   - Fixed vertical faces (`front`/`side` of workstations, furnaces, bookshelves)
     use top-down / slight top-left lighting (e.g., a `4px` tabletop overhang
     casting a `1px` dark shadow row at `y=4`).
   - Top/bottom faces (`up`/`down`) and randomly rotated natural blocks use
     **depth/cavity Ambient Occlusion** (crevices dark, raised clusters bright)
     so rotation never breaks lighting direction.
3. **Pixel Clusters + Hue/Saturation Ramps:**
   - Paint with `2–6px` intentional clusters, never single-pixel salt-and-pepper
     noise or uniform checkerboard dithering.
   - Shift highlights warmer (toward yellow/cream, lower saturation), peak
     saturation in the midtones, and shift shadows cooler (toward blue, indigo,
     plum, or cool espresso). Avoid pure `#000000` and `#FFFFFF`.

---

## Execution Modes

Choose the mode that matches the user's request and available host tools:

### Mode A — Code-Driven `16x16` Pixel Forge (Default for Exact Game PNGs)

Use when the deliverable is an actual `16x16` (or `32x32`) game-ready `.png`
asset with **zero mixels**, or when built-in raster image generation is
unavailable/unreliable.

1. Read [Jappa Style Rules](./references/jappa-style-rules.md) and pick or adapt
   hue-shifted palettes from [Vanilla Color Ramps](./references/vanilla-color-ramps.md).
2. Write a JSON spec containing named RGBA hex ramps and `16x16` space-separated
   token rows (`.` for transparent pixels on items), then compile and lint it
   with [`scripts/pixel_forge.py`](./scripts/pixel_forge.py):
   ```bash
   python scripts/pixel_forge.py --spec spec.json --out-dir ./output_textures
   ```
3. Resolve any warnings reported by the built-in Jappa linter (pure black/white,
   excessive single-pixel noise, accidental outer border cage on tiling blocks,
   or palette bloat).

### Mode B — AI Image Prompting & High-Res Quantization

Use when the user asks for text-to-image prompts (Midjourney, Flux, Imagen,
Nano Banana, SDXL) OR wants an AI-generated concept converted into a clean
`16x16` sprite.

1. Read [AI Prompt Templates](./references/ai-prompt-templates.md) and assemble
   the 4-part prompt (`Projection & Grid Lock` + `Jappa DNA` + `Material Module`
   + `Anti-Slop Negative Constraints`). Always write image prompts in English.
2. If generating the image directly via a host image tool, pass the raw high-res
   output through [`scripts/quantize_ai_texture.py`](./scripts/quantize_ai_texture.py)
   to align cells, strip solid item backgrounds, quantize the palette to `8–12`
   colors, and downscale via cell-median / Nearest-Neighbor without blur:
   ```bash
   # For a seamless block tile:
   python scripts/quantize_ai_texture.py --input raw_block.png --output block.png --mode block --size 16 --colors 10 --offset-check check_seams.png

   # For an isolated item sprite on a light/solid background:
   python scripts/quantize_ai_texture.py --input raw_item.png --output item.png --mode item --size 16 --colors 10
   ```

### Mode C — Mod Container `256x256` GUI Atlas Forge (`scripts/gui_forge.py`)

Use when the user asks for a custom Minecraft machine or container GUI texture
(`176x166` window packed inside a `256x256` sprite sheet for Fabric / NeoForge
`AbstractContainerScreen`):

1. Author a JSON GUI spec declaring the Jappa theme (`industrial_steel`,
   `deepslate_copper`, or `vanilla_stone`), machine `slots` (using exact Java
   `Slot(x, y)` coordinates), `energy_bars`, `fluid_tanks`, `burn_indicators`,
   `progress_arrows`, and `status_leds` (see [`examples/cryo_alloy_synthesizer_gui.json`](./examples/cryo_alloy_synthesizer_gui.json)).
2. Compile the `256x256` atlas, active in-game mockup, QA showcase board, and
   exact Java `Slot` + `blit` UV coordinate manifest via [`scripts/gui_forge.py`](./scripts/gui_forge.py):
   ```bash
   python scripts/gui_forge.py --spec machine_gui.json --out-dir ./output_gui
   ```
3. Visually inspect `<name>_qa_board.png` to verify zero slot overlaps and clean
   widget packing in `x >= 176`.

---

## Mandatory Visual QA Loop

Never deliver a generated or quantized texture blind. Always render a visual QA
sheet using [`scripts/render_preview.py`](./scripts/render_preview.py) and
inspect the resulting image with your file-viewing / vision tool:

```bash
# Workstation / multi-face block + items showcase:
python scripts/render_preview.py \
  --top output_textures/block/my_table_top.png \
  --front output_textures/block/my_table_front.png \
  --side output_textures/block/my_table_side.png \
  --items output_textures/item/tool_a.png output_textures/item/mat_b.png \
  --out qa_showcase.png

# Single cube_all block (renders 3x3 seamless wall + isometric 3D cube):
python scripts/render_preview.py --block output_textures/block/custom_ore.png --out qa_ore.png
```

### Self-Critique Checklist on `qa_showcase.png`

- **3×3 Tiling Wall:** Do block seams disappear, or is there an obvious grid cross / repeating dark frame?
- **32×32 & 64×64 Inventory Slots:** Is every item's silhouette unmistakable at tiny real-game scale, or did an outline merge into a blob?
- **Anti-Banding & Clusters:** Are shading steps broken into asymmetric clusters rather than parallel `1px` contour stripes?
- **Thin Elements:** Are threads, strings, or needle tips crisp (`1–2px`) rather than bloated by thick outlines?

If any check fails, adjust the token matrix or re-quantize and re-render before
presenting the final assets.
