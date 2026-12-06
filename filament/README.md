# Filament Configuration Guide - User 651589

Last updated: 2026-12-01
Framework: Anycubic Slicer Next (OrcaSlicer-based)
Scope: Custom filament profiles for Anycubic Kobra S1 and Anycubic Kobra X

## Architecture Summary

Filaments are printer-scoped. One profile per material per printer covers 0.4mm, 0.6mm, and 0.8mm nozzles via `compatible_printers`. A separate standalone 0.25mm profile captures the only genuine nozzle-size dependency.

Current storage model:
- KS1 and KX each have one active multi-nozzle profile per material (0.4/0.6/0.8).
- 0.25mm is stored as a separate active profile with resolved nozzle deltas.
- Active profiles are fully materialized with `inherits=""`; this is required for stable UI alias display and save-in-place behavior.
- Source profiles may use inheritance during derivation. Resolve them before storing the user preset.
- Derive **brand PLA profiles** from `Improved PLA @AC KS1/KX`.
- Derive **brand PLA+ profiles** from the slicer-normalized `Improved PLA + @AC KS1/KX`.
- Derive `EconoFil PLA` from `Improved PLA`.
- Derive **PLA Translucent profiles** from `Improved PLA Translucent @AC KS1/KX`.
- Derive **brand PETG Translucent profiles** (Prusament, ESun, Sovol, IEMAI) from `Improved PETG Translucent @AC KS1/KX`.
- Specialty PLA (Matte, Silk, Galaxy, Metal, Glow) uses the matching system specialty source with explicit bed-temperature overrides before flattening.
- version is always retained.

This flattened model was tested and confirmed to load and save correctly in the slicer UI.

## Naming Convention

Multi-nozzle profile (covers 0.4mm + 0.6mm + 0.8mm): `[Brand] [Material] [Extra] @AC [Printer]`
0.25mm profile: `[Brand] [Material] [Extra] @AC [Printer] 0.25mm`
Keep the material token once. Example: `TecBears PETG Rapid`, not `TecBears PETG Rapid PETG`.
Place the base material before variant descriptors: `Creality PLA Hyper Galaxy`, `Elegoo PETG Rapid`, `Prusament PETG Galaxy`. Preserve established commercial product lines such as `Polymaker PolyLite PLA` when that is the actual product name.
Treat `+` as a variant token. If the slicer saves an alias as `PLA +`, preserve the space consistently in the filename, JSON identity, and `.info setting_id`; do not rewrite it back to `PLA+`.
Brand/material names and identities are case-sensitive; the filename stem, `name`, `filament_settings_id`, and `.info` `setting_id` must match exactly.
`filament_vendor` must be the exact leading vendor/product-family token in `name`. A mismatch causes the slicer to prepend the vendor on save and create a renamed file; for example, Improved profiles must use `filament_vendor="Improved"`, not `"Generic"`.
Keep `@AC KS1/KX` in the internal identity. The slicer may display only the product alias before `@`, as it does for system profiles.
Selectable custom filament files follow the slicer-saved format: shared product `filament_id`, `filament_type`, `filament_settings_id`, and `name`. Omit JSON `type`, `setting_id`, and `instantiation`; the slicer stores `setting_id` in the paired `.info` and removes those transient JSON fields on save.
Active selectable profiles are fully materialized with `inherits=""`. This matches the slicer's save behavior and makes the UI display the product alias without the internal printer target suffix.
Do not store duplicate selectable profiles under `filament/base/`.

Examples:
- Creality PLA + @AC KS1
- Creality PLA + @AC KS1 0.25mm
- Creality PLA @AC KX
- Creality PLA @AC KX 0.25mm

## Inventory Snapshot

Profile counts currently present:
- Multi-nozzle (0.4/0.6/0.8mm): 133
- 0.25mm: 60

## Key Rules

1. Keep KS1 and KX separate.
2. Do not collapse printer families into one profile.
3. Keep `.json` and `.info` pairs synchronized.
4. Match filename, `name`, `filament_settings_id`, and `.info setting_id` exactly.
5. Keep one `filament_id` per vendor/product across printer/nozzle variants.
6. Set `filament_type` to the base material; plus/variant words belong in the product alias.
7. Keep active profiles flattened and preserve resolved calibrated values.
8. Never remove `version`.

## Nozzle Transition Rules (updated 2026-07-28)

