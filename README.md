# Minecraft Jappa Textures — AI Agent Skill & Plugin

<p align="center">
  <img src="assets/logo.svg" width="96" alt="Minecraft Jappa Textures Logo" />
</p>

An AI agent skill and multi-platform plugin that teaches coding and creative agents (**Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor**, and any **Agent Skills**-compatible harness) how to design, prompt, compile, lint, quantize, and visually QA authentic **modern vanilla Minecraft (`1.14+` Jappa style)** `16×16` and `32×32` block and item textures.

![Showcase rendered by render_preview.py](assets/showcase.png)

---

## Why This Skill Exists

When asked for a *"Minecraft pixel art block texture"*, general-purpose LLMs and image models make the same predictable errors:
- **Mixing Item and Block rules:** Putting `1px` dark outlines around natural/tiling blocks (creating ugly grid cages on walls) or applying diagonal top-left cast shadows to rotatable top block faces.
- **2D Indie Sprite habits instead of Jappa clusters:** Using chaotic `1px` salt-and-pepper noise, uniform checkerboard dithering, pillow shading, or parallel `1px` color banding instead of `2–6px` painterly pixel clusters.
- **Muddy value ramps & mixels:** Shading with pure `#000000` / `#FFFFFF` instead of warm-to-cool hue shifting + midtone saturation arcs, or generating fake high-res grids full of inconsistent pixel sizes (*mixels*).

This skill fixes all three problems with **codified Jappa visual rules**, **pre-calibrated hex color ramps**, **two execution pipelines** (deterministic Python pixel matrices + modular English AI image prompts with nearest-neighbor quantization), and a **mandatory closed-loop visual QA renderer** (`3×3` seamless tiling + isometric 3D block + real-scale `32×32` / `64×64` Minecraft inventory slots).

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
│   └── showcase.png                    # Example QA board output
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
        │   ├── render_preview.py       # Renders 3x3 tiling wall, isometric 3D block & beveled MC inventory slots
        │   └── gui_forge.py            # Declarative 256x256 mod container GUI atlas, mockup & Java UV generator
        └── examples/
            ├── sewing_station_spec.json
            └── cryo_alloy_synthesizer_gui.json
```

### Requirements for Helper Scripts
- Python `3.9+` and [`Pillow`](https://pypi.org/project/Pillow/) (`pip install Pillow`)

---

## Installation (Cross-Agent)

Replace `yoksaires/minecraft-jappa-textures` below once pushed to GitHub.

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

# 2. Render the 3D isometric cube, 3x3 tiling test, and multi-scale Minecraft inventory slots:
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
```

---

## License

MIT License — see [LICENSE](LICENSE).
