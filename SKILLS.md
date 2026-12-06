# SKILLS.md — Slicer, Printer, and Filament Knowledge Base

Last updated: 2026-12-01
Scope: Anycubic Slicer Next (OrcaSlicer-based), Kobra S1, Kobra X

---

## 1. Slicer Architecture

### Anycubic Slicer Next
- Based on OrcaSlicer. All OrcaSlicer filament/process JSON keys apply.
- BambuStudio profiles are NOT directly compatible — see Section 7.
- Profile resolution for overlay profiles checks user `inherits` targets first, then `system/Anycubic/`.
- Active custom filament profiles are flattened with `inherits=""`; process and machine profiles may still use live inheritance.
- The `name` field is the profile identity and must exactly match the filename stem for both overlay and flattened presets.

### Three-Tier System
```
Machine (hardware) → Filament (material) → Process (strategy)
```
Each tier can only override the tier above it, not skip levels.

### File Format
- `.json` — profile settings (flattened filament snapshot, or inheritance overlay for process/machine)
- `.info` — sync metadata
  ```
  sync_info = update
  user_id =
  setting_id = <exact filename stem>
  base_id = <system/manufacturer source setting_id>
  updated_time = <unix epoch>
  ```
- For process/machine overlays, absent keys inherit from the parent and present keys override it.
- Active filament profiles store the resolved values; do not prune them based on a derivation source.
- Parent-minimization guidance applies only to live process/machine overlays.

---

## 2. Hardware: Kobra S1 vs Kobra X Differences

These differences drive why filament profiles must remain separate per printer family.

| Parameter | KS1 | KX | Notes |
|-----------|-----|-----|-------|
| Build volume | 250×250×250mm | 260×260×260mm | |
| `activate_air_filtration` | 1 | **0** | KX has no enclosure/filtration |
| `additional_cooling_fan_speed` | 60 | **0** | KX has no auxiliary fan |
| `fan_max_speed` (PETG) | 90 | **80** | −10 delta, open printer |
| `fan_min_speed` (PLA base) | 100 | **80** | −20 delta |
| `hot_plate_temp` (PLA) | 55–75°C | **+5°C** | KX bed compensation |
| `textured_plate_temp` (PLA) | 60/65°C | **same 60/65°C** | Explicit active-profile override; body/initial |
| `filament_flow_ratio` (PLA base) | 0.98 | **inherit (0.96)** | Do not copy from KS1 |
| `pressure_advance` (PLA base) | ~0.035 | **inherit (0.036)** | Do not copy from KS1 |
| `adaptive_pressure_advance_model` | KS1 calibration table | **do not copy** | KX has own PA characteristics |
| PETG `overhang_fan_threshold` | 10% | **10%** (must override — sys default 50%) | |
| PETG `slow_down_layer_time` | 12 | **12** (must override — sys default 10) | |
| PETG retraction keys | explicit | **must set explicitly** (sys parent has nil) | |
| Typical PA (PLA 0.4mm) | ~0.035–0.042 | ~0.030–0.036 | |
| KX parent `filament_deretraction_speed` | 30 | `nil` | |

**Rule for creating KX profiles from KS1:** Apply hardware-structural deltas (fan, plate temps, filtration). Copy calibration values (nozzle temps, MVS, retraction, flow). Never blindly copy `flow_ratio` and `pressure_advance` — let these inherit from the KX system parent.

**Rule:** Never derive KX filament values from KS1 user inheritance. Start with the matching KS1/KX source for the intended calibration policy, then materialize KX independently.

### Nozzle Variants Available
Both printers support: 0.25mm, 0.4mm, 0.6mm, 0.8mm
- 0.25mm: PLA only
- 0.4mm: all materials (primary calibration nozzle)
- 0.6mm: all materials
- 0.8mm: PLA, PETG, TPU only

---

## 3. Filament Profile Architecture

### Derivation and Storage Model

Use inheritance only while deriving the effective calibration:
```
System/manufacturer source
    └── effective KS1 or KX calibration
            └── apply printer/nozzle deltas
                    └── write standalone active profile (`inherits=""`)
```

The source relationship may be encoded in `.info base_id`, but the active user JSON must be fully materialized. This matches Anycubic Slicer Next's save behavior and prevents alias pruning or duplicate file creation.

### Naming Convention
Multi-nozzle profile: `[Brand] [Material] [Extra] @AC [Printer]`
0.25mm profile: `[Brand] [Material] [Extra] @AC [Printer] 0.25mm`
- Examples: `Elegoo PLA @AC KS1`, `Elegoo PLA @AC KS1 0.25mm`, `Bambu PLA Matte @AC KX`
- Include the material token once: `TecBears PETG Rapid`, not `TecBears PETG Rapid PETG`
- Brand/material names must start uppercase for slicer alphabetical sorting.
- Filename stem, `name`, `filament_settings_id`, and `.info` `setting_id` must match case-sensitively.
- Keep the internal target suffix; a fully materialized profile plus stable `filament_id`, `filament_type`, and `filament_settings_id` makes the UI display only the product alias.
- Do not add JSON `type`, `setting_id`, or `instantiation` to custom profiles; the slicer removes them on save and stores setting identity in `.info`.
- Share one `filament_id` across KS1/KX/0.25mm variants of the same vendor/product, but never across different products.
- Place the base material before variant descriptors: `Creality PLA Hyper Galaxy`, `Elegoo PETG Rapid`, `Prusament PETG Galaxy`.
- Preserve established product-line names, such as `Polymaker PolyLite PLA`.
- Treat `+` as a variant token. When the slicer saves an alias as `PLA +`, preserve that spacing across filename, `name`, `filament_settings_id`, and `.info setting_id`.
- KX prefix (not KSX) for Kobra X profiles.

### Profile Format (Simplified Slicer-Compatible)

As of 2026-12-01 active profiles use the flattened format generated by the slicer UI on save:

**No longer included in user profiles:**
- `type`, JSON `setting_id`, `instantiation`, `bed_type`, `filament_load_time`, `filament_unload_time`, `filament_prime_volume`

