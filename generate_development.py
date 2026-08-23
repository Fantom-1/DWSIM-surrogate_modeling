"""
Generate and audit the reproducible 500-point development DOE manifest.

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
    DEVELOPMENT_SIZE,
    SOBOL_SEED_DEVELOPMENT,
)

from doe.sobol_generator import (
    calculate_configuration_quotas,
    generate_balanced_design,
)

from doe.constraints import validate_manifest


OUTPUT = (
    PROJECT_ROOT
    / "data"
    / "manifests"
    / "development_doe_manifest.csv"
)

POOL_SIZE = 1024


def main():

    print("=" * 70)
    print("DEVELOPMENT DOE MANIFEST GENERATION")
    print("=" * 70)

    print()
    print("Project root :", PROJECT_ROOT)
    print("Output       :", OUTPUT)
    print("DOE points   :", DEVELOPMENT_SIZE)
    print("Sobol seed   :", SOBOL_SEED_DEVELOPMENT)
    print("Pool size    :", POOL_SIZE)

    targets = calculate_configuration_quotas(
        DEVELOPMENT_SIZE
    )

    print()
    print("Target configuration allocation:")

    for configuration_id, count in targets.items():

        print(
            f"  {configuration_id}: {count}"
        )

    if OUTPUT.exists():

        raise FileExistsError(
            f"Development manifest already exists:\n"
            f"{OUTPUT}\n"
            "Delete the existing manifest before "
            "generating a new development dataset."
        )

    rows = generate_balanced_design(
        total_size=DEVELOPMENT_SIZE,
        seed=SOBOL_SEED_DEVELOPMENT,
        pool_size=POOL_SIZE,
    )

    if len(rows) != DEVELOPMENT_SIZE:

        raise RuntimeError(
            f"Generated {len(rows)} rows, "
            f"expected {DEVELOPMENT_SIZE}."
        )

    errors = validate_manifest(rows)

    if errors:

        print()
        print("MANIFEST VALIDATION FAILED")
        print("-" * 70)

        for error in errors:
            print(error)

        raise RuntimeError(
            f"Manifest validation failed with "
            f"{len(errors)} error(s)."
        )

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fieldnames = list(
        rows[0].keys()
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
        writer.writerows(rows)

    print()
    print("Generated:", len(rows))
    print("Expected :", DEVELOPMENT_SIZE)
    print()
    print("Manifest :", OUTPUT)
    print()
    print("Manifest QC: PASSED")
    print()
    print("No DWSIM simulations were executed.")


if __name__ == "__main__":
    main()