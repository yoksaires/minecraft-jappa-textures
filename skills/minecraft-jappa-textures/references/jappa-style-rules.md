# Modern Vanilla Minecraft Texture Rules (1.14+ Jappa Style)

This reference codifies the visual rules used by Mojang Art Director **Jasper
Boerstra (Jappa)** from the 1.14 Texture Update through modern releases (including
*Vibrant Visuals* PBR/MERS compatibility) and formalized by the Blockbench &
vanilla-faithful resource pack communities.

---

## 1. How Minecraft Block Textures Differ from Standard 2D Pixel Art

| Dimension | Standard 2D Indie Pixel Art | Minecraft Block Texture (Jappa Style) |
| :--- | :--- | :--- |
| **Primary Role** | Standalone sprite/illustration with a focal point | Seamlessly repeating 3D surface material |
| **Composition** | Central focal silhouette | Even visual weight across the entire `16x16` tile (except workstation fronts) |
| **Fundamental Unit** | `1px` line-art + flat fills + dithering | **Painterly pixel clusters** (`2–6px` organic shapes) without black line-art |
| **Canvas Edges** | Closed silhouette or framed tile | Open clusters wrapping seamlessly across edges (`x=0 <-> x=15`, `y=0 <-> y=15`) |
| **Value Contrast** | High contrast to separate sprite from background | **Compressed contrast** on common blocks; high contrast reserved for ores/accents |
| **Anti-Aliasing** | Either razor-raw or heavy dithering | Sparse, deliberate `1px` buffer shades at cluster junctions (never blurry) |

> **Historical Lesson (Texture Update Beta v2 → v3):** In Beta v2, Jappa applied
> heavy traditional pixel-art anti-aliasing, which players rejected as "blurry"
> and "soapy" at `16x16`. In Beta v3 (and final 1.14), he pulled back AA to keep
> cluster edges crisp and flat-planed while retaining soft cohesive palettes.

---

## 2. Blocks vs. Items: Never Mix Their Rules

### Block Texture Rules (`assets/<ns>/textures/block/*.png`)
1. **No Outer `1px` Cage Border on Tiling Blocks:** Natural blocks (stone, dirt,
   sand, ores, leaves) and continuous structural blocks (planks, bricks) must
   **never** have a dark `1px` border around the `16x16` perimeter.
2. **Inner Bevels on Framed Blocks:** Manufactured singular blocks (Iron Block,
   Note Block, Chiseled Stone, Barrel, Workstations) use **directional bevels**
   (warm highlight on top/left rim, cool shadow on bottom/right rim) or an
   interior groove inset `1–2px` from the edge.
3. **Orientation-Safe Lighting:**
   - **`up`/`down` faces & randomly rotated blocks** (`stone`, `dirt`, `sand`,
     `netherrack`): Use **Ambient Occlusion / Cavity Shading** (crevices are
     dark, raised cluster centers/upper rims are slightly lighter). Strong
     diagonal cast shadows break when Minecraft randomly rotates blockstates by
     `90°/180°/270°`.
   - **Fixed vertical faces** (`furnace_front`, `crafting_table_front`, `loom`):
     Light comes from **top / top-left**. Horizontal overhangs (such as a `4px`
     tabletop slab at `y=0..3`) cast a `1px` dark shadow directly underneath
     (`y=4`).

### Item Icon Rules (`assets/<ns>/textures/item/*.png`)
1. **Canvas Fit:** Centered inside `16x16` RGBA with `1–2px` transparent margin
   where possible (long diagonal tools like swords, sticks, or needles may span
   corner-to-corner from `(1,14)` to `(14,1)`).
2. **`1px` Colored Outline:** Wrap solid item silhouettes in a `1px` dark
   **hue-shifted** outline matching the local material (dark umber for wood/cloth,
   deep indigo-slate for iron/steel, dark plum-burgundy for crimson, deep bronze
   for gold/brass). Never use flat `#000000`.
