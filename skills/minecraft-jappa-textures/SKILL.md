---
name: minecraft-jappa-textures
description: >-
  Create, critique, validate, post-process, and write AI generation prompts for
  authentic modern vanilla Minecraft (1.14+ Jappa style) 16x16, 32x32, and
  multiblock textures plus 256x256 mod container GUIs. Use when the user asks
  for custom Minecraft block or item pixel-art textures, resource-pack sprites,
  vanilla-faithful texture prompts, AI raster downscaling/quantization, or
  visual/technical QA of Minecraft PNG textures.
---

# Minecraft Jappa-Style Texture Skill

Produce game-ready Minecraft block, item, multiblock, and container GUI textures
that match Mojang's modern post-1.14 visual language established by Jasper
Boerstra (**Jappa**), avoiding generic 2D indie pixel-art mistakes (mixels,
cage-grid borders on blocks, checkerboard dithering, pillow shading, accidental
`32x32` over-detailing on `16x16` assets, and muddy black/white value ramps).

## Scope & Routing

- **Use when:** generating `16x16`, `32x32`, or multiblock (`2x2 = 32x32`,
  `3x3 = 48x48`) block faces, item icons, `256x256` mod container GUIs, writing
  prompts for external or built-in AI image generators, converting high-res AI
  concepts into pixel-perfect Minecraft PNGs, or auditing existing PNGs.
- **Pair with (if installed):** `minecraft-resource-pack` or `minecraft-modding`
  when wiring finished `.png` files into `pack.mcmeta`, `blockstates/`, or
  `models/` JSONs.

---

## Step 0: Brief Disambiguation & Output Contract (Mandatory Before Generating)

Before drawing or prompting, resolve ambiguity and lock the **Asset Archetype**,
**Scale Mode**, and **Shared Palette**:

### 1. Asset Archetype Contract (Zero Ambiguity)
- **`item_flat`**: 1 centered sprite on transparent (or solid `#FFFFFF` for
  raster AI) background, `1px` dark hue-shifted colored outline, lit strictly
  from top-left. **Never** render an item as a 3D isometric cube. When the user
  gives a short ambiguous name (e.g., *"stone brick"*, *"bamboo plank"*,
  *"coin"*), explicitly map it to a vanilla silhouette anchor (`minecraft:brick`
  / `iron_ingot`, single plank/stick, concentric flat coin) or ask 1 brief
  clarifying line before generating.
- **`cube_all`**: 1 seamless `16x16` (or `32x32`) tile applied to all 6 faces.
  **Never** add an outer `1px` dark border frame.
- **`pillar`**: Strictly 2 separate textures (`*_side` + `*_end`). **Never**
  glue multiple variants or panels into one collage image unless the user
  explicitly requests a sprite sheet/atlas.
- **`sided_block` / `workstation`**: Explicit named faces (`front`, `side`,
  `top`, `bottom`). Follow vanilla architectural roles: `top`/`front` carry the
  focal details; **`bottom`** of cabinets, barrels, and tables must be a simple
  flat plank or riveted baseplate (like `barrel_bottom` / `oak_planks`), **not**
  a glowing furnace core or intricate grate.
- **`chiseled_bricks`**: Must preserve a readable brick/stone outer border framing
  the central carved mob/symbol relief.

### 2. Three Explicit Scale & Detail-Budget Modes
Do not blindly ban `32x32`—match the user's intended scale and enforce the
corresponding **Detail Budget** (so raster image generators do not silently
shrink pixel size to cram too many tiny details):

| Mode | Target Size | Detail Budget & Pixel Rules |
| :--- | :--- | :--- |
| **`16x16` Vanilla (Default)** | `16×16` per `1×1` block or item | **1 primary shape + 1–2 large accents** max. Strip micro-details (tiny rivets, fine vents, dense louvers) before prompting raster models; enforce `NOT 32x32, chunky oversized macro-pixels`. |
| **`32x32` Faithful / HD Mod** | `32×32` per `1×1` block or item | Only when explicitly requested. Follow Compliance/Faithful `32x32` rules: keep outlines **`1px` crisp** (do not double to `2px`), allow medium mechanical details, enforce `NOT 64x64`. |
| **`Multiblock` (`W×H` blocks)** | `(W×16) × (H×16)` (e.g. `2×2`=`32×32`, `3×3`=`48×48`, `4×4`=`64×64`, `3×2`=`48×32`) | Uses **vanilla `16px/block` density** (or `32px/block` for 32x packs) scaled linearly by block count! Whenever a user specifies a `W×H` multiblock, compute exact pixel dimensions `(W*base) × (H*base)` and align structural seams along every `16px` sub-block boundary so it slices cleanly into `W×H` individual `16×16` tiles without mixels. |

### 3. Cross-Face Palette & Scale Lock + Batching
- **Multi-face blocks (`pillar`, `sided_block`):** Before generating face 1,
  write a compact **Anchor Spec** listing the exact face filenames, `6–10` exact
  HEX colors, target pixel density (`16x16` or `32x32`), and shared rim width,
  then repeat that exact palette verbatim for every face so `side` and `end`
  never drift in color or pixel size.
