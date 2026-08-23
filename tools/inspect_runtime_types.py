"""
Phase 4 — DWSIM runtime type inspection.

Purpose:
    Determine the concrete .NET type behind the objects returned by
    GetFlowsheetSimulationObject().

This script:
    - loads the approved flowsheet
    - does not calculate
    - does not modify
    - does not save
"""

import os
import sys
from pathlib import Path


# ---------------------------------------------------------------------
# 1. DWSIM installation
# ---------------------------------------------------------------------

DWSIM_DIR = os.environ.get("DWSIM_DIR")

if not DWSIM_DIR:
    raise RuntimeError(
        "DWSIM_DIR is not set."
    )

dwsim_path = Path(DWSIM_DIR).expanduser().resolve()

if not dwsim_path.exists():
    raise RuntimeError(
        f"DWSIM_DIR does not exist: {dwsim_path}"
    )


# ---------------------------------------------------------------------
# 2. DWSIM assembly paths
# ---------------------------------------------------------------------

assembly_directories = [
    dwsim_path,
    dwsim_path / "ThermoCS",
]

for directory in assembly_directories:

    if not directory.exists():
        raise RuntimeError(
            f"Required DWSIM directory does not exist: {directory}"
        )

    directory_string = str(directory)

    if directory_string not in sys.path:
        sys.path.insert(0, directory_string)


current_path = os.environ.get("PATH", "")
path_entries = current_path.split(os.pathsep) if current_path else []

for directory in assembly_directories:

    directory_string = str(directory)

    if directory_string not in path_entries:
        path_entries.insert(0, directory_string)

os.environ["PATH"] = os.pathsep.join(path_entries)


# ---------------------------------------------------------------------
# 3. DWSIM Automation
# ---------------------------------------------------------------------

import clr

clr.AddReference("DWSIM.Automation")

from DWSIM.Automation import Automation3


# ---------------------------------------------------------------------
# 4. Approved flowsheet
# ---------------------------------------------------------------------

project_root = Path(__file__).resolve().parents[1]

flowsheet_path = (
    project_root
    / "dwsim"
    / "BT_Distillation_Nominal_Converged.dwxml"
)


# ---------------------------------------------------------------------
# 5. Load
# ---------------------------------------------------------------------

automation = Automation3()

try:

    flowsheet = automation.LoadFlowsheet(
        str(flowsheet_path)
    )

    print("=" * 70)
    print("DWSIM RUNTIME TYPE INSPECTION")
    print("=" * 70)

    tags = [
        "Feed",
        "Column",
        "3",
        "4",
        "E1",
        "E2",
    ]

    for tag in tags:

        obj = flowsheet.GetFlowsheetSimulationObject(tag)

        print()
        print(f"[{tag}]")

        if obj is None:
            print("  ERROR: object not found")
            continue

        # Python-visible type
        print(
            f"  Python type       : {type(obj)}"
        )

        # Actual .NET runtime type
        try:
            runtime_type = obj.GetType()

            print(
                f"  .NET type         : {runtime_type.FullName}"
            )

            print(
                f"  Assembly          : "
                f"{runtime_type.Assembly.FullName}"
            )

        except Exception as exc:

            print(
                f"  Runtime type error: {exc}"
            )


    print()
    print("=" * 70)
    print("RUNTIME TYPE INSPECTION COMPLETE")
    print("=" * 70)

    print()
    print("No calculation was performed.")
    print("No flowsheet values were modified.")
    print("The flowsheet was not saved.")


finally:

    try:
        automation.ReleaseResources()
    except Exception:
        pass