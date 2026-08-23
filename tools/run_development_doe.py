"""Run the frozen 500-point development DOE through DWSIM.

Run from the project root:
    python -u .\tools\run_development_doe.py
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

MANIFEST = PROJECT_ROOT / "data" / "manifests" / "development_doe_manifest.csv"
OUTPUT = PROJECT_ROOT / "data" / "raw" / "development_doe_results.csv"


def load_manifest():
    if not MANIFEST.is_file():
        raise FileNotFoundError(f"Development manifest not found:\n{MANIFEST}")

    with MANIFEST.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_results(rows):
    if not rows:
        raise RuntimeError("No DWSIM results were produced.")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    if OUTPUT.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing output:\n{OUTPUT}"
        )

    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(rows[0].keys()),
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(rows)


def main():
    print("=" * 70)
    print("DWSIM DEVELOPMENT DOE EXECUTION")
    print("=" * 70)
    print(f"\nManifest: {MANIFEST}")
    print(f"Output  : {OUTPUT}")

    manifest_rows = load_manifest()

    if len(manifest_rows) != 500:
        raise RuntimeError(
            f"Expected 500 development DOE rows, found {len(manifest_rows)}."
        )

    print(f"Rows    : {len(manifest_rows)}\n")

    results = []
    failures = []
    configuration_counts = Counter()

    for index, row in enumerate(manifest_rows, start=1):
        run_id = row["run_id"]
        configuration_id = row["configuration_id"]
        n = row["num_stages"]
        nf = row["feed_stage"]

        print(
            f"[{index:03d}/500] {run_id} | "
            f"{configuration_id} | N={n} NF={nf}"
        )

        try:
            result = run_case(row)
            results.append(result)

            actual_config = result.get(
                "input_configuration_id",
                configuration_id,
            )
            configuration_counts[actual_config] += 1

            converged = result.get("converged", False)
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
                f"automation_exceptions={exception_count}"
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
            print(f"  EXECUTION ERROR: {exc}")

    write_results(results)

    converged_count = sum(
        bool(result.get("converged", False))
        for result in results
    )

    print("\n" + "=" * 70)
    print("DEVELOPMENT DOE COMPLETE")
    print("=" * 70)
    print(f"Manifest rows : {len(manifest_rows)}")
    print(f"Rows written  : {len(results)}")
    print(f"Converged     : {converged_count}")
    print(f"Failed        : {len(failures)}")
    print(f"Output        : {OUTPUT}")

    print("\nConfiguration execution counts:")
    for configuration_id in sorted(configuration_counts):
        print(
            f"  {configuration_id}: "
            f"{configuration_counts[configuration_id]}"
        )

    if failures:
        print("\nFAILED / NON-CONVERGED CASES")
        print("-" * 70)
        for failure in failures:
            print(
                f"{failure['run_id']} | "
                f"{failure['configuration_id']} | "
                f"{failure['reason']}"
            )

    print("\nThe development manifest was not modified.")

    if failures or len(results) != len(manifest_rows):
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())