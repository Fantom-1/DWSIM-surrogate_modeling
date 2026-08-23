"""
Simulation-level QC for DWSIM result datasets.

Usage:
    python -u .\validation\simulation_qc.py .\data\raw\development_doe_results.csv
"""

from __future__ import annotations

import csv
import math
import sys
from collections import Counter
from pathlib import Path


# ----------------------------------------------------------------------
# Project path
# ----------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from config.design_config import (
    CONTINUOUS_RANGES,
    STAGE_CONFIGURATIONS,
)


# ----------------------------------------------------------------------
# QC tolerances
# ----------------------------------------------------------------------

INPUT_TOLERANCE = 1e-8
REFLUX_TOLERANCE = 1e-8
COMPOSITION_TOLERANCE = 1e-8
MATERIAL_BALANCE_TOLERANCE = 1e-8


# ----------------------------------------------------------------------
# Required fields from the current dwsim_runner result schema
# ----------------------------------------------------------------------

REQUIRED_FIELDS = [
    # Input provenance
    "input_run_id",
    "input_configuration_id",
    "input_feed_temperature_C",
    "input_feed_pressure_bar",
    "input_feed_benzene_fraction",
    "input_reflux_ratio",
    "input_bottoms_rate_kmol_h",

    # Actual structural state
    "num_stages_actual",
    "feed_stage_actual",

    # Actual feed state
    "feed_flow_kmol_h_actual",
    "feed_temperature_C_actual",
    "feed_pressure_bar_actual",
    "feed_benzene_fraction_actual",
    "feed_toluene_fraction_actual",

    # Actual operating state
    "reflux_ratio_actual",
    "reflux_realization_error",

    # Product results
    "distillate_temperature_C",
    "distillate_pressure_bar",
    "distillate_flow_kmol_h",
    "distillate_benzene_purity",
    "distillate_toluene_fraction",

    "bottoms_temperature_C",
    "bottoms_pressure_bar",
    "bottoms_flow_kmol_h",
    "bottoms_benzene_purity",
    "bottoms_toluene_fraction",

    # Column / energy results
    "column_pressure_drop_Pa",
    "condenser_duty_kW",
    "reboiler_duty_kW",

    # Material balance
    "absolute_material_balance_error_kmol_h",
    "relative_material_balance_error",

    # Status
    "converged",
    "automation_exception_count",
]


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------

def load_results(path: Path):

    if not path.is_file():
        raise FileNotFoundError(
            f"Results file not found:\n{path}"
        )

    with path.open(
        encoding="utf-8",
        newline="",
    ) as handle:

        return list(
            csv.DictReader(handle)
        )


def finite_float(
    row,
    field,
    errors,
):

    run_id = row.get(
        "input_run_id",
        "UNKNOWN",
    )

    value = row.get(
        field,
        "",
    )

    if value in ("", None):

        errors.append(
            f"{run_id}: missing {field}"
        )

        return None

    try:

        value = float(value)

    except (
        TypeError,
        ValueError,
    ):

        errors.append(
            f"{run_id}: invalid numeric "
            f"{field}={value}"
        )

        return None

    if not math.isfinite(value):

        errors.append(
            f"{run_id}: non-finite "
            f"{field}={value}"
        )

        return None

    return value


def compare_values(
    row,
    requested_field,
    actual_field,
    errors,
    tolerance=INPUT_TOLERANCE,
):

    run_id = row.get(
        "input_run_id",
        "UNKNOWN",
    )

    requested = finite_float(
        row,
        requested_field,
        errors,
    )

    actual = finite_float(
        row,
        actual_field,
        errors,
    )

    if requested is None or actual is None:
        return

    error = abs(
        actual - requested
    )

    if error > tolerance:

        errors.append(
            f"{run_id}: {actual_field}={actual} "
            f"does not match "
            f"{requested_field}={requested}; "
            f"error={error:.3e}"
        )


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------

