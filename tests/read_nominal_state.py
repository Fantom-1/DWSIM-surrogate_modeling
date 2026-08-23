"""
Phase 4 — DWSIM read-only state inspection.

Purpose:
    Load the approved flowsheet and inspect the current state exposed
    through the DWSIM Automation API.

IMPORTANT:
    This script does NOT:
        - modify any flowsheet values
        - calculate the flowsheet
        - save the flowsheet

It is an API-discovery and baseline-recording step.
"""

import os
import sys
from pathlib import Path


# ---------------------------------------------------------------------
# 1. Read DWSIM installation from the local environment
# ---------------------------------------------------------------------

DWSIM_DIR = os.environ.get("DWSIM_DIR")

if not DWSIM_DIR:
    raise RuntimeError(
        "DWSIM_DIR is not set.\n"
        "Set it before running the script."
    )

dwsim_path = Path(DWSIM_DIR).expanduser().resolve()

if not dwsim_path.exists():
    raise RuntimeError(
        f"DWSIM_DIR does not exist:\n{dwsim_path}"
    )


# ---------------------------------------------------------------------
# 2. Configure DWSIM assembly locations
# ---------------------------------------------------------------------

assembly_directories = [
    dwsim_path,
    dwsim_path / "ThermoCS",
]

for directory in assembly_directories:

    if not directory.exists():
        raise RuntimeError(
            f"Required DWSIM directory does not exist:\n{directory}"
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
# 3. Load DWSIM Automation API
# ---------------------------------------------------------------------

import clr

clr.AddReference("DWSIM.Automation")

from DWSIM.Automation import Automation3


# ---------------------------------------------------------------------
# 4. Locate the approved flowsheet
# ---------------------------------------------------------------------

project_root = Path(__file__).resolve().parents[1]

flowsheet_path = (
    project_root
    / "dwsim"
    / "BT_Distillation_Nominal_Converged.dwxml"
)

if not flowsheet_path.exists():
    raise FileNotFoundError(
        f"Flowsheet not found:\n{flowsheet_path}"
    )


# ---------------------------------------------------------------------
# 5. Helper for safe property reading
# ---------------------------------------------------------------------

def read_property(obj, property_name):
    """
    Safely read a .NET/Python.NET property.

    Returns:
        (success, value)
    """

    try:
        value = getattr(obj, property_name)
        return True, value

    except Exception as exc:
        return False, str(exc)


def print_property(obj, property_name):
    """
    Print one property if it exists.
    """

    success, value = read_property(obj, property_name)

    if success:
        print(f"  {property_name:<30} = {value}")
        return True

    return False


# ---------------------------------------------------------------------
# 6. Load the flowsheet
# ---------------------------------------------------------------------

automation = Automation3()
flowsheet = None

try:

    print("=" * 70)
    print("DWSIM READ-ONLY NOMINAL STATE INSPECTION")
    print("=" * 70)

    print()
    print(f"DWSIM directory : {dwsim_path}")
    print(f"Flowsheet       : {flowsheet_path}")

    flowsheet = automation.LoadFlowsheet(
        str(flowsheet_path)
    )

    print()
    print("Flowsheet loaded.")
    print(f"Solved state    : {bool(flowsheet.Solved)}")


    # -----------------------------------------------------------------
    # 7. Locate expected objects
    # -----------------------------------------------------------------

    feed = flowsheet.GetFlowsheetSimulationObject("Feed")
    column = flowsheet.GetFlowsheetSimulationObject("Column")
    distillate = flowsheet.GetFlowsheetSimulationObject("3")
    bottoms = flowsheet.GetFlowsheetSimulationObject("4")
    condenser = flowsheet.GetFlowsheetSimulationObject("E1")
    reboiler = flowsheet.GetFlowsheetSimulationObject("E2")


    objects = {
        "Feed": feed,
        "Column": column,
        "Distillate": distillate,
        "Bottoms": bottoms,
        "Condenser Energy": condenser,
        "Reboiler Energy": reboiler,
    }


    # -----------------------------------------------------------------
    # 8. Confirm objects
    # -----------------------------------------------------------------

    print()
    print("-" * 70)
    print("OBJECTS")
    print("-" * 70)

    for name, obj in objects.items():

        if obj is None:
            print(f"  ERROR: {name} not found")
        else:
            print(
                f"  {name:<20} -> {type(obj).__name__}"
            )


    # -----------------------------------------------------------------
    # 9. Inspect Feed
    # -----------------------------------------------------------------

    print()
    print("-" * 70)
    print("FEED OBJECT")
    print("-" * 70)

    feed_properties = [
        "Temperature",
        "Pressure",
        "MolarFlow",
        "MassFlow",
        "VolumetricFlow",
        "VaporFraction",
        "Enthalpy",
        "Entropy",
    ]

    for prop in feed_properties:
        print_property(feed, prop)


    # -----------------------------------------------------------------
    # 10. Inspect Feed stream composition
    # -----------------------------------------------------------------

    print()
    print("-" * 70)
    print("FEED COMPOSITION / STREAM INFORMATION")
    print("-" * 70)

    for prop in [
        "Phases",
        "Compounds",
        "GraphicObject",
        "SpecType",
    ]:
        print_property(feed, prop)


    # -----------------------------------------------------------------
    # 11. Inspect column object
    # -----------------------------------------------------------------

    print()
    print("-" * 70)
    print("COLUMN OBJECT")
    print("-" * 70)

    column_properties = [
        "NumberOfStages",
        "Stages",
        "FeedStage",
        "Pressure",
        "Condenser",
        "Reboiler",
        "Specifications",
        "ColumnSolver",
    ]

    for prop in column_properties:
        print_property(column, prop)


    # -----------------------------------------------------------------
    # 12. Inspect product streams
    # -----------------------------------------------------------------

    print()
    print("-" * 70)
    print("DISTILLATE")
    print("-" * 70)

    for prop in [
        "Temperature",
        "Pressure",
        "MolarFlow",
        "MassFlow",
        "VolumetricFlow",
        "VaporFraction",
        "Enthalpy",
        "Entropy",
    ]:
        print_property(distillate, prop)


    print()
    print("-" * 70)
    print("BOTTOMS")
    print("-" * 70)

    for prop in [
        "Temperature",
        "Pressure",
        "MolarFlow",
        "MassFlow",
        "VolumetricFlow",
        "VaporFraction",
        "Enthalpy",
        "Entropy",
    ]:
        print_property(bottoms, prop)


    # -----------------------------------------------------------------
    # 13. Inspect energy streams
    # -----------------------------------------------------------------

    print()
    print("-" * 70)
    print("CONDENSER ENERGY")
    print("-" * 70)

    for prop in [
        "EnergyFlow",
        "EnergyFlowSpec",
        "Energy",
    ]:
        print_property(condenser, prop)


    print()
    print("-" * 70)
    print("REBOILER ENERGY")
    print("-" * 70)

    for prop in [
        "EnergyFlow",
        "EnergyFlowSpec",
        "Energy",
    ]:
        print_property(reboiler, prop)


    # -----------------------------------------------------------------
    # 14. Print available public properties for API discovery
    # -----------------------------------------------------------------

    print()
    print("=" * 70)
    print("AVAILABLE PUBLIC PROPERTIES")
    print("=" * 70)

    for name, obj in objects.items():

        if obj is None:
            continue

        print()
        print(f"[{name}]")

        try:
            properties = [
                p.Name
                for p in obj.GetType().GetProperties()
            ]

            for property_name in sorted(properties):
                print(f"  {property_name}")

        except Exception as exc:
            print(f"  Could not inspect properties: {exc}")


    # -----------------------------------------------------------------
    # 15. IMPORTANT: no calculation
    # -----------------------------------------------------------------

    print()
    print("=" * 70)
    print("READ-ONLY INSPECTION COMPLETE")
    print("=" * 70)
    print()
    print("No CalculateFlowsheet call was made.")
    print("No flowsheet values were modified.")
    print("The flowsheet was not saved.")


finally:

    try:
        automation.ReleaseResources()
    except Exception:
        pass