# Vanilla-Faithful Jappa Color Ramps (Hex Reference)

Use these pre-calibrated hue-shifted and saturation-shifted color ramps directly
in [`scripts/pixel_forge.py`](../scripts/pixel_forge.py) specs, or shift their
base midtone hue while preserving the value/saturation curve.

Every ramp goes from **`0` (deepest shadow / item outline)** to **`5` or `6`
(top-left specular highlight)** with zero pure `#000000` or `#FFFFFF`.

---

## 1. Woods

### Spruce / Warm Workbench Wood (Cartography Table, Barrel, Loom)
- `w0`: `#2A1A18` — Deep crevice / under-lip cast shadow (cool dark umber-plum)
- `w1`: `#3E271F` — Item outline / deep plank seam
- `w2`: `#553627` — Shadow wood / lower-right bevel
- `w3`: `#704931` — Core rich spruce midtone (peak warmth)
- `w4`: `#895D3E` — Lit wood grain cluster
- `w5`: `#A4754F` — Upper-left bevel highlight
- `w6`: `#BF8F63` — Crisp corner catchlight

### Oak / Classic Crafting Planks
- `o0`: `#3D291A` — Deep oak outline / cavity
- `o1`: `#5E4228` — Plank seam shadow
- `o2`: `#7D5A36` — Shaded oak grain
- `o3`: `#A27849` — Base oak midtone
- `o4`: `#B88E58` — Warm lit oak cluster
- `o5`: `#CFA66B` — Top edge bevel highlight
- `o6`: `#E3BE82` — Pale honey corner specular

---

## 2. Stones & Earth

### Overworld Stone (Low-Contrast Tiling Base — Large Surface Safe)
- `st0`: `#4A4952` — Deep stone crevice (cool slate-violet)
- `st1`: `#5E5E66` — Shaded rock pocket
- `st2`: `#73747A` — Core stone mid-dark
- `st3`: `#84858A` — Base stone midtone
- `st4`: `#969799` — Soft lit rock cluster
- `st5`: `#A8A9A6` — Warm limestone micro-highlight

### Deepslate / Basalt (Cool Charcoal-Indigo Shift)
- `ds0`: `#1F1F29` — Deep fracture / outline
- `ds1`: `#2E2E3B` — Dark slate shadow
- `ds2`: `#3F404F` — Core deepslate mid-dark
- `ds3`: `#515363` — Base slate midtone
- `ds4`: `#666978` — Lit cleavage ridge
- `ds5`: `#7E828F` — Crisp top bevel highlight

---

## 3. Metals

### Iron / Steel / Silver (Tools, Needles, Shears, Hinges)
- `s0`: `#24293A` — `1px` item outline / deep rivet socket (indigo-steel)
- `s1`: `#455069` — Cool steel shadow
- `s2`: `#6F7D97` — Mid slate-silver
- `s3`: `#A5B3C9` — Bright brushed silver
- `s4`: `#DEE8F5` — Razor top-left ice-white specular

### Brass / Antique Gold / Thimble Metal
- `b0`: `#38211D` — `1px` item outline (deep bronze-plum)
- `b1`: `#623B29` — Cool shadow bronze
- `b2`: `#8E5B34` — Mid-dark antique brass / shaded dimple
- `b3`: `#BD8344` — Rich golden-brass midtone (peak saturation)
- `b4`: `#E1B15F` — Bright warm gold
- `b5`: `#F8E092` — Pale lemon-cream specular cluster

### Copper (Vanilla Trial Chambers / Cut Copper)
- `c0`: `#47221E` — Deep copper seam / outline
- `c1`: `#75392D` — Cool burnt-sienna shadow
- `c2`: `#9E533B` — Shaded hammered copper
- `c3`: `#C46E4B` — Core copper midtone
- `c4`: `#E08A5E` — Lit warm copper facet
- `c5`: `#F2AC7E` — Top-left peach-copper highlight

---

## 4. Textiles, Dyes & Organic Accents

### Woven Linen / Wool / Parchment
- `f0`: `#44302F` — `1px` fabric outline (warm dark mauve-umber)
- `f1`: `#745B56` — Deep cloth fold shadow
- `f2`: `#9E8479` — Soft cloth mid-shadow
- `f3`: `#C6AE9B` — Base woven linen midtone
- `f4`: `#E2D0BB` — Lit cream cloth cluster
- `f5`: `#F5EAD8` — Crisp top-left ivory fold highlight

### Crimson / Scarlet Thread, Cloth & Ruby Ore
- `r0`: `#401423` — `1px` outline / deep gem crevice (dark plum-burgundy)
- `r1`: `#6C1C30` — Cool crimson shadow
- `r2`: `#9C2839` — Rich crimson midtone
- `r3`: `#C93D42` — Bright warm scarlet
- `r4`: `#E86654` — Warm coral-vermilion highlight
- `r5`: `#F69C7B` — Tiny peach-gold specular

### Teal / Warped / Cyan Dye & Crystal Accent
- `t0`: `#183440` — Deep slate-teal outline / shadow
- `t1`: `#245762` — Cool teal shadow
- `t2`: `#358186` — Rich teal midtone
- `t3`: `#5CAD9E` — Warm seafoam highlight
- `t4`: `#9BE0C8` — Pale mint crystal specular
