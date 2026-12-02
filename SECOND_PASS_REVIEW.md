# Second-Pass Independent Validation — 2026-12-01

Scope: independent re-derivation of the prior migration/audit's claims. Read-only.
No profile files were modified. Reproduced `python scripts/full_audit.py` and
`python scripts/final_mvs_audit.py` from repo root; both ran clean and the
regenerated `AUDIT_REPORT.md` matches the committed one (194 profiles, 0 ERROR,
207 WARN, 0 INFO) — the report in the repo is reproducible, not stale.

`git status --short`, `git diff --stat`, and `git diff --check` all came back
empty/clean — no uncommitted profile changes, no CRLF/whitespace issues.

## Verdict

**Partial pass.** The bulk formatting/flattening work (banned-key removal,
`inherits=""`, naming aliasing, `.info` pairing) is real and mostly correct on
every file sampled. However, the audit tooling itself has a structural blind
spot introduced by the flattening policy, and that blind spot is hiding at
least one real, user-facing defect (a missing active KINGROON KS1 identity
family) plus a stray mis-named/mis-scoped profile. The "0 errors, 207
warnings, all warnings previously triaged as fine" framing is **not fully
supported** — a subset of the 207 warnings are genuine unprotected defects
that should be fixed, not filed away.

## Confirmed real issues: 4

### 1. `full_audit.py`'s nozzle-delta and MVS-scaling checks (`E-nozzle-temp`,
`E-nozzle-mvs`) are dead code under the current flattening policy — HIGH impact on audit trustworthiness

`scripts/full_audit.py` section E only fires when `inh in user_profiles`,
where `inh = d.get('inherits','')`. Every active profile now has
`"inherits": ""` by design (the 2026-12-01 flattening policy). `""` is never a
key in `user_profiles`, so this branch can never execute for any of the 194
active profiles. Confirmed empirically: every sampled active file (`KINGROON
PLA @AC KS1 0.25mm.json`, `KINGROON PLA @AC KX.json`, `KINGROON PLA @AC KX
0.25mm.json`, etc.) has `inherits: ""`.

Net effect: the 0.25mm temperature-delta (−5°C), MVS-cap (3 mm³/s), and
retraction-delta checks are not actually being run against any profile right
now. The "0.25mm deltas correct" claim and the "0 nozzle-temp-delta warnings"
result are not evidence of correctness — the check that would catch an error
here cannot fire. I spot-checked several 0.25mm profiles by hand against
their stated parent and the deltas were arithmetically correct (e.g.
`KINGROON PLA @AC KS1 0.25mm`: 220→215, MVS 12→3), so I did not find an actual
delta miscalculation in the sample — but this is luck/manual verification,
not tooling coverage. The same dead-code pattern likely affects any future
delta mistake silently.

Recommendation: fix `full_audit.py` section E to compare each 0.25mm (or
0.6/0.8mm, if those come back) file directly against its *named* multi-nozzle
sibling (strip the trailing size token from `name` and look up that file in
`user_profiles`), not via the `inherits` chain. Section C's cool-plate check
has the same `'@Anycubic Kobra' in inh` precondition and is equally
non-functional post-flattening — same fix needed there.

### 2. Five KINGROON KS1 products have a 0.25mm child but no 0.4/0.6/0.8mm parent — CONFIRMED real gap, not protected-family noise

In `filament/`, these active files exist:
- `KINGROON PLA @AC KS1 0.25mm.json`
- `KINGROON PLA HS @AC KS1 0.25mm.json`
- `KINGROON PLA Matte @AC KS1 0.25mm.json`
- `KINGROON PLA Silk @AC KS1 0.25mm.json`
- `KINGROON PLA+ @AC KS1 0.25mm.json`

None of their expected multi-nozzle parents (`KINGROON PLA @AC KS1.json`,
`KINGROON PLA HS @AC KS1.json`, etc. — no `0.25mm` suffix) exist anywhere in
`filament/`. The KX side is complete (`KINGROON PLA @AC KX.json` and its
0.25mm child both exist). The derivation source for KS1 still exists, but
only in `filament/base/` under the old pre-migration naming (`KINGROON PLA
@Anycubic Kobra S1 0.4 nozzle.json`, with `compatible_printers` scoped to
0.4mm only, old-style identity) — i.e. the "source of truth" copy is sitting
in the non-selectable derivation folder and was apparently never
materialized into the active `@AC KS1` identity before the audit's duplicate
check would catch it (there's no name collision, just a missing file, so
`full_audit.py`'s A-duplicate / A-info checks can't catch an absence).

