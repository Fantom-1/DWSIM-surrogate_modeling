"""
Generate and audit the pilot DOE manifest.

No DWSIM execution occurs here.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from config.design_config import (
    PILOT_SIZE,
    PILOT_POOL_SIZE,
    SOBOL_SEED_PILOT,
)

from doe.sobol_generator import generate_balanced_design
from doe.constraints import validate_manifest


OUTPUT = (
    PROJECT_ROOT
    / "data"
    / "manifests"
    / "pilot_doe_manifest.csv"
)


def main():

    print("=" * 70)
    print("PILOT DOE MANIFEST GENERATION")
    print("=" * 70)

    print()
    print("Project root :", PROJECT_ROOT)
    print("Output       :", OUTPUT)
    print("DOE points   :", PILOT_SIZE)
    print("Sobol seed   :", SOBOL_SEED_PILOT)
    print("Pool size    :", PILOT_POOL_SIZE)

    print()

    design = generate_balanced_design(
        total_size=PILOT_SIZE,
        seed=SOBOL_SEED_PILOT,
        pool_size=PILOT_POOL_SIZE,
    )

    if len(design) != PILOT_SIZE:
        raise RuntimeError(
            f"Generated {len(design)} rows, "
            f"expected {PILOT_SIZE}."
        )

    errors = validate_manifest(design)

    if errors:

        print("MANIFEST VALIDATION FAILED")
        print("-" * 70)

        for error in errors:
            print(error)

        raise RuntimeError(
            f"Manifest validation failed with "
            f"{len(errors)} error(s)."
        )

    if not design:
        raise RuntimeError(
            "DOE generator returned an empty design."
        )

    if OUTPUT.exists():
        raise FileExistsError(
            f"Pilot manifest already exists:\n"
            f"{OUTPUT}\n"
            "Delete the existing manifest before "
            "generating a new pilot dataset."
        )

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fieldnames = list(
        design[0].keys()
    )

    with OUTPUT.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(design)

    print()
    print("Generated:", len(design))
    print("Expected :", PILOT_SIZE)
    print()
    print("Manifest :", OUTPUT)
    print()
    print("Manifest QC: PASSED")
    print()
    print("No DWSIM simulations were executed.")


if __name__ == "__main__":
    main()