#!/usr/bin/env python
"""Install the Duplicate for Relabeling action into the active Label Studio environment."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


ACTION_FILENAME = "duplicate_for_relabeling.py"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the destination without changing the Label Studio installation.",
    )
    args = parser.parse_args()

    source = Path(__file__).resolve().with_name(ACTION_FILENAME)
    if not source.is_file():
        print(f"ERROR: {ACTION_FILENAME} must be in the same folder as this installer.", file=sys.stderr)
        return 1

    try:
        import label_studio
    except ImportError:
        print(
            "ERROR: Label Studio is not installed in this Python environment.\n"
            "Activate the Conda environment that contains Label Studio, then run this script again.",
            file=sys.stderr,
        )
        return 1

    target = Path(label_studio.__file__).resolve().parent / "data_manager" / "actions" / ACTION_FILENAME
    if not target.parent.is_dir():
        print(f"ERROR: Label Studio actions folder was not found: {target.parent}", file=sys.stderr)
        return 1

    print(f"Label Studio: {Path(label_studio.__file__).resolve().parent}")
    print(f"Action target: {target}")

    if args.dry_run:
        print("Dry run complete; no files were changed.")
        return 0

    try:
        shutil.copy2(source, target)
    except OSError as exc:
        print(f"ERROR: Could not install the action: {exc}", file=sys.stderr)
        return 1

    print("Installed successfully.")
    print("Restart Label Studio, then select tasks in Data Manager and choose:")
    print("Actions -> Duplicate for Relabeling")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
