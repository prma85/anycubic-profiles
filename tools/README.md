# Profile maintenance tools

## Synchronize sibling MVS

Report Kobra S1/Kobra X MVS drift:

```powershell
python tools\sync_sibling_mvs.py --repo .
```

Apply the documented source-of-truth direction (KINGROON: KS1 to KX; all others: KX to KS1):

```powershell
python tools\sync_sibling_mvs.py --repo . --apply
```

For automation, add `--json`.