**Still required for product identity:**
- Stable `filament_id` shared by all printer/nozzle variants of one vendor/product
- `filament_type` as the base material (`PLA`, `PETG`, etc.); product variants such as `+`, Matte, Silk, Rapid, HS, and Galaxy belong in the name

**Sort order:**
1. Content keys (alphabetical a→z)
2. Identity keys (alphabetical a→z): `filament_settings_id`, `filament_vendor`, `from`, `inherits`, `is_custom_defined`, `name`, `version`

### Required Keys in Every Filament Profile
- `from`, `is_custom_defined`, `name`, `inherits`, `version`
- `inherits` is `""` for active custom profiles
- `filament_id`, `filament_type`, `filament_settings_id`, `filament_vendor`, `compatible_printers`
- All 6 nozzle temperature keys: `nozzle_temperature`, `nozzle_temperature_initial_layer`, `nozzle_temperature_BRASS`, `nozzle_temperature_initial_layer_BRASS`, `nozzle_temperature_HS`, `nozzle_temperature_initial_layer_HS`

---

## 4. Nozzle Transition Rules (updated 2026-07-28)

Research finding: nozzle diameter does not require changes to temperature, MVS, flow ratio, or pressure advance when max volumetric speed is held constant. Filament dwell time in the melt zone depends on MVS / filament_cross_section — both independent of nozzle orifice size. Anycubic's own KX system profiles confirm this: flow, MVS, and PA are flat across 0.4/0.6/0.8mm; PETG temperature is identical at 230°C across all nozzle sizes.

**Profile structure:** One profile per material per printer covers 0.4mm + 0.6mm + 0.8mm via compatible_printers. A separate 0.25mm profile captures the only genuine nozzle-size dependency.

### 0.25mm deltas (vs the multi-nozzle parent profile)

**Corrected 2026-12-01:** checked directly against Anycubic's system profiles (0.4 vs 0.25 nozzle, PLA/PETG, both printers) — the real delta is 0°C, not −5°C. The −5°C value was an unverified supposition; all PLA/PETG 0.25mm profiles were resynced to their parent's exact temperatures.

| Parameter | 0.25mm |
|-----------|--------|
| Nozzle Temp (all keys) | **0°C (copy parent exactly)** |
| Max Volumetric Speed | material-specific calibrated/system value |
| Retraction Length | −0.2mm |
| Flow Ratio | inherit (no change) |
| Pressure Advance | inherit (no change) |

Applies to: `nozzle_temperature`, `nozzle_temperature_initial_layer`, `nozzle_temperature_HS`, `nozzle_temperature_initial_layer_HS`, `nozzle_temperature_range_high`, `nozzle_temperature_BRASS`, `nozzle_temperature_initial_layer_BRASS` — all copied from the parent; `nozzle_temperature_range_low` likewise matches the parent. Plain PLA/PETG only — PLA-CF (e.g. ESun PLA-CF) keeps its own separate documented temperature exception.

### 0.6mm and 0.8mm

No changes from the multi-nozzle parent profile values. These nozzle sizes are covered by the same profile file via compatible_printers.

### Cool Plate (Smooth PEI) Temperature Rules

System parent values for cool plate are often wrong — explicit overrides required:

*(Corrected 2026-12-01: previous 50/50 PETG and 35/40 PLA values were wrong, applied uniformly across KS1 and KX.)*

| Material | `cool_plate_temp` | `cool_plate_temp_initial_layer` | Notes |
|----------|-------------------|---------------------------------|-------|
| PLA/PLA+ | **40** (explicit) | **45** (explicit) | Same on KS1 and KX |
| PETG | **55** (explicit) | **60** (explicit) | Never inherit system default (KX sys parent has 70 — wrong) |
| TPU | 30 | 30 | Light adhesion for flexible parts |
| ABS/ASA | not set | not set | Keys omitted entirely — ABS/ASA print on the hot/textured plate |

**PETG cool plate warning:** PETG bonds chemically to smooth PEI at 70°C+, damaging the plate surface. 55/60°C + glue stick is mandatory. Never rely on the inherited system value.

### Smooth/Hot and Textured Plate Temperature Rule

For every active non-Silk PLA profile on both KS1 and KX:
- `hot_plate_temp = 60`
- `hot_plate_temp_initial_layer = 65`
- `textured_plate_temp = 60`
- `textured_plate_temp_initial_layer = 65`

For PLA Silk and Silk Dual, set `hot_plate_temp`, `hot_plate_temp_initial_layer`, `textured_plate_temp`, and `textured_plate_temp_initial_layer` to 65. Apply these rules to 0.25mm profiles too. Cool-plate behavior remains separately calibrated.

### MVS Reference Table (0.4mm nozzle baselines)

Calibrated baselines for high-speed Klipper printers:

| Filament Type | KX (mm³/s) | KS1 (mm³/s) |
|---------------|:----------:|:-----------:|
| Rapid PLA / High Flow | 23 | 27 |
| Rapid PLA+ / PLA+ 2.0 | 20 | 24 |
| Standard PLA+ | 16 | 19 |
| Standard PLA | 13 | 16 |
| Matte PLA | 14 | 16 |
| Translucent PLA | 8 | 8 |
| Silk / Metal PLA | 10 | 12 |
| Galaxy / Glitter PLA | 13 | 15 |
| Glow in Dark PLA | 13 | 15 |
| PLA-CF | 16 | 19 |
| Rapid PETG / HF / HS | 18 | 21 |
| Standard PETG | 13 | 15 |
| Translucent PETG | 5 | 5 |
| PETG GF (Glass Fibre) | 11 | 13 |
| PETG CF (Carbon Fibre) | 12 | 14 |
| TPU Standard 95A | 4 | 5 |
| TPU High Speed | 8 | 10 |

*Translucent values are clarity-mode caps (fan=0%, high temp). Standard translucent at normal speed would be ~15–17 PLA / 11–13 PETG.*

**KX note:** KX values are reference baselines (not individually calibrated). **KS1 values are from actual print calibration — do not change KS1 MVS without test print evidence.**

---

## 5. Nozzle Material Temperature Rules

### How the slicer resolves temperature keys by nozzle_type

