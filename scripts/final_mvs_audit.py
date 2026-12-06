import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from sync_sibling_mvs import load_profiles, mismatches  # noqa: E402


found = mismatches(load_profiles(ROOT / "filament"))
if found:
    print(f"MVS sibling mismatches ({len(found)}):")
    for item in found:
        print(
            f"  {item['alias']} [{item['nozzle']}]: "
            f"{item['target_printer']} {item['target_mvs']} != "
            f"{item['source_printer']} {item['source_mvs']}"
        )
    raise SystemExit(1)

print("CLEAN: all Kobra S1/Kobra X siblings use the same MVS.")
print("KINGROON uses KS1 as source; all other families use KX as source.")
