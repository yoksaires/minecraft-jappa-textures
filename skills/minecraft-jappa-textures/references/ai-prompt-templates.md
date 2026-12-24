# AI Raster Prompt Constructor for Jappa-Style Minecraft Textures

When prompting raster image generators (Flux, Midjourney, Nano Banana / Imagen,
SDXL, GPT-Image), naive prompts fail in four predictable ways:
1. Rendering an **isometric 3D cube** instead of a flat `2D` orthographic tile (or turning flat items like *"stone brick"* into 3D brick blocks).
2. **Silent resolution bloat (`24x24` / `32x32` / `48x48`)**: describing too many tiny details (vents, tiny rivets, louvers, fine cracks) forces the model to shrink pixel cells to fit everything, breaking `16x16` scale.
3. Wrapping tiling blocks in a dark outer cage border or splitting pillar textures into a multi-panel collage.
4. Cross-face drift: generating `*_side` and `*_end` with mismatched pixel density or shifted palettes.

Always compose prompts **in English** by concatenating **4 modular blocks**:
`[A: Projection & Scale Lock] + [B: Jappa Aesthetic DNA] + [C: Archetype & Material Module] + [D: Anti-Slop Negative Constraints]`.

---

## 1. `[A]` Projection & Scale Locks (Choose Exact Target Scale)

### A1 — `16x16` Vanilla Block Tile (Default for `1x1` Blocks)
```text
Flat 2D orthographic square game texture tile, strictly 16x16 oversized chunky macro-pixels upscaled with razor-sharp nearest-neighbor edges (exactly 16 grid cells wide by 16 grid cells tall), front-on zero-perspective view, fills 100% of the square canvas edge-to-edge with zero outer margin, seamless repeatable pattern.
```

### A2 — `32x32` Faithful Block OR Arbitrary `W×H` Multiblock Face (`(16*W) × (16*H)`)
- **For `32x32` Faithful (`1x1` high-detail block):**
  ```text
  Flat 2D orthographic square game texture tile, strictly 32x32 crisp uniform pixel grid upscaled with razor-sharp nearest-neighbor edges (exactly 32 grid cells wide by 32 grid cells tall), front-on zero-perspective view, fills 100% of the square canvas edge-to-edge. Keep internal bevels and outlines crisp 1-pixel wide (not doubled to 2 pixels).
  ```
- **For Any `W×H` Multiblock Face (`2×2`=`32×32`, `3×3`=`48×48`, `4×4`=`64×64`, `3×2`=`48×32` at vanilla `16px/block` density):**
  ```text
  Flat 2D orthographic multiblock front face texture spanning <W>x<H> Minecraft blocks (strictly <16*W>x<16*H> uniform pixel grid at vanilla 16-pixels-per-block density), front-on zero-perspective view filling 100% of the canvas edge-to-edge. Structural seams align cleanly with every 16-pixel vertical and horizontal block split line so the texture slices cleanly into <W*H> individual 16x16 block tiles without mixels.
  ```

---

## 2. `[B]` Jappa Aesthetic DNA + Shared Palette Anchor

For multi-face blocks (`pillar`, `sided_block`), **always paste the exact same
locked hex palette list** into every face prompt:
```text
Modern vanilla Minecraft 1.14+ Jappa pixel art style: painterly chunky pixel clusters (2 to 5 pixels grouped per shape) instead of single-pixel noise, tightly limited 8-10 color ramp [LOCKED PALETTE: #hex1, #hex2, ...], warm-to-cool hue shifting with rich midtone saturation, subtle ambient occlusion in crevices, selective manual anti-aliasing without blurriness.
```

---

## 3. `[C]` Block Archetype Modules (Respect the `16x16` Detail Budget!)

> **16×16 Detail Budget Rule:** For `16x16` blocks, describe **at most 1 main
> structure + 1–2 bold accents**. Never list 5 tiny mechanical details (tiny
> rivets + louvers + latches + oxidation + grates) on one `16x16` face or the
> generator will silently jump to `32x32`+.

- **C1 — Natural / Terrain / Cave Block (`cube_all`, Low Contrast, Omnidirectional AO):**
  ```text
  Material: <e.g., weathered mossy volcanic tuff rock>. Compressed low-to-medium value contrast engineered for large repeating walls. Organic interlocking chunky rock clusters with soft recessed crevices, muted <base color> midtones shifting to cool <shadow color> shadows and subtle warm <highlight color> highlights. Completely borderless outer edges for invisible 3x3 seamless tiling.
  ```
- **C2 — Modular Planks / Bricks / Chiseled Bricks (`cube_all`):**
  ```text
  Material: <e.g., chiseled obsidian bricks>. Strict 16x16 masonry layout: visible recessed 1-pixel brick mortar framing an outer brick border around a bold simplified carved <mob/symbol> relief in the center (using chunky 1-2 pixel strokes, never intricate thin engraving). Cool-toned shadows in mortar crevices, warm top-edge catchlight.
  ```