The slicer selects a temperature key from the filament profile based on the `nozzle_type` set in the machine profile:

| `nozzle_type` in machine | Filament keys used | KS1 machines | KX machines |
|---|---|---|---|
| `brass` (nil = default) | `nozzle_temperature_BRASS` / `_initial_layer_BRASS` | Kobra S1 0.4 nozzle, 0.4 - Brass | Kobra X 0.4 nozzle, 0.4 - Brass |
| `hardened_steel` | `nozzle_temperature_HS` / `_initial_layer_HS` | Kobra S1 0.4 - Hardened Steel | Kobra X 0.4 nozzle (factory default!) |
| `stainless_steel` | `nozzle_temperature_HS` / `_initial_layer_HS` | — | Kobra X 0.4 - Stainless Steel |

**KX-specific:** The Kobra X factory machine profile has `nozzle_type = hardened_steel`. The `nozzle_temperature` base is calibrated for HS. `_BRASS` keys exist in profiles but there is no KX Brass machine profile in the system — Brass and Stainless Steel are optional nozzle purchases. The slicer UI shows only the `_HS` field for both HS and Stainless Steel.

**KS1-specific:** The base `nozzle_temperature` is calibrated for brass. `_BRASS` keys equal the base (no offset). `_HS` keys are base + 5°C (PLA) or base + 10°C (PETG).

### Temperature key values per nozzle material

Applied within a single nozzle size (not a nozzle transition):

**KS1 profiles:**
| Key | Value |
|-----|-------|
| `nozzle_temperature_BRASS` | = base temperature (brass is the reference) |
| `nozzle_temperature_initial_layer_BRASS` | = initial layer temperature |
| `nozzle_temperature_HS` | base + 5°C (PLA) or base + 10°C (PETG) |
| `nozzle_temperature_initial_layer_HS` | initial + 5°C (PLA) or initial + 10°C (PETG) |

**KX profiles:**
| Key | Value |
|-----|-------|
| `nozzle_temperature_BRASS` | = base + 15°C (brass on KX needs more heat — different thermal path) |
| `nozzle_temperature_initial_layer_BRASS` | = initial + 15°C |
| `nozzle_temperature_HS` | = base (HS is the reference on KX, no offset) |
| `nozzle_temperature_initial_layer_HS` | = initial layer temperature (no offset) |

Note: `_BRASS` keys on KX are dead code in practice — no KX system machine profile for brass is shipped. Keep them for completeness but do not expect the slicer to use them unless a KX Brass machine profile is created.

**Validate:** `nozzle_temperature_initial_layer_HS` ≤ `nozzle_temperature_range_high`
**Never** change `nozzle_temperature_range_low`.

---

## 6. Material-Specific Behavior Notes

### PLA (Regular)
- Temp: 200–220°C nozzle, 55–65°C bed
- Cooling: aggressive (fan_max=100%, fan_min=100%)
- PA: ~0.032–0.042 on Kobra S1 with 0.4mm brass
- Flow ratio: 0.96–0.98
- MVS: 12–16 mm³/s (conservative), up to 21 on Bambu A1 hardware (cap 16 for Kobra)

### PLA Matte
- Same temps as regular PLA
- Flow ratio: −0.01 vs regular (matte pigment expands more)
- Cooling: reduced vs regular — **fan_max=80%, fan_min=60%** (matte surface quality degrades with over-cooling)
- **Early layer adhesion:** `close_fan_the_first_x_layers=4`, `full_fan_speed_layer=8` — critical for small models
- **Z-hop:** 0.6mm minimum (matte can leave larger blobs on travel; 0.4mm insufficient)
- `slow_down_layer_time=6` (shorter than regular — matte cools faster by nature)
- Density: ~1.24–1.32 g/cm³ (higher than regular PLA ~1.24)
- Bambu PLA Matte specific: density 1.32, flow 0.96 (conservative baseline for Kobra)

### PLA Silk / Metal
- Temp: 220–230°C (higher for sheen)
- Retraction speed: cap at 30 mm/s for 0.6/0.8mm nozzles (brittle when cold)
- Cooling: similar to regular PLA

### PLA-CF (Carbon Fiber)
- Requires hardened steel nozzle
- Flow ratio: slightly lower (~0.95)
- Temp: 220–230°C

### PETG
- Temp: 230–250°C nozzle, 70–80°C bed
- Cooling: gentle (fan 60–80%)
- PA: ~0.03–0.05
- Support XY distance: increase to 1.0mm (PETG fuses easily)
- Bridge speed: 30 mm/s, bridge flow: 0.94

### ABS / ASA (e.g. Anycubic ABS improved)
- Temp: 255°C nozzle (Anycubic ABS improved), 105°C bed
- Cooling: minimal — fan_max=10%, fan_min=5% (warping risk)
- Chamber temp: 55°C recommended
- Air filtration: enabled on KS1
- `dont_slow_down_outer_wall=1`
- `activate_air_filtration=1`, `activate_chamber_temp_control=1`
- KX system parent wrongly inherits fan_max=100/fan_min=80 — must explicitly override to 10/5

### TPU
- Temp: 200–220°C nozzle, 20–30°C bed
- Cooling: minimal (fan 20–40%)
- Speed: ≤ 40–50 mm/s (extruder-grip limited on Kobra)
- PA: 0 for 0.8mm; reduced for 0.6mm

---

## 7. BambuStudio Profile Compatibility

When importing a BambuStudio filament profile into Anycubic Slicer Next:

### Keys to REMOVE (Bambu-only hardware):
- `fan_p2_after_x_layers`, `fan_p2_before_x_layers`, `fan_p2_speed_before_x_layers`
- `fan_p3_speed`, `fan_p4_speed`
- `fan_speed_after_x_layers`, `fan_speed_before_x_layers`
- `filament_change_length`
- `pellet_flow_coefficient` (pellet extruder only)