User impact: on the actual KS1 printer at 0.4/0.6/0.8mm nozzle, KINGROON PLA,
PLA HS, PLA Matte, PLA Silk, and PLA+ are **not selectable at all** — only
the 0.25mm variant shows up. This contradicts both the filament/README.md
inventory claim ("Multi-nozzle (0.4/0.6/0.8mm): 104" vs the actual 134 files
present — the counts in the doc are stale/wrong either way) and the explicit
"KINGROON: KS1 0.4mm is source of truth" rule, which presupposes that file
exists as an active, selectable profile.

Recommendation: materialize the five missing `KINGROON [variant] @AC KS1`
files in `filament/` from the corresponding `filament/base/...0.4 nozzle`
source, flattened per the standard format, `compatible_printers` covering
0.4/0.6/0.8mm KS1.

### 3. `KINGROON PETG Large @Anycubic Kobra S1 0.4 nozzle.json` — stray, mis-named, mis-scoped active profile

This file lives directly in `filament/` (an active/selectable location, not
`filament/base/`), but:
- Uses the pre-migration naming convention (`@Anycubic Kobra S1 0.4 nozzle`)
  instead of `@AC KS1`, violating the naming rule and breaking the
  filename-stem/name/`filament_settings_id`/`.info setting_id` alignment with
  every other active profile in the repo (it's internally self-consistent,
  but inconsistent with the rest of the library).
- `compatible_printers` is `null`/absent in the JSON (confirmed via direct
  read) — every other active filament file has a populated
  `compatible_printers` list; this one has none, which is itself inconsistent
  with "one profile per material per printer covers 0.4/0.6/0.8mm nozzles via
  `compatible_printers`."
- `nozzle_temperature_HS` (250) equals `nozzle_temperature` (250) — a +0°C
  Hardened Steel delta on a PETG profile, where the rule requires +10°C. This
  product ("PETG Large") is not on the protected-family list, so this is not
  a protected calibration being second-guessed — it's a plain rule violation.

Recommendation: rename/relocate to `KINGROON PETG Large @AC KS1.json` (or fold
into the existing `KINGROON PETG @AC KS1` family if "Large" isn't a real
distinct product), add `compatible_printers`, and fix the HS delta to 260 (or
confirm intentional 2026-07 thermal exception with evidence, per the
numeric-tuning gates).

### 4. A handful of the 24 `D-hs` warnings are real unprotected-family bugs, not "fine to leave"

Checked each `D-hs` entry against the protected-family list in the task brief.
Most are either protected (Duramic, Soleyin, KINGROON-on-KS1 0.25mm) and
therefore correctly left alone, or are first-layer-warmup deltas within the
tool's own ±5°C tolerance band (ignorable). But three are neither protected
nor within tolerance and look like genuine defects:

- `Bambu ABS @AC KS1`: `BRASS=260 != base=270`, and
  `initial_layer_BRASS=260 vs initial_layer=270 (delta=-10)`. ABS is not
  covered by "Bambu Lab PLA and direct variants" protection. A 10°C
  BRASS/base mismatch on a non-HS key is a data-integrity problem (BRASS
  should just equal base per the HS rule), not a calibration choice.
- `Econofil PETG-CF @AC KS1`: `nozzle_temperature_HS=260 vs base=275: delta=-15, expected +10`.
  The protected list has `EconoFil PLA` only — PETG-CF is a different product
  and not protected. A −15°C "Hardened Steel" delta (i.e. HS is *cooler* than
  brass) is backwards and should be corrected to base+10=285 (or the
  base/HS assignment is swapped — needs a human check of which number is
  actually the brass value before blindly adding 10).
- `Improved PLA+ @AC KS1` and `Improved PLA+ @AC KS1 0.25mm`: BRASS≠base by
  10–15°C and HS delta +10/+15 instead of +5. "Improved" is the generic
  brand-overlay baseline (not itself on the protected list — protection
  applies to specific brand calibrations derived *from* Improved, not to
  Improved itself per the task brief), so this should be corrected to keep
  the baseline rule-compliant, since every brand profile derived from it
  inherits (historically) this error pattern.

Recommendation: before fixing, re-verify with the user whether "Improved
PLA+" was intentionally recalibrated to KS1 high-speed spec (filament/README.md
does mention "Improved PLA+ nozzle temperatures... raised to KS1 high-speed
spec" with BRASS=225 base, HS=230 — i.e. a documented +5 delta at 225→230).
The audit's flagged instance range (220/210, 215/205) doesn't match that
documented baseline value, suggesting either a different, undocumented
calibration pass touched these files afterward, or the documented baseline in
filament/README.md is itself stale. This one needs a user decision, not a
blind fix.

## Classification of the remaining ~203 of 207 warnings: acceptable / intentional

