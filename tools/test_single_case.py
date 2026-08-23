"""Run exactly one DOE case through DWSIM and verify the calculated result."""

import csv
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from automation.dwsim_runner import run_case


MANIFEST = (
    PROJECT_ROOT
    / "data"
    / "manifests"
    / "pilot_doe_manifest.csv"
)

REFLUX_TOLERANCE = 1e-8
BOTTOMS_TOLERANCE = 1e-6
MATERIAL_BALANCE_TOLERANCE = 1e-8


def main():

    print("=" * 70)
    print("DWSIM SINGLE DOE CASE TEST")
    print("=" * 70)

    with MANIFEST.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as handle:

        row = next(
            csv.DictReader(handle)
        )

    print()
    print("INPUT")
    print("-" * 70)

    print(
        f"Run ID              : "
        f"{row['run_id']}"
    )

    print(
        f"Configuration       : "
        f"{row['configuration_id']}"
    )

    print(
        f"Stages              : "
        f"{row['num_stages']}"
    )

    print(
        f"Feed stage          : "
        f"{row['feed_stage']}"
    )

    print(
        f"Feed temperature    : "
        f"{row['feed_temperature_C']} °C"
    )

    print(
        f"Feed pressure       : "
        f"{row['feed_pressure_bar']} bar"
    )

    print(
        f"Benzene fraction    : "
        f"{row['feed_benzene_fraction']}"
    )

    print(
        f"Reflux ratio        : "
        f"{row['reflux_ratio']}"
    )

    print(
        f"Bottoms target      : "
        f"{row['bottoms_rate_kmol_h']} kmol/h"
    )

    print()
    print("RUNNING DWSIM")
    print("-" * 70)

    result = run_case(row)

    print()
    print("RESULT")
    print("-" * 70)

    print(
        f"Run ID              : "
        f"{result['input_run_id']}"
    )

    print(
        f"Converged           : "
        f"{result['converged']}"
    )

    print(
        f"Stages              : "
        f"{result['num_stages_actual']}"
    )

    print(
        f"Feed stage          : "
        f"{result['feed_stage_actual']}"
    )

    print(
        f"Feed flow           : "
        f"{result['feed_flow_kmol_h_actual']} kmol/h"
    )

    print(
        f"Bottoms flow        : "
        f"{result['bottoms_flow_kmol_h']} kmol/h"
    )

    print(
        f"Distillate flow     : "
        f"{result['distillate_flow_kmol_h']} kmol/h"
    )

    print(
        f"Material balance    : "
        f"{result['relative_material_balance_error']:.6e}"
    )

    print()
    print("EXPECTED VS ACTUAL")
    print("-" * 70)

    target_bottoms = float(
        row["bottoms_rate_kmol_h"]
    )

    actual_bottoms = float(
        result["bottoms_flow_kmol_h"]
    )

    bottoms_error = abs(
        actual_bottoms
        - target_bottoms
    )

    requested_reflux = float(
        row["reflux_ratio"]
    )

    actual_reflux = float(
        result["reflux_ratio_actual"]
    )

    reflux_error = abs(
        actual_reflux
        - requested_reflux
    )

    reported_reflux_error = float(
        result["reflux_realization_error"]
    )

    print(
        f"Bottoms target      : "
        f"{target_bottoms:.12f} kmol/h"
    )

    print(
        f"Bottoms actual      : "
        f"{actual_bottoms:.12f} kmol/h"
    )

    print(
        f"Bottoms error       : "
        f"{bottoms_error:.6e} kmol/h"
    )

    print()

    print(
        f"Reflux requested    : "
        f"{requested_reflux:.12f}"
    )

    print(
        f"Reflux actual       : "
        f"{actual_reflux:.12f}"
    )

    print(
        f"Reflux error        : "
        f"{reflux_error:.6e}"
    )

    print(
        f"Reported error      : "
        f"{reported_reflux_error:.6e}"
    )

    print()
    print("DWSIM STATUS")
    print("-" * 70)

    print(
        f"Flowsheet error     : "
        f"{result['flowsheet_error']}"
    )

    print(
        f"Column error        : "
        f"{result['column_error']}"
    )

    print(
        f"Automation errors   : "
        f"{result['automation_exception_count']}"
    )

    if result["automation_exceptions"]:

        print()
        print("AUTOMATION EXCEPTIONS")
        print("-" * 70)
        print(
            result["automation_exceptions"]
        )

    print()
    print("=" * 70)

    # ------------------------------------------------------------------
    # QC
    # ------------------------------------------------------------------

    if not result["converged"]:

        print(
            "SINGLE CASE TEST FAILED: "
            "DWSIM did not converge."
        )

        print("=" * 70)

        return 1

    if result[
        "automation_exception_count"
    ] != 0:

        print(
            "SINGLE CASE TEST FAILED: "
            "automation exception occurred."
        )

        print("=" * 70)

        return 1

    if (
        result["num_stages_actual"]
        != int(row["num_stages"])
    ):

        print(
            "SINGLE CASE TEST FAILED: "
            "stage count mismatch."
        )

        print("=" * 70)

        return 1

    if (
        result["feed_stage_actual"]
        != int(row["feed_stage"])
    ):

        print(
            "SINGLE CASE TEST FAILED: "
            "feed stage mismatch."
        )

        print("=" * 70)

        return 1

    if (
        bottoms_error
        > BOTTOMS_TOLERANCE
    ):

        print(
            "SINGLE CASE TEST FAILED: "
            "bottoms target was not achieved."
        )

        print("=" * 70)

        return 1

    if (
        reflux_error
        > REFLUX_TOLERANCE
    ):

        print(
            "SINGLE CASE TEST FAILED: "
            "reflux specification was not achieved."
        )

        print("=" * 70)

        return 1

    if (
        abs(
            reported_reflux_error
            - reflux_error
        )
        > REFLUX_TOLERANCE
    ):

        print(
            "SINGLE CASE TEST FAILED: "
            "reported reflux error is inconsistent."
        )

        print("=" * 70)

        return 1

    if (
        result[
            "relative_material_balance_error"
        ]
        > MATERIAL_BALANCE_TOLERANCE
    ):

        print(
            "SINGLE CASE TEST FAILED: "
            "material balance is outside tolerance."
        )

        print("=" * 70)

        return 1

    print(
        "SINGLE CASE TEST PASSED"
    )

    print("=" * 70)

    return 0


if __name__ == "__main__":
    raise SystemExit(
        main()
    )