Research finding: nozzle diameter does not require changes to temperature, MVS, flow ratio, or pressure advance when max volumetric speed is held constant. Filament dwell time in the melt zone depends on MVS / filament_cross_section — both independent of nozzle orifice size. Anycubic's own KX system profiles confirm this: flow, MVS, and PA are flat across 0.4/0.6/0.8mm; PETG temperature is identical at 230°C across all nozzle sizes.

**Profile structure:** One profile per material per printer covers 0.4mm + 0.6mm + 0.8mm via compatible_printers. A separate 0.25mm profile captures the only genuine nozzle-size dependency.

### 0.25mm deltas (vs the derived multi-nozzle baseline)

**Corrected 2026-12-01:** validated directly against Anycubic's own system profiles (`Anycubic PLA/PETG @Anycubic Kobra S1/X 0.4 vs 0.25 nozzle`). The manufacturer applies **zero** nozzle-temperature delta for PLA and PETG at 0.25mm — only MVS and flow ratio change. The previous "−5°C" entry below was a supposition, not something derived from system data, and has been retired; all PLA/PETG 0.25mm profiles were resynced to their multi-nozzle parent's temperatures exactly.

| Parameter | 0.25mm |
|-----------|--------|
| Nozzle Temp (all keys) | **0°C (unchanged — matches multi-nozzle parent exactly)** |
| Max Volumetric Speed | material-specific calibrated value |
| Retraction Length | −0.2mm |
| Flow Ratio | inherit (no change) |
| Pressure Advance | inherit (no change) |

Applies to: `nozzle_temperature`, `nozzle_temperature_initial_layer`, `nozzle_temperature_HS`, `nozzle_temperature_initial_layer_HS`, `nozzle_temperature_range_high`, `nozzle_temperature_BRASS`, `nozzle_temperature_initial_layer_BRASS` — all copied verbatim from the parent; `nozzle_temperature_range_low` is likewise left as the parent's value. This rule covers plain PLA and PETG only — PLA-CF (e.g. ESun PLA-CF) has its own documented temperature exception and no manufacturer 0.25mm data to validate a delta against, so it is excluded from this rule and left at its existing calibration. ABS/ASA have no 0.25mm variant in this repo.

### 0.6mm and 0.8mm

No changes from the multi-nozzle parent profile values. These nozzle sizes are covered by the same profile file via compatible_printers.

## Bed Temperature Rules by Printer and Plate Type

### KS1 (CoreXY, high-speed, 600mm/s+) — differentiated by surface and layer

| Material | Smooth plate (PEO) first layer | Smooth plate other layers | Textured PEI first layer | Textured PEI other layers |
|---|---|---|---|---|
| PLA / PLA+ standard | 65°C | 60°C | 65°C | 60°C |
| PLA Matte / Galaxy | 65°C | 60°C | 65°C | 60°C |
| PLA Silk / Silk Dual | 65°C | 65°C | 65°C | 65°C |
| PLA Metal / Glow (filled) | 65°C | 60°C | 65°C | 60°C |
| PETG | 75–80°C | 70°C | 75–80°C | 70°C |
| TPU | 30°C | 30°C | 30°C | 30°C |

JSON keys: `hot_plate_temp_initial_layer` / `hot_plate_temp` (smooth), `textured_plate_temp_initial_layer` / `textured_plate_temp` (textured).

KS1 uses higher textured first-layer temp to lock filament into the texture ridges against the high-speed toolhead departing quickly. CoreXY edge-of-bed is ~10°C cooler than centre — the 5°C first-layer boost compensates.

### KX (Bedslinger, i3 Cartesian, 450mm/s)

| Material | Smooth plate, all layers | Textured PEI first layer | Textured PEI other layers |
|---|---|---|---|
| PLA / PLA+ standard | 65°C | 65°C | 60°C |
| PLA Matte / Galaxy | 65°C | 65°C | 60°C |
| PLA Silk / Silk Dual | 65°C | 65°C | 65°C |
| PLA Metal / Glow (filled) | 60°C | 65°C | 60°C |
| PETG | 70–75°C | 70–75°C | 70–75°C |
| TPU | 35°C | 35°C | 35°C |

Use the explicit PLA textured override on both printers: `textured_plate_temp=60` and `textured_plate_temp_initial_layer=65`. Smooth/hot plate behavior remains material- and printer-specific.

### EconoFil PLA (calibrated reference profile, 2026-07-01)

EconoFil is the calibrated reference for economic-tier PLA. Values below are the multi-nozzle profile anchors (apply unchanged to 0.4mm, 0.6mm, and 0.8mm). The standalone 0.25mm profile applies the standard 0.25mm deltas.