3. **The `1px` String / Thread Exception:** Ultra-thin `1px` strands (bowstrings,
   fishing lines, loose thread tails, plant tendrils) must **not** be wrapped in
   a `1px` outline on both sides—doing so bloats a `1px` thread into a `3px` bar.
   Draw `1px` strands directly with saturated mid-to-dark material pixels.
4. **Strict Top-Left Light Source & Anti-Pillow-Shading:** Concentrating bright
   speculars on upper-left facets and cool shadows on lower-right facets creates
   instant 3D volume. Never shade symmetrically from the center outward.

---

## 3. Color Theory: Hue Shifting + The Saturation Arc

Never build a ramp by simply lowering `V` (adding black) or raising `V` (adding
white)—that yields chalky highlights and muddy grey shadows.

Follow Jappa's **HSV Arc**:
- **Highlights:** Increase Value + shift Hue **warmer** (toward yellow/peach/ice) + **decrease Saturation**.
- **Midtones & Light-to-Shadow Transitions:** **Peak Saturation** lives here. A
  richly saturated mid-shadow transition keeps wood, metal, cloth, and stone
  looking vibrant rather than plastic or dusty.
- **Deep Shadows / Outlines:** Decrease Value + shift Hue **cooler** (toward
  blue, indigo, violet, or cool espresso) + **moderately decrease Saturation**.
- **No Pure Extremes:** Keep darkest pixels around `V = 10%–22%` and brightest
  speculars around `V = 88%–97%` (reserve `#FFFFFF` only for extreme emissive
  cores like soul fire or lightning).

---

## 4. Pixel Discipline: Clusters, Anti-Banding, Mixels, and Modular Grids

1. **Zero Mixels:** Every pixel must sit strictly on the `16x16` grid (`1 pixel =
   6.25 cm` in-world). Never mix `32x32` details inside a `16x16` pack.
2. **Clustered Shapes (`2–6px`):** Group pixels into readable directional blobs
   (horizontal grain for planks/bark, rounded pebbles for cobblestone, angular
   facets for crystals/ores). Eliminate orphan `1px` noise dust except on
   explicitly granular materials (sand, gravel, concrete powder) or sparse
   metallic dimples.
3. **Anti-Banding:** Banding occurs when two or more `1px`-thick shading lines
   hug the same contour in parallel ("topographical map" or "staircase ribbon"
   effect). Fix banding by varying cluster thickness—let the base midtone span
   `3–5px`, break the shadow into asymmetric pockets, and place speculars only
   at sharp turning points.
4. **Large Surface Contrast Law:**
   - **High-frequency world/wall blocks** (stone, deepslate, dirt, planks, bricks):
     Keep total brightness delta (`max L - min L`) tight (`~25%–42%`) so large
     walls read smoothly from 30 blocks away and survive `8x8` / `4x4` mipmapping.
   - **Accent / Rare / Functional blocks** (ores, chiseled blocks, workstations,
     lamps): Push local contrast (`~45%–70%`) on the focal motif against a calm
     base material so players spot them immediately.
5. **Canonical `16x16` Architectural Sub-Grids:**
   - **Planks:** `4` horizontal boards, each **`4px` tall** (`3px` wood face +
     `1px` recessed seam), with staggered vertical joints.
   - **Large Bricks (Stone Bricks):** `2` rows of **`8px` height** (`y=7` and
     `y=15` mortar lines), vertical mortar offset by `8px` between rows.
   - **Small Bricks (Clay/Nether Bricks):** `4` rows of **`4px` height**,
     staggered by `4px` or `8px`.
   - **Workstations (Crafting / Cartography / Loom / Smithing):** `4px` top slab
     overhang (`y=0..3`), `1px` cast shadow (`y=4`), `11px` lower cabinet/legs
     (`y=5..15`) with tools or materials hung on vertical paneling.
6. **Vibrant Visuals (MERS / PBR) Readiness:** Keep base albedo textures free of
   giant painted-on white diagonal mirror streaks; encode tactile crevices and
   local bevel highlights in albedo so optional `MERS` maps (*Metalness, Emissive,
   Roughness, Subsurface Scattering*) can drive real reflections cleanly.
