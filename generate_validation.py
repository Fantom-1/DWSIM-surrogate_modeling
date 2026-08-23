"""
Generate and audit the independent 125-point validation DOE manifest.

No DWSIM execution occurs here.

The validation DOE is generated only after development-model
selection has been frozen and must remain completely independent
of model training, tuning, and selection.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from config.design_config import (
    INDEPENDENT_VALIDATION_SIZE,
    SOBOL_SEED_VALIDATION,
)

from doe.sobol_generator import (
    calculate_configuration_quotas,
    generate_balanced_design,
)

from doe.constraints import validate_manifest


# ============================================================================
# VALIDATION DOE SETTINGS
# ============================================================================

POOL_SIZE = 512


OUTPUT = (
    PROJECT_ROOT
    / "data"
    / "manifests"
    / "validation_doe_manifest.csv"
)


def main():

    print("=" * 70)
    print("INDEPENDENT VALIDATION DOE MANIFEST GENERATION")
    print("=" * 70)

    print()
    print("Project root :", PROJECT_ROOT)
    print("Output       :", OUTPUT)
    print(
        "DOE points   :",
        INDEPENDENT_VALIDATION_SIZE,
    )
    print(
        "Sobol seed   :",
        SOBOL_SEED_VALIDATION,
    )
    print(
        "Pool size    :",
        POOL_SIZE,
    )

    # ------------------------------------------------------------------------
    # Configuration allocation
    # ------------------------------------------------------------------------

    targets = calculate_configuration_quotas(
        INDEPENDENT_VALIDATION_SIZE
    )

    print()
    print("Target configuration allocation:")

    for configuration_id, count in targets.items():

        print(
            f"  {configuration_id}: {count}"
        )

    # ------------------------------------------------------------------------
    # Never overwrite an existing validation manifest
    # ------------------------------------------------------------------------

    if OUTPUT.exists():

        raise FileExistsError(
            f"Validation manifest already exists:\n"
            f"{OUTPUT}\n"
            "Delete the existing manifest only if you "
            "explicitly intend to regenerate the "
            "independent validation DOE."
        )

    # ------------------------------------------------------------------------
    # Generate Sobol-based balanced design
    # ------------------------------------------------------------------------

    rows = generate_balanced_design(
        total_size=INDEPENDENT_VALIDATION_SIZE,
        seed=SOBOL_SEED_VALIDATION,
        pool_size=POOL_SIZE,
    )

    # ------------------------------------------------------------------------
    # Size check
    # ------------------------------------------------------------------------

    if len(rows) != INDEPENDENT_VALIDATION_SIZE:

        raise RuntimeError(
            f"Generated {len(rows)} rows, "
            f"expected "
            f"{INDEPENDENT_VALIDATION_SIZE}."
        )

    # ------------------------------------------------------------------------
    # Manifest validation
    # ------------------------------------------------------------------------

    errors = validate_manifest(rows)

    if errors:

        print()
        print("MANIFEST VALIDATION FAILED")
        print("-" * 70)

        for error in errors:
            print(error)

        raise RuntimeError(
            "Validation manifest failed with "
            f"{len(errors)} error(s)."
        )

    if not rows:

        raise RuntimeError(
            "Validation DOE generator returned "
            "an empty design."
        )

    # ------------------------------------------------------------------------
    # Write manifest
    # ------------------------------------------------------------------------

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

    # ------------------------------------------------------------------------
    # Final report
    # ------------------------------------------------------------------------

    print()
    print("Generated :", len(rows))
    print(
        "Expected  :",
        INDEPENDENT_VALIDATION_SIZE,
    )

    print()
    print("Configuration allocation:")

    actual_counts = {}

    for row in rows:

        configuration_id = (
            row["configuration_id"]
        )

        actual_counts[
            configuration_id
        ] = (
            actual_counts.get(
                configuration_id,
                0,
            )
            + 1
        )

    for configuration_id in targets:

        print(
            f"  {configuration_id}: "
            f"{actual_counts.get(configuration_id, 0)}"
        )

    print()
    print("Manifest :", OUTPUT)
    print()
    print("Manifest QC: PASSED")
    print()
    print(
        "Independent validation DOE generated."
    )
    print(
        "No DWSIM simulations were executed."
    )
    print(
        "No model training/tuning/selection "
        "was performed."
    )


if __name__ == "__main__":
    main()