def main():

    if len(sys.argv) != 2:

        print(
            "Usage:\n"
            "  python -u "
            ".\\validation\\simulation_qc.py "
            "<results_path>"
        )

        return 2

    results_path = Path(
        sys.argv[1]
    )

    if not results_path.is_absolute():

        results_path = (
            PROJECT_ROOT
            / results_path
        )

    results_path = (
        results_path.resolve()
    )

    print("=" * 70)
    print("DWSIM SIMULATION QC")
    print("=" * 70)

    print()
    print(
        "Results:",
        results_path,
    )

    print()

    rows = load_results(
        results_path
    )

    if not rows:

        print("Rows: 0")
        print()
        print("SIMULATION QC FAILED")

        return 1

    errors = []

    seen_run_ids = set()

    configuration_counts = Counter()

    converged_count = 0

    # ------------------------------------------------------------------
    # Row validation
    # ------------------------------------------------------------------

    for row in rows:

        run_id = row.get(
            "input_run_id",
            "",
        )

        # --------------------------------------------------------------
        # Required fields
        # --------------------------------------------------------------

        for field in REQUIRED_FIELDS:

            if (
                field not in row
                or row[field] == ""
            ):

                errors.append(
                    f"{run_id or 'UNKNOWN'}: "
                    f"missing field {field}"
                )

        if not run_id:
            continue

        # --------------------------------------------------------------
        # Duplicate IDs
        # --------------------------------------------------------------

        if run_id in seen_run_ids:

            errors.append(
                f"{run_id}: duplicate run_id"
            )

        seen_run_ids.add(run_id)

        # --------------------------------------------------------------
        # Convergence
        # --------------------------------------------------------------

        converged = (
            row.get(
                "converged",
                "",
            )
            .strip()
            .lower()
        )

        if converged == "true":

            converged_count += 1

        else:

            errors.append(
                f"{run_id}: converged != True"
            )

        # --------------------------------------------------------------
        # Automation exceptions
        # --------------------------------------------------------------

        try:

            exception_count = int(
                float(
                    row[
                        "automation_exception_count"
                    ]
                )
            )

            if exception_count != 0:

                errors.append(
                    f"{run_id}: "
                    f"automation_exception_count="
                    f"{exception_count}"
                )

        except (
            KeyError,
            TypeError,
            ValueError,
        ):

            errors.append(
                f"{run_id}: invalid "
                "automation_exception_count"
            )

        # --------------------------------------------------------------
        # Configuration
        # --------------------------------------------------------------

        configuration_id = row.get(
            "input_configuration_id",
            "",
        )

        configuration_counts[
            configuration_id
        ] += 1

        if (
            configuration_id
            not in STAGE_CONFIGURATIONS
        ):

            errors.append(
                f"{run_id}: unknown configuration "
                f"{configuration_id}"
            )

            continue

        expected = STAGE_CONFIGURATIONS[
            configuration_id
        ]

        # --------------------------------------------------------------
        # N / NF
        # --------------------------------------------------------------

        try:

            actual_stages = int(
                row[
                    "num_stages_actual"
                ]
            )

            actual_feed_stage = int(
                row[
                    "feed_stage_actual"
                ]
            )

        except (
            KeyError,
            TypeError,
            ValueError,
        ):

            errors.append(
                f"{run_id}: invalid actual N/NF"
            )

            continue

        expected_stages = int(
            expected["num_stages"]
        )

        expected_feed_stage = int(
            expected["feed_stage"]
        )

        if (
            actual_stages
            != expected_stages
        ):

            errors.append(
                f"{run_id}: N="
                f"{actual_stages}, "
                f"expected "
                f"{expected_stages}"
            )

        if (
            actual_feed_stage
            != expected_feed_stage
        ):

            errors.append(
                f"{run_id}: NF="
                f"{actual_feed_stage}, "
                f"expected "
                f"{expected_feed_stage}"
            )

        if (
            actual_feed_stage * 2
            != actual_stages
        ):

            errors.append(
                f"{run_id}: "
                f"NF={actual_feed_stage} "
                f"is not N/2 for "
                f"N={actual_stages}"
            )

        # --------------------------------------------------------------
        # Requested vs actual continuous inputs
        # --------------------------------------------------------------

        input_actual_pairs = {

            "input_feed_temperature_C":
                "feed_temperature_C_actual",

            "input_feed_pressure_bar":
                "feed_pressure_bar_actual",

            "input_feed_benzene_fraction":
                "feed_benzene_fraction_actual",

            "input_reflux_ratio":
                "reflux_ratio_actual",
        }

        for (
            requested_field,
            actual_field,
        ) in input_actual_pairs.items():

            compare_values(
                row,
                requested_field,
                actual_field,
                errors,
                INPUT_TOLERANCE,
            )

        # --------------------------------------------------------------
        # Reflux realization
        # --------------------------------------------------------------

        requested_reflux = finite_float(
            row,
            "input_reflux_ratio",
            errors,
        )

        actual_reflux = finite_float(
            row,
            "reflux_ratio_actual",
            errors,
        )

        reported_reflux_error = finite_float(
            row,
            "reflux_realization_error",
            errors,
        )

        if (
            requested_reflux is not None
            and actual_reflux is not None
            and reported_reflux_error is not None
        ):

            calculated_reflux_error = abs(
                actual_reflux
                - requested_reflux
            )

            if abs(
                reported_reflux_error
                - calculated_reflux_error
            ) > REFLUX_TOLERANCE:

                errors.append(
                    f"{run_id}: reported reflux "
                    f"realization error="
                    f"{reported_reflux_error:.3e} "
                    f"does not match calculated "
                    f"error="
                    f"{calculated_reflux_error:.3e}"
                )

            if (
                reported_reflux_error
                > REFLUX_TOLERANCE
            ):

                errors.append(
                    f"{run_id}: reflux realization "
                    f"error="
                    f"{reported_reflux_error:.3e} "
                    f"exceeds tolerance="
                    f"{REFLUX_TOLERANCE:.3e}"
                )

        # --------------------------------------------------------------
        # Actual continuous input ranges
        # --------------------------------------------------------------

        actual_input_fields = {

            "feed_temperature_C":
                "feed_temperature_C_actual",

            "feed_pressure_bar":
                "feed_pressure_bar_actual",

            "feed_benzene_fraction":
                "feed_benzene_fraction_actual",

            "reflux_ratio":
                "reflux_ratio_actual",
        }

        for (
            variable,
            field,
        ) in actual_input_fields.items():

            value = finite_float(
                row,
                field,
                errors,
            )

            if value is None:
                continue

            xmin, xmax, _ = (
                CONTINUOUS_RANGES[
                    variable
                ]
            )

            if not (
                xmin
                <= value
                <= xmax
            ):

                errors.append(
                    f"{run_id}: {field}="
                    f"{value} outside "
                    f"[{xmin}, {xmax}]"
                )

        # --------------------------------------------------------------
        # Bottoms rate
        # --------------------------------------------------------------

        bottoms_rate = finite_float(
            row,
            "input_bottoms_rate_kmol_h",
            errors,
        )

        if bottoms_rate is not None:

            if bottoms_rate < 0:

                errors.append(
                    f"{run_id}: negative "
                    f"input bottoms rate"
                )

        # --------------------------------------------------------------
        # Feed composition
        # --------------------------------------------------------------

        benzene = finite_float(
            row,
            "feed_benzene_fraction_actual",
            errors,
        )

        toluene = finite_float(
            row,
            "feed_toluene_fraction_actual",
            errors,
        )

        if (
            benzene is not None
            and toluene is not None
        ):

            if abs(
                benzene
                + toluene
                - 1.0
            ) > COMPOSITION_TOLERANCE:

                errors.append(
                    f"{run_id}: feed composition "
                    f"does not sum to 1"
                )

        # --------------------------------------------------------------
        # Feed flow
        # --------------------------------------------------------------

        feed_flow = finite_float(
            row,
            "feed_flow_kmol_h_actual",
            errors,
        )

        if feed_flow is not None:

            if feed_flow < 0:

                errors.append(
                    f"{run_id}: negative "
                    f"feed flow"
                )

        # --------------------------------------------------------------
        # Product flows
        # --------------------------------------------------------------

        distillate_flow = finite_float(
            row,
            "distillate_flow_kmol_h",
            errors,
        )

        bottoms_flow = finite_float(
            row,
            "bottoms_flow_kmol_h",
            errors,
        )

        if (
            distillate_flow is not None
            and distillate_flow < 0
        ):

            errors.append(
                f"{run_id}: negative "
                f"distillate flow"
            )

        if (
            bottoms_flow is not None
            and bottoms_flow < 0
        ):

            errors.append(
                f"{run_id}: negative "
                f"bottoms flow"
            )

        # --------------------------------------------------------------
        # Product purities / compositions
        # --------------------------------------------------------------

        bounded_fields = [
            "distillate_benzene_purity",
            "distillate_toluene_fraction",
            "bottoms_benzene_purity",
            "bottoms_toluene_fraction",
        ]

        for field in bounded_fields:

            value = finite_float(
                row,
                field,
                errors,
            )

            if value is None:
                continue

            if not (
                0.0
                <= value
                <= 1.0
            ):

                errors.append(
                    f"{run_id}: {field}="
                    f"{value} outside [0,1]"
                )

        # --------------------------------------------------------------
        # Product composition closure
        # --------------------------------------------------------------

        dist_bz = finite_float(
            row,
            "distillate_benzene_purity",
            errors,
        )

        dist_tol = finite_float(
            row,
            "distillate_toluene_fraction",
            errors,
        )

        if (
            dist_bz is not None
            and dist_tol is not None
        ):

            if abs(
                dist_bz
                + dist_tol
                - 1.0
            ) > COMPOSITION_TOLERANCE:

                errors.append(
                    f"{run_id}: distillate composition "
                    f"does not sum to 1"
                )

        bot_bz = finite_float(
            row,
            "bottoms_benzene_purity",
            errors,
        )

        bot_tol = finite_float(
            row,
            "bottoms_toluene_fraction",
            errors,
        )

        if (
            bot_bz is not None
            and bot_tol is not None
        ):

            if abs(
                bot_bz
                + bot_tol
                - 1.0
            ) > COMPOSITION_TOLERANCE:

                errors.append(
                    f"{run_id}: bottoms composition "
                    f"does not sum to 1"
                )

        # --------------------------------------------------------------
        # Material balance
        # --------------------------------------------------------------

        balance = finite_float(
            row,
            "relative_material_balance_error",
            errors,
        )

        if balance is not None:

            if abs(
                balance
            ) > MATERIAL_BALANCE_TOLERANCE:

                errors.append(
                    f"{run_id}: relative material "
                    f"balance error={balance} "
                    f"exceeds "
                    f"{MATERIAL_BALANCE_TOLERANCE}"
                )

        absolute_balance = finite_float(
            row,
            "absolute_material_balance_error_kmol_h",
            errors,
        )

        if absolute_balance is not None:

            if absolute_balance < 0:

                errors.append(
                    f"{run_id}: negative absolute "
                    f"material balance error"
                )

        # --------------------------------------------------------------
        # Energy results
        # --------------------------------------------------------------

        finite_float(
            row,
            "condenser_duty_kW",
            errors,
        )

        finite_float(
            row,
            "reboiler_duty_kW",
            errors,
        )

        pressure_drop = finite_float(
            row,
            "column_pressure_drop_Pa",
            errors,
        )

        if (
            pressure_drop is not None
            and pressure_drop < 0
        ):

            errors.append(
                f"{run_id}: negative column "
                f"pressure drop"
            )

        # --------------------------------------------------------------
        # Temperatures and pressures
        # --------------------------------------------------------------

        for field in [
            "distillate_temperature_C",
            "bottoms_temperature_C",
            "distillate_pressure_bar",
            "bottoms_pressure_bar",
        ]:

            value = finite_float(
                row,
                field,
                errors,
            )

            if value is None:
                continue

            if (
                "pressure" in field
                and value < 0
            ):

                errors.append(
                    f"{run_id}: negative "
                    f"{field}={value}"
                )

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------

    print(
        "Rows:",
        len(rows),
    )

    print(
        "Converged:",
        converged_count,
    )

    print(
        "Failed:",
        len(rows)
        - converged_count,
    )

    print(
        "Configuration counts:",
        dict(configuration_counts),
    )

    print()
    print(
        "Invalid simulation records:",
        len(errors),
    )

    # ------------------------------------------------------------------
    # Errors
    # ------------------------------------------------------------------

    if errors:

        print()
        print("QC ERRORS")
        print("-" * 70)

        limit = 100

        for error in errors[:limit]:
            print(error)

        if len(errors) > limit:

            print(
                f"... "
                f"{len(errors) - limit} "
                f"additional errors omitted."
            )

        print()
        print(
            "SIMULATION QC FAILED"
        )

        return 1

    # ------------------------------------------------------------------
    # Success
    # ------------------------------------------------------------------

    print()
    print("=" * 70)
    print("SIMULATION QC PASSED")
    print("=" * 70)

    print()
    print("Verified:")
    print("  - all cases converged")
    print("  - zero automation exceptions")
    print("  - C01-C06 configuration integrity")
    print("  - N/NF structural coupling")
    print("  - requested/actual feed temperature")
    print("  - requested/actual feed pressure")
    print("  - requested/actual feed composition")
    print("  - requested/actual reflux ratio")
    print("  - reflux realization error")
    print("  - finite simulation values")
    print("  - feed composition closure")
    print("  - product composition closure")
    print("  - material balance tolerance")
    print("  - physical flow/purity bounds")
    print("  - required energy results")

    return 0


if __name__ == "__main__":
    raise SystemExit(
        main()
    )