- **Large lists (`> 4` textures):** First output a short filename/archetype plan,
  generate in **batches of 4**, and track a compact `done / remaining` checklist.

---

## Core Visual Non-Negotiables

Full color/shading theory is in [Jappa Style Rules](./references/jappa-style-rules.md):

1. **Blocks vs. Items:** Natural/tiling blocks fill 100% edge-to-edge with zero
   outer border; crafted framed blocks use a `1px` *inner bevel*. Items have a
   `1px` colored outline, except `1px`-thin threads/strings which stay `1px`
   unoutlined.
2. **Orientation-Safe Lighting:** Fixed vertical faces (`front`/`side`) use
   top-down / top-left lighting (`4px` tabletop overhang casting a `1px` shadow
   at `y=4`). Top/bottom faces and randomly rotated blocks use omnidirectional
   depth/cavity Ambient Occlusion.
3. **Clusters + HSV Arc:** Paint with `2–6px` intentional clusters, never random
   single-pixel dust or uniform checkerboard dithering. Highlights shift warmer
   (lower saturation), midtones hit peak saturation, shadows shift cooler
   (blue/indigo/plum/espresso). Avoid pure `#000000` and `#FFFFFF`.

---

## Execution Modes (Detect Host Capabilities)

### Mode A — Code-Driven Pixel Forge (When Python Is Available — Exact PNGs)

1. Pick or adapt hue-shifted palettes from [Vanilla Color Ramps](./references/vanilla-color-ramps.md).
2. Author a JSON spec (`16x16` or `32x32` space-separated token rows) and compile
   + lint via [`scripts/pixel_forge.py`](./scripts/pixel_forge.py):
   ```bash
   python scripts/pixel_forge.py --spec spec.json --out-dir ./output_textures
   ```

### Mode B — AI Raster Prompting + Quantize Pipeline

1. Read [AI Prompt Templates](./references/ai-prompt-templates.md) and assemble
   the 4-part English prompt (`Projection & Scale Lock` + `Jappa DNA` +
   `Archetype/Material Module` + `Anti-Slop Negative Constraints`), respecting
   the active Scale Mode's Detail Budget.
2. **If Python is available:** downscale and clean every generated raster with
   [`scripts/quantize_ai_texture.py`](./scripts/quantize_ai_texture.py):
   ```bash
   python scripts/quantize_ai_texture.py --input raw_block.png --output block.png --mode block --size 16 --colors 10 --offset-check check_seams.png
   python scripts/quantize_ai_texture.py --input raw_item.png --output item.png --mode item --size 16 --colors 10
   ```
3. **If running in Chat-Only / Mobile mode (no local Python scripts):**
   - Never claim an upscaled raster output is a verified native `16x16` PNG.
   - Perform the **Honest Visual Self-Audit** below before presenting the image,
     and remind the user when final nearest-neighbor `16x16` export/quantization
     is needed for resource-pack drop-in.

### Mode C — Mod Container `256x256` GUI Atlas Forge (`scripts/gui_forge.py`)

Author a declarative JSON GUI spec (see [`examples/cryo_alloy_synthesizer_gui.json`](./examples/cryo_alloy_synthesizer_gui.json))
and compile the `256x256` atlas, `176x166` active preview, QA board, and exact
Java `Slot`/`blit` UV manifest:
```bash
python scripts/gui_forge.py --spec machine_gui.json --out-dir ./output_gui
```

---

## Mandatory Verification & Visual QA Loop

### 1. Automated PNG Validation (When Python Is Available)
Run [`scripts/verify_textures.py`](./scripts/verify_textures.py) on any generated,
quantized, or external PNG folder, and render the visual QA sheet with
[`scripts/render_preview.py`](./scripts/render_preview.py):

```bash
python scripts/verify_textures.py --path ./output_textures --size 16
python scripts/render_preview.py --block ./output_textures/block/custom_ore.png --out qa_ore.png
python scripts/render_preview.py \
  --top ./output_textures/block/table_top.png \
  --front ./output_textures/block/table_front.png \
  --side ./output_textures/block/table_side.png \
  --items ./output_textures/item/tool_a.png \
  --out qa_table.png
```

### 2. Honest Visual Self-Audit (Required in ALL Modes — Including Chat-Only / Mobile)
Before presenting textures, inspect every image against these 5 gates:
1. **True Grid Density & Mixels:** Count pixel cells across one edge—did a
   `16x16` request silently turn into `24x24` or `32x32`, or leave half-pixel
   mixels? If yes, simplify the detail budget and regenerate (or state honestly
   that it needs downscaling).
2. **Archetype Accuracy:** Did an item accidentally render as a 3D isometric
   block? Did a cabinet `bottom` turn into a furnace core? Did a `pillar` turn
   into a 4-panel collage?
3. **Symmetry & Geometry:** On coins, rings, and circular runes, are inner and
   outer circles concentric?
4. **Cross-Face Consistency:** Do `side`, `end`, `top`, and `bottom` share the
   exact same pixel size and hue ramp?
5. **Tiling & Tiny-Scale Readability:** On `cube_all` blocks, check `3x3` for
   seams/stripes; on items, verify the silhouette reads clearly at `32x32`.
