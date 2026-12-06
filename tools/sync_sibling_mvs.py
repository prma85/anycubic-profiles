#!/usr/bin/env python3
"""Report or synchronize MVS values between Kobra S1 and Kobra X siblings."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path


PROFILE_RE = re.compile(
    r"^(?P<alias>.+) @AC (?P<printer>KX|KS1)(?P<nozzle> 0\.25mm)?$"
)


def normalize_alias(alias: str) -> str:
    alias = alias.replace("PLA+", "PLA +")
    if alias.startswith("Bambu Lab "):
        alias = "Bambu " + alias.removeprefix("Bambu Lab ")
    return alias


def profile_key(name: str) -> tuple[str, str] | None:
    match = PROFILE_RE.match(name)
    if not match:
        return None
    return (
        normalize_alias(match.group("alias")),
        "0.25mm" if match.group("nozzle") else "multi",
    )


def profile_printer(name: str) -> str | None:
    match = PROFILE_RE.match(name)
    return match.group("printer") if match else None


def same_mvs(left: object, right: object) -> bool:
    def numeric(value: object) -> float | None:
        if isinstance(value, list):
            value = value[0] if value else None
        try:
            return float(str(value))
        except (TypeError, ValueError):
            return None

    left_number = numeric(left)
    right_number = numeric(right)
    if left_number is not None and right_number is not None:
        return abs(left_number - right_number) < 0.000001
    return left == right


def load_profiles(filament_dir: Path) -> dict[tuple[str, str], dict[str, tuple[Path, dict]]]:
    groups: dict[tuple[str, str], dict[str, tuple[Path, dict]]] = defaultdict(dict)
    for path in sorted(filament_dir.glob("*.json")):
        with path.open(encoding="utf-8") as stream:
            data = json.load(stream)
        key = profile_key(str(data.get("name", "")))
        printer = profile_printer(str(data.get("name", "")))
        if key is None or printer is None:
            continue
        if printer in groups[key]:
            raise ValueError(f"Duplicate {printer} profile for {key}: {groups[key][printer][0]} and {path}")
        groups[key][printer] = (path, data)
    return groups


def mismatches(groups: dict[tuple[str, str], dict[str, tuple[Path, dict]]]) -> list[dict]:
    results = []
    for (alias, nozzle), profiles in sorted(groups.items()):
        if not {"KS1", "KX"}.issubset(profiles):
            continue
        source_printer = "KS1" if alias.startswith("KINGROON ") else "KX"
        target_printer = "KX" if source_printer == "KS1" else "KS1"
        source_path, source = profiles[source_printer]
        target_path, target = profiles[target_printer]
        source_value = source.get("filament_max_volumetric_speed")
        target_value = target.get("filament_max_volumetric_speed")
        if not same_mvs(source_value, target_value):
            results.append(
                {
                    "alias": alias,
                    "nozzle": nozzle,
                    "source_printer": source_printer,
                    "source_path": str(source_path),
                    "target_printer": target_printer,
                    "target_path": str(target_path),
                    "source_mvs": source_value,
                    "target_mvs": target_value,
                }
            )
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path.cwd(),
        help="Repository root (default: current directory)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Copy source MVS values into target siblings",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON",
    )
    args = parser.parse_args()

    groups = load_profiles(args.repo / "filament")
    found = mismatches(groups)

    if args.apply:
        for item in found:
            target_path = Path(item["target_path"])
            with target_path.open(encoding="utf-8") as stream:
                data = json.load(stream)
            data["filament_max_volumetric_speed"] = item["source_mvs"]
            target_path.write_text(
                json.dumps(data, indent=4, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

    if args.json:
        print(
            json.dumps(
                {
                    "mode": "apply" if args.apply else "report",
                    "mismatch_count": len(found),
                    "mismatches": found,
                },
                indent=2,
            )
        )
    elif not found:
        print("CLEAN: all Kobra S1/Kobra X siblings use the same MVS")
    else:
        print(f"{len(found)} MVS mismatch(es)")
        for item in found:
            print(
                f"{item['alias']} [{item['nozzle']}]: "
                f"{item['target_printer']} {item['target_mvs']} <- "
                f"{item['source_printer']} {item['source_mvs']} "
                f"({item['target_path']})"
            )
        if args.apply:
            print("Applied source MVS values to all target siblings.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
