# Minecraft Jappa Textures — AI Agent Skill & Plugin

<p align="center">
  <img src="assets/logo.svg" width="96" alt="Minecraft Jappa Textures Logo" />
</p>

An AI agent skill and multi-platform plugin that teaches coding and creative agents (**Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor**, and any **Agent Skills**-compatible harness) how to design, prompt, compile, lint, quantize, and visually QA authentic **modern vanilla Minecraft (`1.14+` Jappa style)** `16×16` / `32×32` block & item textures and `256×256` mod container GUIs.

---

## Generated Showcase Gallery (Prompt → Output)

Every asset below was generated from scratch by an AI agent equipped with this skill, verified by `pixel_forge.py` / `gui_forge.py`, and rendered with `render_preview.py`.

### 1. Custom Workstation Block & Crafting Items (`16×16`)
> **Prompt given to the agent:**
> *"Create a custom Sewing & Embroidery Workstation block (top, front, and side faces matching vanilla Cartography Table / Loom style) and 4 crafting items: piece of fabric, thread spool, brass thimble, and steel sewing needle."*

![Sewing & Embroidery Workstation + 4 Items](assets/showcase.png)

*What the skill enforced:* `4px` overhanging tabletop slab with `1px` cast shadow at `y=4` across all sides, inner mitered wood bevel on top (no outer black cage border), `1px` hue-shifted colored outlines on items, and `1px`-thin unoutlined trailing thread tails.

---

### 2. Complete Custom Wood Family — "Green Wood" Set (12 Vanilla Assets, `16×16`)
> **Prompt given to the agent:**
> *"Generate a complete vanilla-style Green Wood set: log (bark + top rings), stripped log, planks, leaves, sapling, trapdoor, two-block door, door item icon, and sign item icon."*

![Complete 12-Piece Green Wood Set](assets/showcase_green_wood.png)

*What the skill enforced:* Dual harmonized HSV ramps (deep mossy-pine bark `#172624..#709769` + celadon-sage heartwood `#263B32..#AFD09A`), omnidirectional cavity AO on log cross-sections, canonical `4×4px` staggered plank sub-grid, multi-directional `2×2`/`3×2` leaf clusters with translucent sky cutouts, and seamless `16×32` two-block door stiles.

---

### 3. Tech Mod Machine Container GUI (`176×166` Window in `256×256` Sprite Atlas)
> **Prompt given to the agent:**
> *"Generate a tech mod machine container GUI (Cryo-Alloy Synthesizer) in deepslate & gold trim with an amethyst RF/FE energy bar, two input slots, battery slot, furnace flame indicator, glowing progress arrow, gold boss output slot, fluid canister slot, and dual coolant/slag fluid tanks."*

![Tech Mod Machine Container GUI & 256x256 Atlas](assets/showcase_tech_gui.png)

*What the skill enforced (`gui_forge.py`):* Exact `176×166` container bounds at `(0, 0)` with pixel-accurate vanilla player inventory coordinates (`(8, 84)` main `3×9` and `(8, 142)` hotbar `1×9`), non-dithered layered fluid fills with glass scale overlays packed automatically at `x >= 176`, plus an exported JSON manifest of Java `Slot` and `blit` UV coordinates for Fabric / NeoForge.

---

### 4. Custom `32×32` (`2×2` Blocks) In-Game Painting
> **Prompt given to the agent:**
> *"Generate a 32×32 (2×2 blocks) vanilla-style Minecraft painting of an emerald pine forest and mountains at sunset, with a 2px wooden frame."*

![32x32 Minecraft Painting Standalone & On Green Planks Wall](assets/showcase_painting.png)

*What the skill enforced:* `2px` mitered warm wood frame casting a `1px` interior rabbet shadow onto the `28×28` canvas, chunky `2–5px` landscape clusters, warm sunset rim-lighting on the pine canopy, and tight unified palette discipline (`<= 26` colors).

---

## Why This Skill Exists

When asked for a *"Minecraft pixel art block texture"*, general-purpose LLMs and image models make the same predictable errors:
- **Mixing Item and Block rules:** Putting `1px` dark outlines around natural/tiling blocks (creating ugly grid cages on walls) or applying diagonal top-left cast shadows to rotatable top block faces.
- **2D Indie Sprite habits instead of Jappa clusters:** Using chaotic `1px` salt-and-pepper noise, uniform checkerboard dithering, pillow shading, or parallel `1px` color banding instead of `2–6px` painterly pixel clusters.
- **Muddy value ramps & mixels:** Shading with pure `#000000` / `#FFFFFF` instead of warm-to-cool hue shifting + midtone saturation arcs, or generating fake high-res grids full of inconsistent pixel sizes (*mixels*).

---

## Repository Structure

