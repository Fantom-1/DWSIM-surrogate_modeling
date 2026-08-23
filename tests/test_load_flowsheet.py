"""
Phase 4 — DWSIM load-only test.

Purpose:
    Verify that Python can load the approved DWSIM flowsheet through
    the DWSIM Automation API and retrieve the expected objects.

This script does NOT calculate or modify the flowsheet.

Machine-specific configuration:
    DWSIM_DIR must point to the local DWSIM installation directory.
"""

import os
import sys
from pathlib import Path


# ---------------------------------------------------------------------
# 1. Read the local DWSIM installation directory
# ---------------------------------------------------------------------

DWSIM_DIR = os.environ.get("DWSIM_DIR")

if not DWSIM_DIR:
    raise RuntimeError(
        "DWSIM_DIR is not set.\n"
        "Set it before running this script, for example:\n"
        '$env:DWSIM_DIR="<your-local-DWSIM-installation-directory>"'
    )


dwsim_path = Path(DWSIM_DIR).expanduser().resolve()

if not dwsim_path.exists():
    raise RuntimeError(
        f"DWSIM_DIR does not exist:\n{dwsim_path}"
    )


# ---------------------------------------------------------------------
# 2. Add DWSIM directories to the process search path
#
# DWSIM's ThermoC property package is installed under:
#
#     DWSIM_DIR/ThermoCS
#
# The directories are derived from DWSIM_DIR and are therefore not
# machine-specific in the source code.
# ---------------------------------------------------------------------

assembly_directories = [
    dwsim_path,
    dwsim_path / "ThermoCS",
]

for directory in assembly_directories:

    if not directory.exists():
        raise RuntimeError(
            f"Required DWSIM assembly directory does not exist:\n"
            f"{directory}"
        )

    directory_string = str(directory)

    if directory_string not in sys.path:
        sys.path.insert(0, directory_string)


# Also expose the directories through PATH for native/secondary
# dependencies that may be resolved by the DWSIM runtime.

current_path = os.environ.get("PATH", "")

path_entries = current_path.split(os.pathsep) if current_path else []

for directory in assembly_directories:

    directory_string = str(directory)

    if directory_string not in path_entries:
        path_entries.insert(0, directory_string)

os.environ["PATH"] = os.pathsep.join(path_entries)


# ---------------------------------------------------------------------
# 3. Load pythonnet and DWSIM Automation
# ---------------------------------------------------------------------

import clr

clr.AddReference("DWSIM.Automation")

from DWSIM.Automation import Automation3


# ---------------------------------------------------------------------
# 4. Locate the approved flowsheet using a repository-relative path
# ---------------------------------------------------------------------

project_root = Path(__file__).resolve().parents[1]

flowsheet_path = (
    project_root
    / "dwsim"
    / "BT_Distillation_Nominal_Converged.dwxml"
)

if not flowsheet_path.exists():
    raise FileNotFoundError(
        f"Approved flowsheet was not found:\n"
        f"{flowsheet_path}"
    )


# ---------------------------------------------------------------------
# 5. Load the flowsheet
# ---------------------------------------------------------------------

automation = Automation3()
flowsheet = None

try:

    print("Loading DWSIM flowsheet...")
    print(f"DWSIM directory : {dwsim_path}")
    print(f"ThermoCS        : {dwsim_path / 'ThermoCS'}")
    print(f"Flowsheet       : {flowsheet_path}")

    flowsheet = automation.LoadFlowsheet(
        str(flowsheet_path)
    )

    print()
    print("DWSIM flowsheet loaded successfully.")
    print(
        f"Solved state on load: {bool(flowsheet.Solved)}"
    )


    # -----------------------------------------------------------------
    # 6. Verify expected DWSIM objects
    # -----------------------------------------------------------------

    expected_tags = [
        "Feed",
        "Column",
        "3",
        "4",
        "E1",
        "E2",
    ]

    print()
    print("Checking DWSIM object tags...")

    for tag in expected_tags:

        obj = flowsheet.GetFlowsheetSimulationObject(tag)

        if obj is None:
            raise RuntimeError(
                f"DWSIM object not found: {tag}"
            )

        print(
            f"  OK  {tag:<8} -> {type(obj).__name__}"
        )


    # -----------------------------------------------------------------
    # 7. Successful completion
    # -----------------------------------------------------------------

    print()
    print("=" * 60)
    print("LOAD-ONLY GATE PASSED")
    print("=" * 60)
    print()
    print("No DWSIM calculation was performed.")
    print("No flowsheet inputs were modified.")


finally:

    try:
        automation.ReleaseResources()
    except Exception:
        pass