# AI Raster Prompt Constructor for Jappa-Style Minecraft Textures

When prompting raster image generators (Flux, Midjourney, Nano Banana / Imagen,
SDXL, GPT-Image), naive prompts like `"Minecraft pixel art block texture"` fail
in three predictable ways:
1. The model renders an **isometric 3D cube** instead of a flat `2D` orthographic tile.
2. The model invents **mixels** (inconsistent pixel sizes or a `64x64`+ grid with blurry gradients).
3. The model wraps blocks in a dark frame with **pillow shading** in the center.

Always compose prompts **in English** by concatenating **4 modular blocks**:
`[A: Projection & Grid Lock] + [B: Jappa Aesthetic DNA] + [C: Asset-Type Module] + [D: Anti-Slop Negative Constraints]`.

---

## 1. Master Prompt Formula — Block Textures (`16x16` Full-Canvas Tiles)

### `[A]` Projection & Grid Lock (Blocks)
```text
Flat 2D orthographic square game texture tile, strict 16x16 pixel grid upscaled with razor-sharp nearest-neighbor pixel edges, front-on zero-perspective surface view, fills 100% of the square canvas edge-to-edge with zero outer margin, seamless repeatable pattern.
```

### `[B]` Jappa Aesthetic DNA (Blocks)
```text
Modern vanilla Minecraft 1.14+ Jappa pixel art style: painterly chunky pixel clusters (2 to 5 pixels grouped per shape) instead of single-pixel noise, tightly limited 8-12 color ramp, warm-to-cool hue shifting with rich midtone saturation, subtle ambient occlusion in crevices, selective manual anti-aliasing without blurriness, balanced visual weight across the tile.
```

### `[C]` Material & Structure Modules (Choose One)

- **C1 — Natural / Terrain / Cave Block (Low Contrast, Omnidirectional AO):**
  ```text
  Material: <e.g., weathered mossy volcanic tuff rock>. Compressed low-to-medium value contrast engineered for large repeating walls without eye strain. Organic interlocking rock clusters with soft recessed crevices, muted <base color> midtones shifting to cool <cool shadow color> shadows and subtle warm <warm highlight color> highlights. Completely borderless outer edges for invisible 3x3 seamless tiling.
  ```
- **C2 — Modular Planks / Bricks / Tiles (Strict Sub-Grid Math):**
  ```text
  Material: <e.g., carved deep-slate dungeon bricks>. Strict modular layout divided into <4 horizontal rows of 4 pixels | 2 horizontal rows of 8 pixels> with staggered vertical joints. Recessed 1-pixel cool-toned mortar lines, each brick face shaded with a subtle warm top-edge highlight and cool bottom-edge shadow to suggest tactile bevel depth without framing the outer canvas perimeter.
  ```
- **C3 — Ore / Inlaid Crystal Block (Calm Base + High-Contrast Accent Clusters):**
  ```text
  Material: <e.g., raw amber crystal ore embedded in vanilla grey stone>. Calm low-contrast clustered stone base paired with 4 to 5 asymmetric chunky ore vein clusters placed organically away from the extreme canvas borders. High local contrast on the ore clusters only: deep cool shadow sockets, saturated midtones, and crisp 1-2 pixel warm specular highlights on upper-left facets.
  ```
- **C4 — Workstation / Functional Block Face (Inner Bevel or 4px Overhang):**
  ```text
  Material: <e.g., front face of a wooden tailor workstation matching Cartography Table and Loom aesthetics>. Top 4 pixel rows form an overhanging wooden tabletop slab with a crisp 1-pixel dark cast shadow row directly underneath; lower 11 pixel rows show vertical wood paneling with mounted <specific tools/details>. Distinct material color ramps for wood, metal, and cloth.
  ```

### `[D]` Anti-Slop Negative Constraints (Blocks)
```text
No 3D cube, no isometric perspective, no background scene, no black outer border frame, no pillow shading, no uniform checkerboard dithering, no mixels, no blurry sub-pixel gradients, no pure #000000 black lines, no lens flare.
```

---

## 2. Master Prompt Formula — Item Icons (`16x16` Isolated Sprites)

Items require **isolated solid-white backgrounds** (for clean alpha extraction via
`scripts/quantize_ai_texture.py --mode item`), a **`1px` dark colored outline**,
and **strict top-left lighting**.

```text
Flat 2D Minecraft item icon sprite centered inside a strict 16x16 pixel grid on a solid pure white #FFFFFF background (leaving 1-2 grid cells of empty white margin), upscaled with razor-sharp nearest-neighbor square pixels.
Modern vanilla Minecraft 1.14+ Jappa item style: <describe item subject, silhouette orientation, and 2-3 material parts>.
Shaded with a strict top-left directional light source: crisp warm highlights on upper-left facets, rich saturated midtones, cool hue-shifted shadows on lower-right facets, enclosed in a clean 1-pixel dark hue-shifted colored outline (never pure #000000 black; if any 1-pixel-thin string or thread tail is present, keep that strand 1 pixel thin without double-sided dark outlines).
Zero mixels, no pillow shading, no uniform checkerboard dithering, no drop shadow on the white background, no inventory UI slot frame, no 3D background.
```

---

## 3. Post-Generation Cleanup Rule

Because diffusion/autoregressive image models output high-resolution rasters
(typically `1024x1024`) where simulated pixel cells jitter by `1–4` screen pixels,
**always** run [`scripts/quantize_ai_texture.py`](../scripts/quantize_ai_texture.py)
on the generated image to snap cells to a true `16x16` (or `32x32`) grid, lock
the palette to `8–12` clean colors, strip item backgrounds to RGBA, and inspect
`--offset-check` seams before delivering.