```text
minecraft-jappa-textures/
├── plugin.json                         # Antigravity plugin manifest
├── .claude-plugin/
│   └── plugin.json                     # Claude Code plugin manifest
├── cursor/
│   └── minecraft-jappa-textures.mdc    # Optional Cursor .mdc rule adapter
├── assets/
│   ├── logo.svg                        # Plugin icon
│   ├── showcase.png                    # Example 1: Workstation + 4 items
│   ├── showcase_green_wood.png         # Example 2: 12-piece Green Wood family
│   ├── showcase_tech_gui.png           # Example 3: 256x256 Tech Machine GUI atlas
│   └── showcase_painting.png           # Example 4: 32x32 in-game painting
└── skills/
    └── minecraft-jappa-textures/
        ├── SKILL.md                    # Core progressive-disclosure skill instructions
        ├── references/
        │   ├── jappa-style-rules.md    # Blocks vs. Items, HSV arcs, clustering, anti-banding, sub-grids, MERS/PBR
        │   ├── vanilla-color-ramps.md  # Ready-to-use hue-shifted hex palettes (woods, stones, metals, textiles, dyes)
        │   └── ai-prompt-templates.md  # 4-block modular prompts for Flux, Midjourney, Nano Banana, Imagen, SDXL
        ├── scripts/
        │   ├── pixel_forge.py          # Compiles JSON token matrices -> 16x16/32x32 PNGs + Jappa style linter
        │   ├── quantize_ai_texture.py  # Snaps high-res AI concepts -> true 16x16/32x32 RGBA PNGs + seam check
        │   ├── render_preview.py       # Renders true 30° 3D isometric blocks, 3x3 walls & beveled MC inventory slots
        │   ├── gui_forge.py            # Declarative 256x256 mod container GUI atlas, mockup & Java UV generator
        │   └── verify_textures.py      # Standalone PNG auditor (size, RGBA, palette, noise & tiling seams)
        └── examples/
            ├── sewing_station_spec.json
            └── cryo_alloy_synthesizer_gui.json
```

### Requirements for Helper Scripts
- Python `3.9+` and [`Pillow`](https://pypi.org/project/Pillow/) (`pip install Pillow`)

---

## Installation (Cross-Agent)

### 1. Universal CLI (`npx skills` — Antigravity, Claude Code, Codex, Cursor)
```bash
npx skills add yoksaires/minecraft-jappa-textures
```

### 2. Google Antigravity
- **Global plugin (all workspaces):**
  ```bash
  git clone https://github.com/yoksaires/minecraft-jappa-textures.git ~/.gemini/config/plugins/minecraft-jappa-textures
  ```
  *(Windows PowerShell: `git clone https://github.com/yoksaires/minecraft-jappa-textures.git "$env:USERPROFILE\.gemini\config\plugins\minecraft-jappa-textures"`)*
- **Project-only skill:** copy `skills/minecraft-jappa-textures` into `<your-project>/.agents/skills/minecraft-jappa-textures`.

### 3. Claude Code
- **Global skill:**
  ```bash
  git clone https://github.com/yoksaires/minecraft-jappa-textures.git /tmp/mc-jappa
  cp -r /tmp/mc-jappa/skills/minecraft-jappa-textures ~/.claude/skills/
  ```
- **Or as a project skill:** copy `skills/minecraft-jappa-textures` into `<your-project>/.claude/skills/`.

### 4. OpenAI Codex
- **Global skill:** copy `skills/minecraft-jappa-textures` into `~/.codex/skills/minecraft-jappa-textures` (or `<your-project>/.agents/skills/minecraft-jappa-textures`).

### 5. Cursor
- **Agent Skill:** copy `skills/minecraft-jappa-textures` into `<your-project>/.cursor/skills/minecraft-jappa-textures` (or `.agents/skills/`).
- **Optional `.mdc` Rule trigger:** also copy `cursor/minecraft-jappa-textures.mdc` into `<your-project>/.cursor/rules/` if you want glob-triggered activation whenever `textures/**/*.png` or `pack.mcmeta` files are referenced.

---

## Quick CLI Demo

```bash
# 1. Compile the bundled Sewing Workstation + 4 Items spec and run the Jappa style linter:
python skills/minecraft-jappa-textures/scripts/pixel_forge.py \
  --spec skills/minecraft-jappa-textures/examples/sewing_station_spec.json \
  --out-dir ./demo_out

# 2. Render the 4x2 QA board (3 faces + true 30° 3D isometric cube + multi-scale inventory slots):
python skills/minecraft-jappa-textures/scripts/render_preview.py \
  --top ./demo_out/block/sewing_table_top.png \
  --front ./demo_out/block/sewing_table_front.png \
  --side ./demo_out/block/sewing_table_side.png \
  --items ./demo_out/item/fabric_cloth.png ./demo_out/item/embroidery_thread.png ./demo_out/item/thimble.png ./demo_out/item/sewing_needle.png \
  --out ./demo_out/qa_showcase.png

# 3. Quantize any raw 1024x1024 AI-generated texture concept down to a clean 16x16 asset:
python skills/minecraft-jappa-textures/scripts/quantize_ai_texture.py \
  --input raw_ai_concept.png \
  --output ./demo_out/block/custom_block.png \
  --mode block --size 16 --colors 10 --offset-check ./demo_out/seam_check.png

# 4. Generate a 256x256 Minecraft mod container GUI atlas + active mockup + Java Slot/blit UV JSON:
python skills/minecraft-jappa-textures/scripts/gui_forge.py \
  --spec skills/minecraft-jappa-textures/examples/cryo_alloy_synthesizer_gui.json \
  --out-dir ./demo_out/gui

# 5. Audit any existing folder of Minecraft PNGs (native 16x16, RGBA, palette, tiling):
python skills/minecraft-jappa-textures/scripts/verify_textures.py --path ./demo_out --size 16
```

---

## License

MIT License — see [LICENSE](LICENSE).