### Keys to CHANGE:
- `enable_pressure_advance`: Bambu sets to `0` (uses its own PA system). Must change to `1` for OrcaSlicer/AnycubicSlicerNext.
- `pressure_advance`: Bambu profiles often omit this. Must add based on printer calibration baseline.
- `filament_start_gcode`: Bambu A1 gcode uses `M106 P3` (bed fan) and AMS conditionals — not valid on Kobra. Replace with `"; filament start gcode"`.
- `version`: Replace Bambu version string (e.g. `2.6.1.55`) with current Anycubic version (`1.3.2602.11`).
- `inherits`: Change from `""` to the appropriate Anycubic system parent.

### Keys to KEEP (also exist in OrcaSlicer):
- `filament_flush_temp`, `filament_flush_volumetric_speed`
- `filament_prime_volume`, `filament_ramming_volumetric_speed`
- `filament_stamping_distance`, `filament_stamping_loading_speed`
- `idle_temperature`, `filament_adhesiveness_category`
- `supertack_plate_temp`, `cool_plate_temp`, `eng_plate_temp`, `textured_cool_plate_temp` (and initial_layer variants) — slicer ignores unsupported plate types
- `filament_cooling_final_speed`, `filament_cooling_initial_speed`, `filament_cooling_moves`
- `filament_loading_speed`, `filament_unloading_speed` (ignored for single extruder)

### Bambu Printer → Anycubic Printer Mapping

When porting Bambu filament profiles to Anycubic, use the closest hardware equivalent as source:

| Bambu printer | Anycubic equivalent | Why |
|---------------|---------------------|-----|
| **A1** | **Kobra X** | Open-frame single extruder, comparable hotend, no enclosure |
| **A1 Mini (A1M)** | **Kobra X** | Same family as A1 — use for KX profiles |
| **P1S** | **Kobra S1** | Enclosed, higher performance hotend, auxiliary cooling fan, air filtration |

**A1 vs A1M differences** — only 3 keys differ between `Bambu PLA Basic @BBL A1` and `@BBL A1M`:
- `compatible_printers`: A1 targets `Bambu Lab A1`, A1M targets `Bambu Lab A1 mini`
- `hot_plate_temp`: A1=65°C, A1M=60°C
- `hot_plate_temp_initial_layer`: A1=65°C, A1M=60°C

Everything else (fan, cooling, temps, flow) is identical between the two.

### BambuStudio Profile Locations (Local Installation)

All system profiles are at:
```
C:\Users\pandrade\AppData\Roaming\BambuStudio\system\BBL\
  filament\   — 1,572 filament profiles
  process\    — 259 process profiles
  machine\    — printer machine definitions
```

User custom profiles (flat, no inheritance from Anycubic parents) are at:
```
C:\Users\pandrade\AppData\Roaming\BambuStudio\user\3129683811\filament\
```

### Filament Parent Naming Conventions in BambuStudio

All BBL filament profiles inherit from a `@base` root, then have printer-specific variants:

| Printer | Example parent profile name | `compatible_printers` |
|---------|----------------------------|-----------------------|
| A1 (0.4mm) | `Bambu PLA Basic @BBL A1` | `Bambu Lab A1 0.4 nozzle`, `0.6 nozzle`, `0.8 nozzle` |
| A1M (0.4mm) | `Bambu PLA Basic @BBL A1M` | `Bambu Lab A1 mini 0.4 nozzle`, `0.6 nozzle`, `0.8 nozzle` |
| P1S (0.4mm) | `Bambu PLA Basic @BBL P1S 0.4 nozzle` | `Bambu Lab P1S 0.4 nozzle` |

**Key architecture difference vs OrcaSlicer — BambuStudio does NOT use per-nozzle filament variants:**
- `flow_ratio` and `filament_max_volumetric_speed` live in the `@base` parent only (e.g. PLA Basic @base has flow=0.98, MVS=21)
- The `@BBL A1` printer-specific file does NOT override these — it only sets bed temps, fan, and cooling
- There are no 0.6mm or 0.8mm filament files for A1/A1M — one file covers all nozzle sizes
- Only 0.2mm nozzle gets its own filament file (too restrictive for the shared values)
- BambuStudio computes volumetric limits from the machine profile's nozzle diameter at slice time
- **Implication for porting:** Our Anycubic multi-nozzle filament profile (covering 0.4/0.6/0.8mm) maps directly to the single `@BBL A1` or `@BBL P1S` parent — the flat nozzle model already matches BambuStudio's architecture

**P1S has very few dedicated filament profiles** (only high-temp materials: ABS, PC, PC-FR, PETG-HF, PLA Basic, PLA Matte, PLA Silk+, TPU). For standard PLA variants not listed for P1S, BambuStudio falls back to P1P profiles — so **P1P is the correct `inherits` target for KS1 standard PLA profiles**.

**User custom profiles in BambuStudio** (`user/3129683811/filament/` and `user/3129683811/process/`):
- `compatible_printers` is `None` / not set — BambuStudio resolves printer compatibility from context
- Inherit from BBL system parents (e.g. `Generic PLA @BBL A1M`, `0.20mm Standard @BBL A1M`)
- Only override keys that differ from the parent
- This simplifies porting — no need to set `compatible_printers` in user filament files

### Process Parent Naming in BambuStudio

| Printer | Example process profile | `compatible_printers` |
|---------|------------------------|-----------------------|
| A1 | `0.20mm Standard @BBL A1` | `Bambu Lab A1 0.4 nozzle` |
| P1P/P1S | `0.20mm Standard @BBL P1P` | `Bambu Lab P1P 0.4 nozzle` |

P1S has **no dedicated process profiles** — it uses P1P process profiles. P1S machine definition itself inherits from `fdm_bbl_3dp_001_common` (not P1P), but the process library is shared via P1P naming.

### Porting Anycubic Profiles → BambuStudio (Planned — profiles ready)

BambuStudio **does** support `inherits`. The problem is that Anycubic system parents do not exist in BambuStudio, so the chain cannot resolve. Solution: re-parent to the Bambu equivalent, keep all override keys unchanged, update only identity fields.

**Re-parenting map:**

| Anycubic profile family | New `inherits` in BambuStudio | `compatible_printers` |
|------------------------|-------------------------------|----------------------|
| KX filament (all nozzle sizes) | `Bambu [Material] @BBL A1` | not needed (set to None) |
| KS1 filament (all nozzle sizes) | `Bambu [Material] @BBL P1S 0.4 nozzle` (or `@BBL P1P` if P1S variant absent) | not needed (set to None) |
| KX process profiles | `[Layer] @BBL A1` | not needed (set to None) |
| KS1 process profiles | `[Layer] @BBL P1P` | not needed (set to None) |