- **C3 — Pillar Block (`pillar`: Strictly 2 Separate Prompts — `*_side` and `*_end`):**
  - **`*_side`:**
    ```text
    Single seamless vertical pillar side face (like vanilla Minecraft quartz_pillar or purpur_pillar). Simple bold vertical fluted columns (2 to 3 wide flutes across 16 pixels) with <material/glowing cracks>, using the exact locked palette and coarse 16x16 macro-pixel density. Single continuous tile—NOT a split grid or collage of 4 separate panels.
    ```
  - **`*_end`:**
    ```text
    Top/bottom end-cap face of the exact same pillar (like vanilla quartz_pillar_top), matching the exact same 16x16 macro-pixel density and locked hex palette as the side face. Concentric bold square/circular stone border framing a simple central carved ring or glowing core, omnidirectional depth shading.
    ```
- **C4 — Workstation / Cabinet (`sided_block`: Explicit `front`, `side`, `top`, `bottom` Roles):**
  - **`front` / `side` / `top`:**
    ```text
    <front | side | top> face of a crafted <material> workstation/cabinet block (like vanilla Cartography Table or Barrel). Simple bold 16x16 geometry: 2-pixel outer frame rim, 1 primary panel feature (<e.g., double door seam with two bold 2px handles | plain plank panel>), zero tiny micro-vents or microscopic rivets.
    ```
  - **`bottom` (Structural Baseplate Rule):**
    ```text
    Underside bottom face of the same <material> cabinet/workstation (matching vanilla barrel_bottom / crafting_table bottom). Simple flat structural baseplate made of plain planks or a single recessed metal plate with corner bolts—NO glowing core, NO furnace grate, NO complex mechanism.
    ```

---

## 4. `[D]` Anti-Slop Negative Constraints (Blocks)

```text
No 3D cube, no isometric perspective, no background scene, no black outer border frame on tiling blocks, no pillow shading, no uniform checkerboard dithering, no mixels, no half-pixels, NOT 32x32 (unless explicitly requested), NOT 64x64, no microscopic vents or tiny detailed clutter, no split-panel collage or grid of multiple textures, no blurry sub-pixel gradients, no pure #000000 lines.
```

---

## 5. Item Icon Prompts (`item_flat`) + Vanilla Silhouette Anchors

To prevent items from turning into 3D blocks or lopsided shapes, **always state
the closest vanilla Minecraft item silhouette** inside the prompt:

| Item Concept | Vanilla Silhouette Anchor to Include in Prompt |
| :--- | :--- |
| Stone brick, clay bar, ingot | `"flat 2D angled ingot/brick item silhouette matching vanilla minecraft:brick and minecraft:iron_ingot (NOT a 3D stacked brick block)"` |
| Single wooden/bamboo board | `"single flat 2D angled wooden plank/slab item sprite (like a wider minecraft:stick or minecraft:name_tag), NOT a 3D block"` |
| Coin, medallion, token | `"flat front-on circular coin sprite with strictly concentric centered outer rim and inner embossed circle (matching vanilla minecraft:clock / music_disc symmetry)"` |
| Gem, crystal, ruby, heart | `"bold centered faceted gem icon (matching vanilla minecraft:emerald / diamond / amethyst_shard)"` |
| Bottle, flask, potion | `"upright flat 2D glass flask sprite matching vanilla minecraft:glass_bottle silhouette"` |
| Sword, staff, key, multitool, knife | `"crisp 45-degree diagonal tool sprite from bottom-left to top-right matching vanilla minecraft:iron_sword / blaze_rod / shears"` |

### Master Item Prompt Template (`16x16` Default)
```text
Flat 2D Minecraft item icon sprite centered inside a strict 16x16 oversized macro-pixel grid on a solid pure white #FFFFFF background (leaving 1-2 grid cells of empty white margin), upscaled with razor-sharp nearest-neighbor square pixels.
Modern vanilla Minecraft 1.14+ Jappa item style: <item description> using a <insert vanilla silhouette anchor from table above>.
Simple bold 16x16 detail budget (1 primary silhouette + 1-2 chunky accents). Strict top-left directional lighting: warm highlights on upper-left facets, rich saturated midtones, cool hue-shifted shadows on lower-right facets, enclosed in a clean 1-pixel dark hue-shifted colored outline (never pure #000000; any 1-pixel-thin thread/string stays 1px thin without double-sided outlines).
Zero mixels, zero half-pixels, NOT 32x32, NOT 64x64, no 3D isometric block, no pillow shading, no checkerboard dithering, no drop shadow on the white background, no inventory UI slot frame.
```
