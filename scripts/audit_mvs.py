import runpy
from pathlib import Path


runpy.run_path(
    str(Path(__file__).resolve().parent / "final_mvs_audit.py"),
    run_name="__main__",
)