**Note:** KX multi-nozzle profiles map directly to `@BBL A1` — the single-file model is identical between Anycubic (as of 2026-07-28) and BambuStudio. No nozzle collapsing is required during porting.

### Process Profile Migration — Specialty Profiles

| Anycubic profile | BambuStudio `inherits` | Notes |
|---|---|---|
| `Batch Flexi @ AC Base` (0.12mm) | `0.12mm Standard @BBL P1P` / `@BBL A1` | Keep all custom keys unchanged; remove `compatible_printers` |
| `Batch Flexi 0.16mm @ AC Base` | `Batch Flexi @ AC Base` (migrated) or `0.16mm Standard @BBL P1P` | Inherits from migrated Batch Flexi |
| `Large Object @ AC Base` (0.16mm) | `0.16mm Standard @BBL P1P` / `@BBL A1` | Keep all custom keys; brim, support, and seam settings all valid in BBL |
| `Large Object @ AC 0.6mm` (0.24mm) | `0.24mm Standard @BBL P1P 0.6 nozzle` | Line widths and support z-distances remain correct |
| `Large Object @ AC 0.8mm` (0.32mm) | `0.32mm Standard @BBL P1P 0.8 nozzle` | Same |

**Process keys that are safe in BambuStudio:** All keys we use in process profiles (`reduce_crossing_wall`, `max_travel_detour_distance`, `support_interface_*`, `print_order`, `seam_position`, `slow_down_layers`, `brim_*`, `elefant_foot_compensation`, `wall_*`, `infill_*`, `sparse_infill_*`) exist in OrcaSlicer and BambuStudio. No removal needed for process profiles.

**Process keys to CHECK in BambuStudio:** `print_order: nearbyfirst` — verify this value is supported in the BBL version you're targeting. If not, fall back to `default`.

This is a planned task — not yet started as of 2026-05-27. The profiles are now in a clean, well-documented state and ready for migration when needed.

### MVS Scaling for Bambu → Kobra:
Bambu A1 has a more powerful hotend than Kobra. Cap MVS when importing:
- PLA Basic: Bambu=21 → Kobra cap=16
- PLA Matte: Bambu=22 (A1 profile) → Kobra cap=14 (official OrcaSlicer Matte base=12)

### Plate Temp Adjustment:
- Bambu A1 hot plate 65°C PLA → use 60°C on Kobra (better adhesion without elephant foot)

---

## 8. Multi-Color Printing (AMS / Color Changes)

### Prime Tower Settings
For small models (< 30mm footprint) with many color changes:
- `prime_volume`: minimum 45 mm³ (Bambu default 6 mm³ is insufficient — leaves contaminated melt)
- `prime_tower_width`: 35mm minimum for tall prints >50mm (wider = more wipe strokes = cleaner nozzle departure; also more stable)
- `prime_tower_brim_width`: 5mm minimum — 1mm brim will detach on long prints, voiding all subsequent color changes
- `prime_tower_rib_width`: 10mm with 35mm tower
- `flush_into_infill`: `0` for small models — infill area too small to absorb flush volume cleanly

### Flushing Volumes Matrix (CRITICAL — set in slicer UI, not in JSON)
The per-filament-pair flush volumes are set in the "Flushing Volumes" dialog (multi-material setup screen). They are NOT stored in process JSON files — they embed per-project at slice time. The system default is 70mm³ per pair, which is **far too low** for dark→light transitions.

**Required flush volumes by transition direction:**
| Transition | Volume | Reason |
|-----------|--------|--------|
| Dark → light (e.g. black → yellow) | **400–500 mm³** | Heavy pigment contamination of melt |
| Light → dark (e.g. yellow → black) | **100–150 mm³** | Dark hides residual color |
| Same color family | 50–70 mm³ | Minimal contamination |

**Why the default 70mm³ fails:** With `printer_flush_multiplier` at 0.9, black→yellow effective flush ≈ 63mm³. Physics requires ~400mm³ to clear the pigment from a 0.4mm melt zone. You will see color mixing every time.

**How to set:** In Anycubic Slicer Next, when adding multiple filaments to a plate, click the color swatch grid / "Flushing Volumes" button. Enter values per-pair. Always save the project file (.3mf) to preserve these values between sessions.

### Printer Flush Multiplier
`printer_flush_multiplier` in machine profiles scales ALL flush volumes globally.
- **0.7** (former value) = 30% reduction — causes contamination for any dark→light transition
- **0.9** (current value) = 10% reduction — acceptable compromise for filament economy
- **1.0** = full flush — safest for multi-color, most filament waste
- Never set below 0.9 if doing any multi-color prints with contrasting colors

### Small Model Protection
For models < 20mm diameter at any point during print:
- `close_fan_the_first_x_layers=4` — thermal contraction at layer 2 can shear tiny perimeters off bed
- `full_fan_speed_layer=8` — gradual fan ramp prevents thermal shock
- `filament_z_hop=0.6mm` — clearance for nozzle blobs during travel
- Brim 10–15mm recommended for spherical or conical base geometries
- `flush_into_infill=0` — small infill area cannot absorb flush

### Diagnosing Detach Failures
- **Same pair always fails** → bed position / ABL mesh gap → move models to center
- **Random pair fails, prime tower survives** → nozzle blob collision OR thermal shock → z_hop + fan fix
- **All fail consistently** → thermal or bed surface issue → fan fix + bed temp + IPA clean
- **Fails at layer 2–4 specifically** → fan kicks in too early → `close_fan_the_first_x_layers` fix
- **Fails first time after color change** → prime volume too low → increase `prime_volume`

### Gcode Diagnosis Pattern
Check: when does first `T[n]` tool change occur relative to detach layer?
- If first tool change is AFTER detach layer → blob collision is NOT the cause → thermal/adhesion
- If tool change coincides with detach layer → prime volume / z_hop is likely cause