**KS1 0.4mm (brass nozzle)**:
- `nozzle_temperature`: 210°C, `nozzle_temperature_initial_layer_BRASS`: 220°C (first layer needs +10°C for PEI adhesion)
- `nozzle_temperature_HS`: 215°C (+5°C HS delta)
- `filament_flow_ratio`: 0.99, `pressure_advance`: 0.04, `filament_max_volumetric_speed`: 12
- Retraction: length 0.8, speed 40, deretraction 0, no wipe, no layer-change retract

**KX 0.4mm (hardened steel nozzle)**:
- `nozzle_temperature`: 210°C (this IS the HS print temp — the +5°C bump is baked in vs KS1's brass print value 205°C, since KX prints via HS keys)
- `filament_flow_ratio`: 0.99, `pressure_advance`: 0.025, `filament_max_volumetric_speed`: 12
- Retraction: length 1.2, speed 45, deretraction 30, z_hop_types "Slope Lift" (HS strings more; needs more aggressive retraction)

**Bed temps** (both printers): smooth/hot and textured 60/65; Silk 65/65; cool 40/45.

### Improved PLA+ nozzle temperatures (KS1 calibrated, raised to KS1 high-speed spec)

- BRASS: 225°C all layers, HS: 230°C all layers
- `nozzle_temperature_range_high`: 240°C, `nozzle_temperature_range_low`: 225°C

(PLA+ at 205°C was calibrated for bedslingers — KS1 at 600mm/s needs 225°C minimum to maintain melt quality.)

## Improved Profile Baseline (2026-07-01)

Improved profiles act as the parent overlay for third-party filament of each material tier. When adding a new brand, inherit from `Improved [material] @AC [printer] 0.4mm` and only override truly brand-specific keys (density, cost, calibration deltas).

### Bed temperatures by material family

| Family | Textured (body/init) | Smooth PEI (body/init) | Cool plate (body/init) |
|---|---|---|---|
| PLA / PLA+ / PLA Translucent | 60 / 65 | 60 / 65 | 40 / 45 |
| PLA Silk / PLA Silk Dual | 65 / 65 | 65 / 65 | 40 / 45 |
| PETG / PETG HS / PETG Translucent | (inherit 75) | (inherit 75) | 55 / 60 |

**PLA rationale**: smooth/hot and textured initial layer is +5°C above the 60°C body on both printers. PLA Silk uses 65°C for all layers.
**PETG rationale**: leave hot/textured inheriting from Anycubic parent (75°C — correct for PETG). Cool plate 55/60 explicit because system defaults are wrong for PETG.

### PLA-family retraction pattern (EconoFil-calibrated)

Applied to Improved PLA, PLA+, PLA Silk Dual, PLA Translucent. The multi-nozzle baseline carries the 0.4mm retraction anchor; the standalone 0.25mm profile applies a −0.2mm retraction delta. PLA Silk Dual keeps `filament_z_hop_types: "Spiral Lift"` (multi-color needs spiral for color-swap wipe reduction) — all others use "Slope Lift".

| Key | KS1 (brass) | KX (HS) |
|---|---|---|
| `filament_retraction_length` | 0.8 | 1.2 |
| `filament_retraction_speed` | 40 | 45 |
| `filament_deretraction_speed` | 0 | 30 |
| `filament_retract_when_changing_layer` | 0 | 0 |
| `filament_retraction_minimum_travel` | 1 | 1 |
| `filament_wipe` | 0 | 0 |
| `filament_z_hop` | 0.4 | 0.4 |

KX values are more aggressive because HS nozzle strings more than brass at equivalent print temp.

### PETG-family retraction

PETG retraction is material-specific and left untouched by the Improved baseline — PETG runs cooler and wetter than PLA, needs slower/lower-magnitude retraction (deret 25, ret_spd 30). Only spurious "0" values are corrected (removed to allow parent inheritance).

## Hardened Steel Temperature Rules (within a single nozzle size)

- `nozzle_temperature_BRASS` = base temperature
- `nozzle_temperature_initial_layer_BRASS` = initial layer temperature
- `nozzle_temperature_HS` = base + 5°C (PLA) or base + 10°C (PETG)
- `nozzle_temperature_initial_layer_HS` = initial + 5°C (PLA) or initial + 10°C (PETG)
- Validate: `nozzle_temperature_initial_layer_HS` ≤ `nozzle_temperature_range_high`
- Do NOT change `nozzle_temperature_range_low`

## ABS / ASA Group Rules

ABS and ASA require special handling not covered by the PLA/PETG/TPU transition tables.

### Required settings (all ABS/ASA profiles)
- `fan_max_speed: 10`, `fan_min_speed: 5` — must be explicitly set; KX system parent wrongly inherits 100/80
- `activate_air_filtration: 1` (KS1 only — KX has no filtration hardware, parent defaults to 0)
- `activate_chamber_temp_control: 1`, `chamber_temperature: 55`
- `dont_slow_down_outer_wall: 1`

### Temperature baseline (Anycubic ABS improved)
- `nozzle_temperature: 255`, `nozzle_temperature_initial_layer: 255`
- `nozzle_temperature_HS: 260`, `nozzle_temperature_initial_layer_HS: 260` (+5°C HS rule applies)
- `hot_plate_temp: 105`, `hot_plate_temp_initial_layer: 105`

### Nozzle availability
- 0.4mm, 0.6mm, 0.8mm only — no 0.25mm for ABS/ASA

---

## Matte PLA Adhesion Rules

Matte PLA has lower inter-layer adhesion and is more vulnerable to early thermal contraction than regular PLA. All matte profiles must include:

- `close_fan_the_first_x_layers: 4` — no fan for first 4 layers prevents thermal shock detach
- `full_fan_speed_layer: 8` — gradual ramp from layer 4 to 8 instead of instant full fan
- `filament_z_hop: 0.6` — matte leaves larger ooze blobs on travel; 0.4mm is insufficient clearance
- `fan_max_speed: 80`, `fan_min_speed: 60` — matte surface degrades with over-cooling (vs 100/100 regular PLA)
- `fan_cooling_layer_time: 80` — shorter threshold (vs 100 for regular PLA)

These are validated against the Bambu A1 profile source and community OrcaSlicer practice. The fan reduction is intentional — matte pigment cools faster and over-cooling causes surface roughness.

---

## Cool Plate (Smooth PEI) Temperature Rules

**Corrected 2026-12-01:** the previous 50/50 PETG and 35/40 PLA values below were wrong — this table now reflects the validated values, applied uniformly across both KS1 and KX.

| Material  | cool_plate_temp | cool_plate_temp_initial_layer | Notes |
|-----------|-----------------|-------------------------------|-------|
| PLA/PLA+  | **40**          | **45**                        | Both fields explicit, same on KS1 and KX |
| PETG      | **55**          | **60**                        | Both fields explicit, same on KS1 and KX. Never use bare PEI — glue stick mandatory as release agent |
| TPU       | 30              | 30                            | Light adhesion for flexible parts |
| ABS/ASA   | not set — keys omitted entirely | | ABS/ASA print on the hot/textured plate; `cool_plate_temp` and `cool_plate_temp_initial_layer` must not be present |

**PETG cool plate warning:** PETG bonds chemically to smooth PEI. At 70°C+ the bond becomes permanent and will tear the surface on removal. 55/60°C + glue stick is the safe combination.

## Reference MVS Table (0.4mm nozzle)

Calibrated baselines for high-speed Klipper printers (Kobra S1 has ~15% higher flow capacity than Kobra X due to better hotend thermistors/heater).

| Filament Type             | KX (mm³/s) | KS1 (mm³/s) |
|---------------------------|:-----------:|:-----------:|
| Rapid PLA / High Flow     | 23          | 27          |
| Rapid PLA+ / PLA+ 2.0     | 20          | 24          |
| Standard PLA+             | 16          | 19          |
| Standard PLA              | 13          | 16          |
| Matte PLA                 | 14          | 16          |
| Translucent PLA           | 8           | 8           |
| Silk / Dual Colour PLA    | 10          | 12          |
| Galaxy / Glitter PLA      | 13          | 15          |
| Glow in Dark PLA          | 13          | 15          |
| Carbon Fibre PLA (CF)     | 16          | 19          |
| Rapid PETG / HF / HS      | 18          | 21          |
| Standard PETG             | 13          | 15          |
| Translucent PETG          | 5           | 5           |
| PETG GF (Glass Fibre)     | 11          | 13          |
| PETG CF (Carbon Fibre)    | 12          | 14          |
| TPU Standard 95A          | 4           | 5           |
| TPU High Speed            | 8           | 10          |

**KX note:** KX values are reference baselines (not individually calibrated). KS1 values reflect actual calibration runs — do not change KS1 MVS without test print evidence.

*Translucent MVS values are clarity-mode caps. These profiles trade throughput for optical clarity (fan=0%, low speed, high temp). Standard translucent at normal speeds would use the previous 15/17 and 11/13 values.*

## Translucent Clarity Profile Rules

Translucent filaments require a fundamentally different approach from opaque materials. The goal is a single optical block, not fast throughput. Source: Bambu wiki on transparent PETG printing.

### Why fan=0%
Cooling fan freezes the extruded bead before it can fully flatten and fuse with the previous layer, trapping micro-bubbles. At 0% fan, layers melt into each other forming one continuous mass.

### PLA Translucent settings (Improved PLA Translucent base)
| Parameter | Value |
|---|---|
| `nozzle_temperature` (body) | 230°C (Brass) |
| `nozzle_temperature_initial_layer` | 235°C (Brass) |
| `nozzle_temperature_HS` / `_initial_layer_HS` | +5°C on each |
| `fan_max_speed` / `fan_min_speed` | 0% (all nozzle types) |
| `filament_flow_ratio` | 1.01 |
| `filament_max_volumetric_speed` | 8 mm³/s (flat across all nozzle sizes) |

### PETG Translucent settings (Improved PETG Translucent base)
| Parameter | KS1 value | KX value |
|---|---|---|
| `nozzle_temperature` (body, 0.4mm Brass) | 260°C | 252°C |
| `nozzle_temperature_initial_layer` | 260°C | 252°C |
| `nozzle_temperature_HS` / `_initial_layer_HS` | +10°C | +10°C |
| `fan_max_speed` / `fan_min_speed` | 0% | 0% |
| `filament_max_volumetric_speed` | 5 mm³/s (flat across all nozzle sizes) | 5 mm³/s (flat across all nozzle sizes) |

KX runs ~8°C cooler than KS1 to prevent heat-creep in the multi-channel ACE toolhead at slow print speeds.

### Nozzle size and translucent variants
Translucent profiles use the same temperature and MVS values for 0.4mm, 0.6mm, and 0.8mm nozzles. The standalone 0.25mm profile copies the material-specific system MVS and synchronizes it across KS1/KX; temperature is copied and retraction is −0.2mm.

### Brand profiles
All brand PETG translucent profiles (Prusament, ESun, Sovol, IEMAI) are derived from `Improved PETG Translucent @AC KS1/KX 0.4mm` and flattened. Brands with their own calibrated temps (Sovol 235°C, IEMAI 250°C) retain those values in the standalone profile.

## Nozzle MVS Rules (updated 2026-07-28)

MVS is flat across 0.4mm, 0.6mm, and 0.8mm nozzles — no multipliers apply. Dwell time in the melt zone is determined by MVS / filament_cross_section, which is independent of nozzle orifice size at constant MVS.

For 0.25mm, use the material-specific MVS from the matching Anycubic/system profile. Do not apply a universal 3 mm³/s cap. KS1 and KX siblings for the same product/nozzle must have the same MVS, with KX as source of truth except KINGROON.

## Profile Format Rules (slicer-compatible simplified format)

As of 2026-12-01 active profiles use the format actually produced by Anycubic Slicer Next on save:

1. Omit JSON `type`, `setting_id`, and `instantiation`; the slicer removes them on save.
2. Keep stable `filament_id` and `filament_type`.
3. Keep `inherits=""` in active selectable profiles.
4. Match filename stem, `name`, `filament_settings_id`, and paired `.info setting_id`.
5. Use `.info base_id` for the source system/manufacturer setting identity.
6. Keep the profile's resolved effective values; this is not a parent-overlay child format.

## Editing Workflow

1. Select the correct source-of-truth profile and resolve its effective values.
2. Apply KS1/KX hardware deltas and preserve calibrated flow, PA, cooling, and temperature behavior.
3. For 0.25mm, keep nozzle temperature equal to the parent (0°C delta for PLA/PETG), use the material-specific system MVS, synchronize it across KS1/KX, and apply −0.2mm retraction in a standalone flattened profile.
4. Keep `inherits=""` in every active custom filament profile.
5. Validate JSON, identities, product IDs, `.info setting_id/base_id`, and compatibility.
6. Restart the slicer and inspect the log for `user/651589` load errors.
7. Save one affected profile in the UI and confirm no duplicate file is created.

## Validation Checklist

After filament edits, verify:
- JSON syntax parses successfully.
- Active filament `inherits` is `""`; any process/machine inheritance target exists.
- Profile IDs and info setting_id remain aligned.
- Compatibility matches printer and nozzle intent.
- Safety constraints remain valid.

