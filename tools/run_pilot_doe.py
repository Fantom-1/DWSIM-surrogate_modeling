"""
Execute the complete 125-point DWSIM pilot DOE.

Structural configuration is supplied by the immutable C01-C06 .dwxmz
templates. No stage count or feed stage is modified during execution.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from automation.dwsim_runner import run_case
from config.design_config import STAGE_CONFIGURATIONS


MANIFEST = (
    PROJECT_ROOT
    / "data"
    / "manifests"
    / "pilot_doe_manifest.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "raw"
)

OUTPUT_FILE = (
    OUTPUT_DIR
    / "pilot_doe_results.csv"
)


EXPECTED_COUNTS = {
    "C01": 21,
    "C02": 21,
    "C03": 21,
    "C04": 21,
    "C05": 21,
    "C06": 20,
}


def validate_manifest(rows):

    if len(rows) != 125:
        raise ValueError(
            f"Expected 125 pilot rows, "
            f"found {len(rows)}."
        )

    counts = {}
    seen = set()

    for row in rows:

        run_id = row["run_id"]

        if run_id in seen:
            raise ValueError(
                f"Duplicate run_id: {run_id}"
            )

        seen.add(run_id)

        cid = row["configuration_id"]

        if cid not in STAGE_CONFIGURATIONS:
            raise ValueError(
                f"Unknown configuration: {cid}"
            )

        counts[cid] = (
            counts.get(cid, 0) + 1
        )

        expected = STAGE_CONFIGURATIONS[cid]

        if int(row["num_stages"]) != int(
            expected["num_stages"]
        ):
            raise ValueError(
                f"{run_id}: invalid N for {cid}"
            )

        if int(row["feed_stage"]) != int(
            expected["feed_stage"]
        ):
            raise ValueError(
                f"{run_id}: invalid NF for {cid}"
            )

    if counts != EXPECTED_COUNTS:
        raise ValueError(
            "Unexpected configuration counts.\n"
            f"Expected: {EXPECTED_COUNTS}\n"
            f"Actual:   {counts}"
        )


def output_row(result, manifest_row):

    row = {}

    row.update(manifest_row)
    row.update(result)

    row["sobol_index"] = manifest_row.get(
        "sobol_index",
        "",
    )

    return row


def get_fieldnames(first_result, manifest_row):

    fields = []

    for key in manifest_row.keys():

        if key not in fields:
            fields.append(key)

    for key in first_result.keys():

        if key not in fields:
            fields.append(key)

    return fields


def main():

    print("=" * 70)
    print("DWSIM 125-POINT PILOT DOE")
    print("=" * 70)

    if not MANIFEST.is_file():

        raise FileNotFoundError(
            f"Manifest not found:\n{MANIFEST}"
        )

    with MANIFEST.open(
        encoding="utf-8",
        newline="",
    ) as handle:

        rows = list(
            csv.DictReader(handle)
        )

    validate_manifest(rows)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    if OUTPUT_FILE.exists():

        raise FileExistsError(
            f"Output already exists:\n"
            f"{OUTPUT_FILE}\n"
            "Refusing to overwrite an existing dataset."
        )

    completed = 0
    converged = 0
    failed = 0

    writer = None

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as handle:

        for index, manifest_row in enumerate(
            rows,
            start=1,
        ):

            run_id = manifest_row["run_id"]
            cid = manifest_row[
                "configuration_id"
            ]

            print()
            print("-" * 70)

            print(
                f"[{index:03d}/125] "
                f"{run_id} | {cid} | "
                f"N={manifest_row['num_stages']} "
                f"NF={manifest_row['feed_stage']}"
            )

            try:

                result = run_case(
                    manifest_row
                )

                row = output_row(
                    result,
                    manifest_row,
                )

                if writer is None:

                    fieldnames = list(
                        row.keys()
                    )

                    writer = csv.DictWriter(
                        handle,
                        fieldnames=fieldnames,
                        extrasaction="ignore",
                    )

                    writer.writeheader()

                writer.writerow(row)
                handle.flush()

                completed += 1

                if result["converged"]:
                    converged += 1
                else:
                    failed += 1

                reflux_error = float(
                    result.get(
                        "reflux_realization_error",
                        float("nan"),
                    )
                )

                balance_error = float(
                    result[
                        "relative_material_balance_error"
                    ]
                )

                print(
                    f"  converged="
                    f"{result['converged']} | "
                    f"reflux_error="
                    f"{reflux_error:.3e} | "
                    f"balance="
                    f"{balance_error:.3e}"
                )

            except Exception as exc:

                failed += 1

                failure = dict(
                    manifest_row
                )

                failure.update(
                    {
                        "input_run_id": run_id,
                        "input_configuration_id": cid,
                        "converged": False,
                        "flowsheet_error": str(exc),
                    }
                )

                row = output_row(
                    failure,
                    manifest_row,
                )

                if writer is None:

                    fieldnames = list(
                        row.keys()
                    )

                    writer = csv.DictWriter(
                        handle,
                        fieldnames=fieldnames,
                        extrasaction="ignore",
                    )

                    writer.writeheader()

                writer.writerow(row)
                handle.flush()

                print(
                    f"  FAILED: {exc}"
                )

    print()
    print("=" * 70)
    print("PILOT COMPLETE")
    print("=" * 70)

    print(
        f"Rows written : {completed}"
    )

    print(
        f"Converged    : {converged}"
    )

    print(
        f"Failed       : {failed}"
    )

    print(
        f"Output       : {OUTPUT_FILE}"
    )

    if completed != 125:
        return 1

    if failed != 0:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(
        main()
    )