---

## 9. Batch Printing and Large Plate Strategies

### Profiles for these use cases

| Profile | Use case | Layer | Key differences |
|---|---|---|---|
| `Batch Flexi @ AC Base` | 20–30 flexi/articulated PLA parts (clicker toys, dragons, octopus, fidgets) | 0.12mm | No support, no brim, gyroid infill, slow_down_layers=4, nearbyfirst |
| `Large Object @ AC Base` | Single large print covering 60%+ of the plate | 0.20mm | 8mm outer brim, slow first layer, adaptive cubic infill, supports on build plate only |

### Collision warning for articulated/flexi models (false positive)

When slicing irregular-shaped articulated prints (flexi dragons, octopus, fidget rings) the slicer sometimes shows a collision warning even with "by layer" printing and no parts actually touching.

**Why it happens:** The slicer computes a clearance envelope (cylinder of radius 60mm, height 40mm above the nozzle tip — the extruder body dimensions) around every object bounding box. For irregular shapes like a dragon's tail or octopus tentacles the bounding boxes overlap even though the actual printed geometry does not. In **by-layer mode this warning is a false positive** — the extruder never descends into a fully printed object because all objects are printed simultaneously at the same Z height.

**What to check in the slicer preview:** After slicing, step through the layer preview. If no layer shows two parts occupying the same XY space, the print is safe. The collision warning refers to the extruder carriage sweeping past a tall finished section of one object while printing a low section of an adjacent one — only relevant for sequential (by-object) printing.

**Fix in profile:** `print_order: nearbyfirst` reduces cross-plate travel and minimises the frequency of the slicer flagging the envelope overlap. The warning can be safely acknowledged and dismissed for by-layer flexi batch prints.

### Slow-down for small parts batches

When printing 20–30 small objects at once, each individual layer completes in 2–5 seconds at normal speeds — too fast for the layer to cool before the next one starts, causing layer fusion and saggy walls.

The filament's `slow_down_layer_time` (8 seconds for PLA system default) kicks in automatically per object when `slow_down_layers` is set in the process profile. The `Batch Flexi @ AC Base` profile sets `slow_down_layers: 4` — the slicer enforces the minimum layer time on the first 4 layers of every object on the plate, then releases to full speed once the object has sufficient height to self-cool.

### Brim strategy for 2mm-spaced batch prints

With 2mm spacing between objects, any brim wider than 1mm will merge brims between adjacent parts, making removal very difficult or damaging hinge sections. PEO plate grips PLA well without brim at 60°C first-layer bed temp. Use `brim_type: no_brim` for flexi batch prints.

Exception: if an object has a very small footprint (< 15mm base) and is detaching, add a 2mm `outer_only` brim to that specific object in the slicer's per-object settings overrides rather than changing the profile.

---

## 10. Process Profile Rules

### Naming Families
- `@ AC Base` — 0.4mm nozzle, cross-printer
- `@ AC 0.6mm` — 0.6mm nozzle
- `@ AC 0.25mm` — 0.25mm fine detail

### Layer Height Constraint
Layer height ≤ 0.75 × nozzle diameter:
- 0.25mm nozzle: max 0.18mm layer
- 0.4mm nozzle: max 0.30mm layer
- 0.6mm nozzle: max 0.45mm layer
- 0.8mm nozzle: max 0.60mm layer

### 0.6mm Safety Rule
`support_bottom_z_distance` ≥ effective layer height on all 0.6mm profiles.

### HQ vs Optimal (0.25mm PLA family)
Must differ in exactly 8 keys only:
`default_acceleration`, `outer_wall_acceleration`, `outer_wall_speed`, `inner_wall_acceleration`, `inner_wall_speed`, `gap_infill_speed`, `internal_solid_infill_speed`, `sparse_infill_speed`

### PETG Profile Naming — HQ / Optimal / Draft
PETG profiles follow the same HQ/Optimal/Draft pattern as PLA:
- **HQ** — quality/slow: outer 60–80mm/s, jerk 6, accel 2000–4000
- **Optimal** — high speeds, auto-capped by filament MVS: outer 150mm/s, accel 6000
  - Regular PETG (MVS 10–12): slicer caps to ~120mm/s
  - Rapid/HS PETG (MVS 18–21): full 150mm/s outer, 200mm/s inner
  - One profile serves both — no separate "Rapid" profile needed
- **Draft** (0.24mm+ only) — max throughput: outer 200mm/s, accel 8000

All PETG profiles: `bridge_flow: 0.94`, `bridge_speed: 30`, `default_jerk: 6`,
`support_object_xy_distance: 0.7–1.0`, support z-distances 0.24–0.30mm (larger gap prevents PETG fusing),
`overhang_reverse: 1`, `wipe_before_external_loop: 1`.

### ABS/ASA Process Profiles (KS1 only)
`0.20mm ABS-ASA @ AC Base`, `0.24mm ABS-ASA @ AC 0.6mm`, `0.32mm ABS-ASA @ AC 0.8mm`
- KS1 only — open-frame KX lacks thermal stability for ABS/ASA
- Pairs with `Anycubic ABS improved @AC KS1` filament (fan 10%, chamber 55°C)
- Key settings: jerk 6, `default_acceleration: 3500`, outer 70mm/s, 4 walls, 5 shells, `bridge_flow: 1.0`, `bridge_speed: 20`

---

## 11. Debugging Profiles

### Profiles Not Showing in Slicer
Check: `C:\Users\pandrade\AppData\Roaming\AnycubicSlicerNext\log\debug_*.log`
The log shows explicit load errors — missing parent, malformed JSON, ID mismatch.

### Common Errors
| Symptom | Likely cause |
|---------|-------------|
| Profile missing from dropdown | `name` doesn't match filename stem |
| Profile shows but has wrong values | `inherits` points to wrong parent |
| Slicer crashes on load | JSON syntax error |
| Values not overriding parent | Key name typo or wrong key format |

---

## 12. Validation Checklist

