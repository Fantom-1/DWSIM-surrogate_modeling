"""
Run the frozen 125-point independent validation DOE through DWSIM.

Run from the project root:

    python -u .\tools\run_validation_doe.py

This script does not modify the validation manifest.
It does not perform model training or model selection.
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from automation.dwsim_runner import run_case


MANIFEST = (
    PROJECT_ROOT
    / "data"
    / "manifests"
    / "validation_doe_manifest.csv"
)

OUTPUT = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "validation_doe_results.csv"
)


EXPECTED_ROWS = 125


def load_manifest():

    if not MANIFEST.is_file():

        raise FileNotFoundError(
            f"Validation manifest not found:\n{MANIFEST}"
        )

    with MANIFEST.open(
        encoding="utf-8",
        newline="",
    ) as handle:

        return list(
            csv.DictReader(handle)
        )


def write_results(rows):

    if not rows:

        raise RuntimeError(
            "No DWSIM validation results were produced."
        )

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if OUTPUT.exists():

        raise FileExistsError(
            f"Refusing to overwrite existing output:\n"
            f"{OUTPUT}"
        )

    with OUTPUT.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=list(
                rows[0].keys()
            ),
            extrasaction="ignore",
        )

        writer.writeheader()
        writer.writerows(rows)


def main():

    print("=" * 70)
    print("DWSIM INDEPENDENT VALIDATION DOE EXECUTION")
    print("=" * 70)

    print()
    print("Manifest:")
    print(MANIFEST)

    print()
    print("Output:")
    print(OUTPUT)

    print()
    print("Expected validation cases:")
    print(EXPECTED_ROWS)

    manifest_rows = load_manifest()

    if len(manifest_rows) != EXPECTED_ROWS:

        raise RuntimeError(
            f"Expected {EXPECTED_ROWS} validation rows, "
            f"found {len(manifest_rows)}."
        )

    print()
    print(
        f"Loaded {len(manifest_rows)} frozen validation rows."
    )

    results = []
    failures = []
    configuration_counts = Counter()

    for index, row in enumerate(
        manifest_rows,
        start=1,
    ):

        run_id = row["run_id"]

        configuration_id = (
            row["configuration_id"]
        )

        n = row["num_stages"]
        nf = row["feed_stage"]

        print(
            f"[{index:03d}/{EXPECTED_ROWS}] "
            f"{run_id} | "
            f"{configuration_id} | "
            f"N={n} NF={nf}"
        )

        try:

            result = run_case(row)

            results.append(result)

            actual_config = result.get(
                "input_configuration_id",
                configuration_id,
            )

            configuration_counts[
                actual_config
            ] += 1

            converged = result.get(
                "converged",
                False,
            )

            balance = result.get(
                "relative_material_balance_error",
                "N/A",
            )

            exception_count = result.get(
                "automation_exception_count",
                0,
            )

            print(
                f"  converged={converged} | "
                f"balance={balance} | "
                f"automation_exceptions="
                f"{exception_count}"
            )

            if not converged:

                failures.append({
                    "run_id": run_id,
                    "configuration_id": configuration_id,
                    "reason": result.get(
                        "flowsheet_error",
                        "DWSIM case did not converge.",
                    ),
                })

        except Exception as exc:

            failures.append({
                "run_id": run_id,
                "configuration_id": configuration_id,
                "reason": repr(exc),
            })

            print(
                f"  EXECUTION ERROR: {exc}"
            )

    write_results(results)

    converged_count = sum(
        bool(
            result.get(
                "converged",
                False,
            )
        )
        for result in results
    )

    print()
    print("=" * 70)
    print("INDEPENDENT VALIDATION DOE COMPLETE")
    print("=" * 70)

    print(
        f"Manifest rows : {len(manifest_rows)}"
    )

    print(
        f"Rows written  : {len(results)}"
    )

    print(
        f"Converged     : {converged_count}"
    )

    print(
        f"Failed        : {len(failures)}"
    )

    print(
        f"Output        : {OUTPUT}"
    )

    print()
    print(
        "Configuration execution counts:"
    )

    for configuration_id in sorted(
        configuration_counts
    ):

        print(
            f"  {configuration_id}: "
            f"{configuration_counts[configuration_id]}"
        )

    if failures:

        print()
        print(
            "FAILED / NON-CONVERGED CASES"
        )

        print("-" * 70)

        for failure in failures:

            print(
                f"{failure['run_id']} | "
                f"{failure['configuration_id']} | "
                f"{failure['reason']}"
            )

    print()
    print(
        "The frozen validation manifest "
        "was not modified."
    )

    if (
        failures
        or len(results) != len(manifest_rows)
    ):

        return 1

    return 0


if __name__ == "__main__":

    raise SystemExit(
        main()
    )