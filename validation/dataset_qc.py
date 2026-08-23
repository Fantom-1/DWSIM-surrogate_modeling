"""
Reusable DOE manifest QC checks.

Usage:
    python -u validation/dataset_qc.py <manifest_path>
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path


# ----------------------------------------------------------------------
# Project root
# ----------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ----------------------------------------------------------------------
# Project imports
# ----------------------------------------------------------------------

from config.design_config import (
    CONTINUOUS_RANGES,
    STAGE_CONFIGURATIONS,
)


# ----------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------

REQUIRED_FIELDS = [
    "run_id",
    "configuration_id",
    "num_stages",
    "feed_stage",
    "feed_temperature_C",
    "feed_pressure_bar",
    "feed_benzene_fraction",
    "feed_toluene_fraction",
    "reflux_ratio",
    "bottoms_rate_kmol_h",
    "constraint_valid",
]


# ----------------------------------------------------------------------
# Manifest loading
# ----------------------------------------------------------------------

def load_manifest(path: Path):

    if not path.is_file():
        raise FileNotFoundError(
            f"Manifest not found:\n{path}"
        )

    with path.open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(
            csv.DictReader(handle)
        )


# ----------------------------------------------------------------------
# Row validation
# ----------------------------------------------------------------------

def validate_rows(rows):

    errors = []
    seen_run_ids = set()

    for index, row in enumerate(
        rows,
        start=2,
    ):

        run_id = row.get(
            "run_id",
            f"row-{index}",
        )

        # --------------------------------------------------------------
        # Required fields
        # --------------------------------------------------------------

        missing = [
            field
            for field in REQUIRED_FIELDS
            if field not in row
            or row[field] == ""
        ]

        if missing:
            errors.append(
                f"{run_id}: missing fields: "
                f"{', '.join(missing)}"
            )
            continue

        # --------------------------------------------------------------
        # Duplicate run IDs
        # --------------------------------------------------------------

        if run_id in seen_run_ids:
            errors.append(
                f"{run_id}: duplicate run_id"
            )

        seen_run_ids.add(run_id)

        # --------------------------------------------------------------
        # Configuration
        # --------------------------------------------------------------

        configuration_id = row[
            "configuration_id"
        ]

        if configuration_id not in STAGE_CONFIGURATIONS:
            errors.append(
                f"{run_id}: unknown configuration "
                f"{configuration_id}"
            )
            continue

        expected = STAGE_CONFIGURATIONS[
            configuration_id
        ]

        # --------------------------------------------------------------
        # Structural variables
        # --------------------------------------------------------------

        try:
            num_stages = int(
                row["num_stages"]
            )
            feed_stage = int(
                row["feed_stage"]
            )

        except ValueError:

            errors.append(
                f"{run_id}: invalid integer N/NF"
            )
            continue

        if num_stages != int(
            expected["num_stages"]
        ):
            errors.append(
                f"{run_id}: N={num_stages}, "
                f"expected {expected['num_stages']}"
            )

        if feed_stage != int(
            expected["feed_stage"]
        ):
            errors.append(
                f"{run_id}: NF={feed_stage}, "
                f"expected {expected['feed_stage']}"
            )

        if feed_stage * 2 != num_stages:
            errors.append(
                f"{run_id}: NF={feed_stage} "
                f"is not N/2 for N={num_stages}"
            )

        # --------------------------------------------------------------
        # Continuous ranges
        # --------------------------------------------------------------

        for name, (
            xmin,
            xmax,
            _unit,
        ) in CONTINUOUS_RANGES.items():

            try:
                value = float(
                    row[name]
                )

            except (
                KeyError,
                ValueError,
            ):

                errors.append(
                    f"{run_id}: invalid value "
                    f"for {name}"
                )
                continue

            if not xmin <= value <= xmax:

                errors.append(
                    f"{run_id}: {name}={value} "
                    f"outside [{xmin}, {xmax}]"
                )

        # --------------------------------------------------------------
        # Composition
        # --------------------------------------------------------------

        try:

            benzene = float(
                row["feed_benzene_fraction"]
            )

            toluene = float(
                row["feed_toluene_fraction"]
            )

            if abs(
                (benzene + toluene) - 1.0
            ) > 1e-12:

                errors.append(
                    f"{run_id}: feed composition "
                    f"does not sum to 1"
                )

        except ValueError:

            errors.append(
                f"{run_id}: invalid feed composition"
            )

        # --------------------------------------------------------------
        # Generator constraint flag
        # --------------------------------------------------------------

        if row["constraint_valid"] != "True":

            errors.append(
                f"{run_id}: constraint_valid "
                f"is not True"
            )

    return errors


# ----------------------------------------------------------------------
# Summary
# ----------------------------------------------------------------------

def print_summary(rows):

    counts = Counter(
        row["configuration_id"]
        for row in rows
    )

    print(
        "Rows:",
        len(rows),
    )

    print(
        "Configuration counts:",
        dict(counts),
    )

    for name in CONTINUOUS_RANGES:

        values = [
            float(row[name])
            for row in rows
        ]

        print(
            f"{name}: "
            f"min={min(values):.8f}, "
            f"max={max(values):.8f}"
        )


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------

def main():

    if len(sys.argv) != 2:

        print(
            "Usage:\n"
            "  python -u validation/dataset_qc.py "
            "<manifest_path>"
        )

        return 2

    manifest = Path(
        sys.argv[1]
    )

    if not manifest.is_absolute():

        manifest = (
            PROJECT_ROOT
            / manifest
        )

    manifest = manifest.resolve()

    print("=" * 70)
    print("DOE MANIFEST QC")
    print("=" * 70)
    print()

    print(
        "Manifest:",
        manifest,
    )

    print()

    rows = load_manifest(
        manifest
    )

    if not rows:

        print("Rows: 0")
        print("Invalid rows: 0")

        return 1

    print_summary(
        rows
    )

    errors = validate_rows(
        rows
    )

    print()

    print(
        "Invalid rows:",
        len(errors)
    )

    if errors:

        print()
        print("QC ERRORS")
        print("-" * 70)

        for error in errors:
            print(error)

        return 1

    print()
    print("=" * 70)
    print("MANIFEST QC PASSED")
    print("=" * 70)

    return 0


if __name__ == "__main__":
    raise SystemExit(
        main()
    )