Before committing any change:
- [ ] JSON syntax valid
- [ ] `name` = filename stem exactly
- [ ] `filament_settings_id` or `print_settings_id` = same as name
- [ ] `.info` exists with matching `setting_id`
- [ ] `inherits` target exists (user or system)
- [ ] `compatible_printers` covers intended scope
- [ ] No keys duplicated from parent
- [ ] Hardened Steel temps correct (+5 PLA / +10 PETG on HS keys only)
- [ ] `nozzle_temperature_initial_layer_HS` ≤ `nozzle_temperature_range_high`
- [ ] Layer height ≤ 0.75 × nozzle diameter
- [ ] For 0.6mm process: `support_bottom_z_distance` ≥ layer height
- [ ] For matte PLA: `close_fan_the_first_x_layers=4`, `full_fan_speed_layer=8`, `filament_z_hop=0.6`

---

## 13. Orca-Flashforge (FlashForge Creator 5 Pro) Profile Compatibility

Porting target: **FlashForge Creator 5 Pro**, enclosed chamber, **0.4mm nozzle only** — no 0.6/0.8/0.25mm variants needed for this printer. Treat **Kobra S1 as the source printer** for all porting (both are enclosed; KX is open-frame and not a good analog here).

### The App and Its Two Install Paths (important gotcha)

The app is branded **"Flash Studio Desktop"** (`C:\Program Files\Flashforge\Flash Studio Desktop\flash studio.exe`), but internally it is still named **Orca-Flashforge** — its DLL, branding assets, and user-config folder all keep the old name. There is only **one** executable; do not assume "Orca-Flashforge" and "Flash Studio Desktop" are two different apps.

