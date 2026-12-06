# CLAUDE.md — user/651589 Repository

This is the authoritative Claude Code instruction file for the `user/651589` git repository.
The parent `CLAUDE.md` at the root AppData folder covers the overall program structure.
This file covers the **git-tracked repository** specifically.

## Repository Identity

- **Path:** `C:\Users\pandrade\AppData\Roaming\AnycubicSlicerNext\user\651589`
- **Purpose:** Custom filament, process, and machine profiles for Anycubic Kobra S1 and Kobra X
- **Slicer:** Anycubic Slicer Next (OrcaSlicer-based)
- **Git remote:** tracked; commit and push when asked

## Documentation Map

Read in this order before editing:

1. **`SKILLS.md`** — complete knowledge base: printer hardware, slicer architecture, filament logic, KS1 vs KX differences, troubleshooting patterns
2. **`.github/copilot-instructions.md`** — authoritative editing policy, validation gates, naming rules, nozzle transition tables
3. **`README.md`** — repository architecture, machine overlay notes, S1 vs X strategy
4. **`process/README.md`** or **`filament/README.md`** — domain-specific guidance


## Git Workflow

```bash
# Always run from user/651589 — this is the git root
git add <specific files>
git commit -m "Description"
git push
```

Never `git add .` — this can accidentally include gcode files, thumbnails, or logs.
Stage only the profiles that were intentionally changed.

## Three-Tier Architecture (Quick Reference)

```
Machine  →  Filament  →  Process
(hardware)  (material)  (strategy)
```

- **Machine:** `machine/` — nozzle type, retraction, acceleration limits
- **Filament:** `filament/` — temps, flow, PA, cooling — **printer-scoped, never merge KS1/KX**
- **Process:** `process/` — layer height, speeds, supports — **shared across S1+X per nozzle**

## Critical Rules (Never Violate)

- Never cross-inherit KS1 and KX filament families
- Never remove `version` from any profile
- Never modify files under `system/Anycubic/` (vendor defaults, not git-tracked)
- Never exceed layer height > 0.75 × nozzle diameter
- Hardened Steel temp: +5°C on HS keys for PLA, +10°C for PETG — never on range_low/range_high
- Active non-Silk PLA profiles on KS1 and KX use 60/65°C for smooth/hot and textured body/initial values; Silk uses 65/65°C, including 0.25mm variants
- Active custom filament profiles are fully materialized and use `inherits=""`; derive from the correct system/manufacturer source, then flatten the effective result
- Product aliases are material-first: `{Vendor} {Material} {Variant}`, for example `Creality PLA Hyper Galaxy` and `Elegoo PETG Rapid`
- Preserve established commercial product names where the official line places the material later, such as `Polymaker PolyLite PLA`
- Internal file stem, `name`, and `filament_settings_id` match exactly and retain the `@AC KS1/KX` target suffix; the UI displays the alias before `@`
- `filament_vendor` must match the leading vendor/product-family token in `name`; do not leave Improved/brand profiles marked as Generic
- Treat `+` as a variant token and preserve the slicer's exact saved spacing, for example `Sunlu PLA +`; never force a slicer-generated `PLA +` identity back to `PLA+`
- Keep a stable `filament_id` shared by KS1/KX/nozzle variants of the same product; different products must have different IDs
- Custom JSON follows the slicer-saved format: keep `filament_id`, `filament_type`, `filament_settings_id`, and `version`; omit JSON `type`, `setting_id`, and `instantiation`
- `.info` files use `sync_info=update`, empty `user_id`, matching `setting_id`, and the source system `base_id`
- Do not keep duplicate selectable profiles in `filament/base/`; every active identity maps to one JSON file
- `filament_type` remains the base material (`PLA`, `PETG`, etc.); `+`, Matte, Silk, Rapid, HS, Galaxy, and similar words are product variants, not material types

## File Pair Rule

Every `.json` profile must have a matching `.info` file with aligned `setting_id`.
When creating new profiles, always create both files.
For case-only renames on Windows, rename through a temporary filename before applying the final uppercase/canonical name.

## Validation

Before completing profile changes:
- Run `python scripts/full_audit.py`
- Run `python scripts/final_mvs_audit.py`
- Restart Anycubic Slicer Next and verify the final loader log has zero `user/651589` profile errors
- Save one affected profile in the UI and confirm it updates the existing file pair without creating a duplicate

## Scope of This Repo

Only `user/651589/` is git-tracked. Do not commit:
- `system/Anycubic/` (vendor defaults)
- `log/` (slicer debug logs)
- `*.gcode` files
- Thumbnail or cache files