- **183 `A-format` (banned key presence: `bed_type`, `filament_load_time`,
  `filament_unload_time`)** — all on KS1 profiles only. Spot-checked 6 across
  PLA/PETG/TPU/protected and unprotected brands; all three keys are present
  with the same literal values (`'High Temp Plate'`, `'42'`, `'0'`) on every
  flagged file, strongly suggesting these came from a single KS1 source
  template and were never stripped. They are in the `BANNED_KEYS` set in the
  script (meaning the author intends them gone) but the script only emits
  `WARN`, not `ERROR`, for these three specific keys — so this looks like a
  deliberate "flag but don't block" choice already baked into the tooling,
  consistent with "warnings needing classification," not a missed defect.
  These are genuinely cosmetic (slicer ignores unknown/stale keys) but should
  be cleaned up for hygiene; low priority, bulk-fixable in one pass across all
  183 instances (3 keys × 61 files) since the keys and values are identical
  everywhere. Zero KX files are affected.
- **~18–21 of the 24 `D-hs` entries** — correctly protected-family noise or
  within-tolerance first-layer warmups; see classification above. Only the 3
  called out in finding #4 need action.

## Spot-checks that passed (prior-pass claims independently re-derived as TRUE)

- `inherits=""` flattening: true on every file sampled (10+ files across
  KS1/KX, PLA/PETG, protected/unprotected).
- `filament_prime_volume` removal: confirmed absent from `BANNED_KEYS` matches
  and not present in any sampled file; also explicitly in the script's banned
  set.
- KS1/KX cross-inheritance: `full_audit.py` section H reports 0 errors; spot
  check of `compatible_printers` on 8 files across both printers confirms no
  cross-listing.
- Material-first renames (`Creality PLA Hyper Galaxy`, `Elegoo PETG Rapid`,
  `Elegoo PLA+ Rapid`, `Prusament PETG Galaxy`, `IBoss PLA+ Matte`) — present
  under the new names; `Polymaker PolyLite PLA` preserved as the exception.
  Checked via the `A-identity`/`A-info` zero-error result plus direct
  filename listing.
- Prusament PETG temperature correction: `Prusament PETG @AC KS1` = 250°C
  base / 260°C HS (+10, correct PETG delta); `Prusament PETG Translucent` =
  260/270. Both internally consistent and plausibly "higher-temp corrected."
- `filament_id` stability across KS1/KX/0.25mm variants of one product:
  verified on KINGROON PLA family — `Pe6f1e06` shared across KX, KX 0.25mm,
  KS1 0.25mm (the one case where the KS1 0.4mm sibling is itself missing —
  see finding #2).
- Process acceleration rule (HQ=4000, Optimal/SD/Draft=6500): verified across
  ~60 grep hits in `process/`; every generically-named HQ/Optimal/SD/Draft
  file matches; specialty use-case profiles (Action Figures, Book Nook,
  Rubber Duck, ABS-ASA, Translucent Vase/Solid, Tools & Home Improvement,
  etc.) correctly use their own documented non-4000/6500 values per the
  "Specialized Use-Case Profiles" carve-out — not a rule violation.
- PETG support-Z / bridge_flow divergence: not touched, not flagged by the
  audit, consistent with "intentional, leave alone."

## Doc-rot note (not a profile bug, but worth flagging to the user)

`filament/README.md`'s "Inventory Snapshot" states "Multi-nozzle (0.4/0.6/
0.8mm): 104" and "0.25mm: 90" (104+90=194). Actual current counts: 134
multi-nozzle-named files and 60 `0.25mm`-suffixed files (134+60=194 — total
matches, split doesn't). This is a documentation accuracy issue in the
in-progress doc changes already called out as "documentation-only, review but
don't revert" — flagging for the user to correct the numbers, not asking you
to revert anything.

## Top-level recommendation

1. Fix `scripts/full_audit.py` sections C and E to key off the profile's own
   `name` (strip the nozzle-size suffix) rather than the now-always-empty
   `inherits` chain, so the audit actually re-validates nozzle deltas going
   forward.
2. Materialize the 5 missing `KINGROON [...] @AC KS1` multi-nozzle files from
   `filament/base/`.
3. Fix or relocate `KINGROON PETG Large @Anycubic Kobra S1 0.4 nozzle.json`
   (naming, missing `compatible_printers`, HS delta).
4. Get a user decision on `Improved PLA+` and `Econofil PETG-CF` HS/BRASS
   deltas (documented-baseline mismatch) before touching them — don't auto-fix.
5. Bulk-strip the 3 banned legacy keys (`bed_type`, `filament_load_time`,
   `filament_unload_time`) from the 61 affected KS1 files as a low-risk
   hygiene pass once the above are resolved.