- **User profiles (git-untracked, live data):** `C:\Users\pandrade\AppData\Roaming\Orca-Flashforge\user\8b8a86fa6eef5f03df17f97c51b6839f\`
- **Live vendor/system bundle (what the running app actually loads):** `C:\Program Files\Flashforge\Flash Studio Desktop\resources\profiles\Flashforge\`
- **Stale vendor cache (do NOT use as source of truth):** `C:\Users\pandrade\AppData\Roaming\Orca-Flashforge\system\Flashforge\` — this is leftover data from a previous app version (seen: v2.3.0.3 vs the live v2.4.x bundle) and does not necessarily match what's actually installed. Always verify against the Program Files path when in doubt.
- **Debug logs:** `C:\Users\pandrade\AppData\Roaming\Orca-Flashforge\log\debug_*.log` — same troubleshooting-first rule as Anycubic (see §11): check here before guessing why a profile won't load.

**Known vendor bug (informational, do not try to fix):** the shipped `0.12mm Standard @FF C5.json` and `0.20mm Standard @FF C5.json` both set `"inherits": "0.20mm Standard @Flashforge AD5M Pro 0.4 Nozzle"`, whose own `compatible_printers` is locked to `["Flashforge Adventurer 5M Pro 0.4 Nozzle"]` — a different printer entirely. This throws a harmless `can not find parent` error in the debug log for anything that inherits from these Standard profiles, but does **not** block loading or visibility (confirmed empirically — the profiles work fine in the UI despite the error). Don't chase this error further; it's cosmetic noise from a Flashforge-side data bug, not ours.

### Filament Profiles — MUST be full flat clones, not thin overlays

This is the opposite convention from every other printer family in this repo. Unlike Anycubic/BambuStudio user filaments, FF C5 custom filaments only persist if they are:

1. **Located in `filament/base/`** (not flat under `filament/` — that's the wrong folder and gets silently pruned by the app).
2. **Fully flat**: `"inherits": ""`, every key from the resolved parent chain spelled out explicitly. A thin delta overlay (`inherits: "Flashforge PLA Basic @FF C5"` + a few override keys) gets pruned on the next app launch even though it's valid JSON — this app's filament UI clones-and-flattens, it doesn't overlay.
3. **Named** `<Brand> <Material> @Flashforge Creator 5 Pro 0.4 nozzle` (full printer+nozzle name — NOT the `@FF C5` shorthand, which is process-only convention here).
4. **`compatible_printers`**: `["Flashforge Creator 5 Pro 0.4 nozzle"]`, plus `"compatible_printers_condition": "not ((printer_model == \"Flashforge Creator 5\" or printer_model == \"Flashforge Creator 5 Pro\") and printer_variant == \"0.25\")"` (copy verbatim — printer-family boilerplate, not material-specific).
5. **`.info` file** — `sync_info = ` (empty), `user_id = ` (empty — do NOT put the folder UUID here, that's the mistake that caused the first pruning), `setting_id = <fresh UUID v4>`, `base_id = ` (empty, since `inherits` is empty), `updated_time = <epoch ms>`.

Ground-truth reference (a real, UI-created profile, verified to persist across app restarts twice): `filament/base/Atomic PLA Basic @Flashforge Creator 5 Pro 0.4 nozzle.json`. Never edit this file — clone its key set as the template for new filaments.

**Subtype matters.** FF C5 ships multiple PLA/PETG subtype system parents (`Flashforge PLA Basic/Matte/Silk/Galaxy/Pro/Luminous @FF C5`, `Flashforge HS PLA @FF C5`, `Flashforge PETG Basic/Pro/Transparent @FF C5`) — match each brand to the correct subtype when resolving its flat baseline, not always "Basic". In practice most PLA subtypes turned out numerically identical to Basic (same nozzle temp, PA, MVS) — **Silk is the one genuine outlier**: `nozzle_temperature` 230 vs Basic's 210, `filament_max_volumetric_speed` 12 vs 18, `filament_type: "SILK"`, `pressure_advance` 0.0375 vs 0.035. PETG subtypes (Basic/Pro/Transparent) were found byte-identical at the system level as of this app version — subtype choice doesn't matter for PETG here.

### KS1 → FF C5 Filament Delta (established from system baseline comparison)

Derived from `Anycubic PLA/PLA+/PETG @Anycubic Kobra S1 0.4 nozzle` (system) vs `Flashforge PLA Basic/Pro/Matte @FF C5` and `Flashforge PETG Basic/Pro/Transparent @FF C5` (system). Apply on top of each KS1 brand's own resolved, already-calibrated absolute value — never copy the raw KS1 number unchanged.

| Key | PLA delta | PETG delta |
|---|---|---|
| `nozzle_temperature` (+ initial_layer) | **+5°C** | **+5°C** (low confidence — only one explicit PETG data point found) |
| `cool_plate_temp` (+ initial_layer) | **+5°C** | not ported — FF C5's PETG system parents disable cool plate (`0`/`0`); leave at template default |
| `hot_plate_temp` / `textured_plate_temp` (+ initial_layer) | **+10°C** | **+10°C** |
| `filament_max_volumetric_speed` | **+2 mm³/s** | **+5 mm³/s** for regular PETG; **unchanged** for Translucent/clarity-mode brands (their low MVS is a deliberate optical constraint, not a printer throughput limit) |
| `pressure_advance`, `filament_flow_ratio`, retraction/z-hop/wipe/deretraction, fan/exhaust/air-filtration keys | **never ported** — extruder/hardware-mechanism-specific (Creator 5's extruder differs from KS1's); inherit the FF C5 template's own values | same |
| `filament_density`, `filament_cost`, `temperature_vitrification`, `filament_shrink*` | ported unchanged (material-intrinsic, not printer-dependent) | same |

**Known follow-up not yet applied:** the 6 Silk-mapped brands (Bambu PLA Silk, Geetech PLA Silk, Generic Silk PLA, IBoss Silk Dual PLA, IBoss Silk PLA, JustMaker Silk PLA) were ported using the generic PLA delta against their KS1 Silk-calibrated values, landing at MVS≈18 — about 50% over FF's own Silk-specific ceiling of 12. Not dangerous, but worth capping down to ~12-14 if revisited.

**Known gap:** the "Improved" KS1 brand family (Improved PLA, PLA+, PLA Translucent, PETG, PETG HS, PETG Translucent — 6 files) was never included in the FF C5 port batch. Port these the same way if/when needed.

### Process Profiles — thin overlays work, but new-file registration is different

Unlike filament, process profiles **should stay thin overlays** (`inherits` pointing at a system Standard parent, only delta keys) — this lets future FF C5 vendor default updates carry through automatically. Do **not** flatten process profiles; that was tried and explicitly rejected (loses the inheritance benefit, and turned out to be solving a non-problem — the app's own pre-existing process profiles worked fine as thin overlays despite the vendor bug above).

**Parent mapping by layer height** (FF C5 only ships `Standard` process parents at 0.08/0.10/0.12/0.20/0.24mm for the 0.4mm nozzle):

| Child layer height | `inherits` parent | Notes |
|---|---|---|
| 0.08mm | `0.08mm Standard @FF C5` | exact match |
| 0.10mm | `0.10mm Standard @FF C5` | exact match |
| 0.12mm | `0.10mm Standard @FF C5` | **one tier down** — no 0.12mm-tier parent; override `layer_height: "0.12"` and recompute support Z-distances |
| 0.16mm | `0.12mm Standard @FF C5` | **one tier down**; override `layer_height: "0.16"` and recompute support Z-distances |
| 0.20mm | `0.20mm Standard @FF C5` | exact match |
| 0.24mm | `0.24mm Standard @FF C5` | exact match |
| 0.28mm+ | `0.24mm Standard @FF C5` | nearest-below; override `layer_height` and recompute support Z-distances |

Whenever the child's layer height differs from the parent's own default (every "one tier down" case above), explicitly override `layer_height` **and** recompute `support_bottom_z_distance`/`support_top_z_distance` using the same formula as §12's Anycubic rule: bottom ≈ layer height (cap 0.20mm), top ≈ layer height + 0.02 (HQ-tier) or + 0.05 capped ~0.30mm (Optimal/Draft/SD-tier). Don't leave these at the thinner parent's defaults — they'll be undersized for the thicker child layer.

**`compatible_printers` is NOT required on process profiles** — confirmed empirically: the user's own original 4 custom process profiles have no `compatible_printers` key and load/display correctly. (This differs from filament, which does need it explicitly.)

**Speed/acceleration envelope** (established from the user's own working profiles — never exceed when porting from Anycubic, whose calibration targets different hardware): `outer_wall_acceleration` ≤4000, `inner_wall_acceleration` ≤8000, `travel_acceleration` ≤6000, `travel_speed` ≤350, `outer_wall_speed` ≤~150, `inner_wall_speed` ≤~250. Cap as a ceiling only — preserve each source profile's *relative* speed positioning (HQ slower than Optimal, Optimal faster than Draft) rather than clamping everything to the same number. Don't force intentionally slow specialty profiles (optical-clarity Translucent, Miniatures) up to the ceiling.

### Critical: how new process profiles actually get registered

Raw-dropping a new process `.json`+`.info` pair directly into `process/` while the app is closed **does not work** — confirmed 3 times independently (a lost `0.16mm Optimal Silk PLA` profile, twice; a batch of 42 ported profiles, once). The app prunes/ignores brand-new files on its next launch regardless of how well-formed they are; only files it already knows about (edited in place) or created through its own UI persist automatically.

**What works:**
- Editing an **existing, already-registered** process file in place — persists correctly, no special handling needed.
- **File → Import Configs** in the app, importing **individual `.json` files one at a time** — confirmed working.
- **File → Import Configs** with a bundled `.zip` of multiple profiles — confirmed **NOT working**, even though the zip's internal structure (flat, `.json` files at the zip root, no `.info`, no manifest) exactly matches the app's own **File → Export Configs** output. Bulk import appears unsupported or broken in this app version; don't rely on it.

**Practical workflow for porting a batch of new process profiles:** generate the correctly-structured `.json` files into a staging folder (never write directly into the live `user/.../process/` folder), then have the user import them one at a time via the app's UI. Tedious for a large batch, but the only proven-reliable path as of this app version.

### Filesystem quirks worth knowing

- `filament/`, `process/`, and `machine/` under the app's user folder each get an automatic timestamped backup at `Orca-Flashforge\user_back_up\<folder-id>\` before the app prunes/rebuilds them — check there if a profile appears to have vanished; nothing is permanently lost on a prune.
- `.info` timestamps get touched by the app's own housekeeping independent of any edits — don't use `.info` mtime as a signal for "this file was recently changed by me."
