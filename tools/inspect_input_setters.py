"""
Complete DWSIM API contract inspection for the surrogate runner.

This script performs NO calculations.
It modifies NOTHING.
It does NOT save the flowsheet.

Purpose:
    Establish the exact CLR signatures and parameter types required by
    every DWSIM method/property used by the execution layer.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


# ============================================================================
# PROJECT PATH
# ============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

FLOWSHEET_PATH = (
    PROJECT_ROOT
    / "dwsim"
    / "BT_Distillation_Nominal_Converged.dwxml"
)


# ============================================================================
# DWSIM INSTALLATION
# ============================================================================

DWSIM_DIR = os.environ.get("DWSIM_DIR")

if not DWSIM_DIR:
    raise RuntimeError(
        "DWSIM_DIR is not set.\n"
        "Set it to the local DWSIM installation root."
    )

DWSIM_DIR = Path(DWSIM_DIR).expanduser().resolve()

if not DWSIM_DIR.is_dir():
    raise RuntimeError(
        f"DWSIM_DIR does not exist:\n{DWSIM_DIR}"
    )

THERMOCS_DIR = DWSIM_DIR / "ThermoCS"

if not THERMOCS_DIR.is_dir():
    raise RuntimeError(
        "ThermoCS directory not found:\n"
        f"{THERMOCS_DIR}"
    )


for directory in (DWSIM_DIR, THERMOCS_DIR):

    value = str(directory)

    if value not in os.environ.get("PATH", ""):
        os.environ["PATH"] = (
            value
            + os.pathsep
            + os.environ.get("PATH", "")
        )

    if value not in sys.path:
        sys.path.insert(0, value)


# ============================================================================
# PYTHONNET
# ============================================================================

try:
    import clr
except ImportError as exc:
    raise RuntimeError(
        "pythonnet is required."
    ) from exc


clr.AddReference("DWSIM.Automation")

from DWSIM.Automation import Automation3


# ============================================================================
# HELPERS
# ============================================================================

def format_type(t):
    try:
        return t.FullName
    except Exception:
        return str(t)


def print_method_signatures(obj, method_names):
    runtime_type = obj.GetType()

    print(
        f"\nRuntime CLR type: {runtime_type.FullName}"
    )

    print("-" * 78)

    methods = runtime_type.GetMethods()

    for method_name in method_names:

        matches = [
            method
            for method in methods
            if method.Name == method_name
        ]

        print(f"\n{method_name}")

        if not matches:
            print("  NOT FOUND")
            continue

        for index, method in enumerate(matches, start=1):

            print(
                f"  Overload {index}: "
                f"{format_type(method.ReturnType)} "
                f"{method.Name}("
            )

            parameters = method.GetParameters()

            for parameter_index, parameter in enumerate(
                parameters
            ):

                print(
                    f"      [{parameter_index}] "
                    f"{format_type(parameter.ParameterType)} "
                    f"{parameter.Name}"
                )

            print("  )")


def print_property_signatures(obj, property_names):
    runtime_type = obj.GetType()

    print(
        f"\nRuntime CLR type: {runtime_type.FullName}"
    )

    print("-" * 78)

    for property_name in property_names:

        prop = runtime_type.GetProperty(
            property_name
        )

        print(f"\n{property_name}")

        if prop is None:
            print("  NOT FOUND")
            continue

        print(
            f"  Type       : "
            f"{format_type(prop.PropertyType)}"
        )

        print(
            f"  CanRead    : "
            f"{prop.CanRead}"
        )

        print(
            f"  CanWrite   : "
            f"{prop.CanWrite}"
        )


# ============================================================================
# MAIN
# ============================================================================

def main():

    print("=" * 78)
    print("DWSIM COMPLETE RUNNER API CONTRACT INSPECTION")
    print("=" * 78)

    print("\nProject root:")
    print(PROJECT_ROOT)

    print("\nDWSIM installation:")
    print(DWSIM_DIR)

    print("\nThermoCS:")
    print(THERMOCS_DIR)

    print("\nFlowsheet:")
    print(FLOWSHEET_PATH)

    if not FLOWSHEET_PATH.is_file():
        raise FileNotFoundError(
            f"Flowsheet not found:\n{FLOWSHEET_PATH}"
        )

    # ------------------------------------------------------------------------
    # LOAD
    # ------------------------------------------------------------------------

    automation = Automation3()

    flowsheet = automation.LoadFlowsheet(
        str(FLOWSHEET_PATH)
    )

    print("\nFlowsheet loaded successfully.")

    # ------------------------------------------------------------------------
    # AUTOMATION API
    # ------------------------------------------------------------------------

    print("\n")
    print("=" * 78)
    print("AUTOMATION API")
    print("=" * 78)

    print_method_signatures(
        automation,
        [
            "LoadFlowsheet",
            "CalculateFlowsheet3",
            "ReleaseResources",
        ],
    )

    # ------------------------------------------------------------------------
    # OBJECTS
    # ------------------------------------------------------------------------

    feed = flowsheet.GetFlowsheetSimulationObject(
        "Feed"
    )

    column = flowsheet.GetFlowsheetSimulationObject(
        "Column"
    )

    distillate = flowsheet.GetFlowsheetSimulationObject(
        "3"
    )

    bottoms = flowsheet.GetFlowsheetSimulationObject(
        "4"
    )

    # ------------------------------------------------------------------------
    # FEED METHODS
    # ------------------------------------------------------------------------

    print("\n")
    print("=" * 78)
    print("MATERIAL STREAM — INPUT/OUTPUT METHODS")
    print("=" * 78)

    print_method_signatures(
        feed,
        [
            "SetTemperature",
            "SetPressure",
            "SetOverallMolarComposition",
            "SetMolarFlow",
            "GetTemperature",
            "GetPressure",
            "GetMolarFlow",
            "GetMassFlow",
            "GetOverallComposition",
            "GetEnergyFlow",
            "GetMassEnthalpy",
            "GetMassEntropy",
            "GetPhaseMolarFraction",
        ],
    )

    # ------------------------------------------------------------------------
    # FEED PROPERTIES
    # ------------------------------------------------------------------------

    print("\n")
    print("=" * 78)
    print("MATERIAL STREAM — PROPERTIES")
    print("=" * 78)

    print_property_signatures(
        feed,
        [
            "Temperature",
            "Pressure",
            "DefinedFlow",
            "InputComposition",
            "ComponentIds",
            "ComponentName",
            "CompositionBasis",
            "Mixture",
            "Phases",
            "ErrorMessage",
        ],
    )

    # ------------------------------------------------------------------------
    # COLUMN METHODS
    # ------------------------------------------------------------------------

    print("\n")
    print("=" * 78)
    print("DISTILLATION COLUMN — METHODS")
    print("=" * 78)

    print_method_signatures(
        column,
        [
            "SetNumberOfStages",
            "SetStreamFeedStage",
            "SetReboilerSpec",
            "SetCondenserSpec",
            "SetTopPressure",
            "GetStreamFeedStageIndex",
        ],
    )

    # ------------------------------------------------------------------------
    # COLUMN PROPERTIES
    # ------------------------------------------------------------------------

    print("\n")
    print("=" * 78)
    print("DISTILLATION COLUMN — PROPERTIES")
    print("=" * 78)

    print_property_signatures(
        column,
        [
            "NumberOfStages",
            "RefluxRatio",
            "ColumnPressureDrop",
            "CondenserDeltaP",
            "CondenserDuty",
            "ReboilerDuty",
            "CondenserType",
            "DistillateFlowRate",
            "VaporFlowRate",
            "VaporFlowRateUnit",
            "Specs",
            "Stages",
            "ErrorMessage",
        ],
    )

    # ------------------------------------------------------------------------
    # OUTPUT STREAM METHODS
    # ------------------------------------------------------------------------

    print("\n")
    print("=" * 78)
    print("PRODUCT STREAM — METHODS")
    print("=" * 78)

    for name, stream in [
        ("DISTILLATE / STREAM 3", distillate),
        ("BOTTOMS / STREAM 4", bottoms),
    ]:

        print(f"\n{name}")

        print_method_signatures(
            stream,
            [
                "GetTemperature",
                "GetPressure",
                "GetMolarFlow",
                "GetMassFlow",
                "GetOverallComposition",
                "GetEnergyFlow",
                "GetMassEnthalpy",
                "GetMassEntropy",
                "GetPhaseMolarFraction",
            ],
        )

    # ------------------------------------------------------------------------
    # COMPLETE
    # ------------------------------------------------------------------------

    print("\n")
    print("=" * 78)
    print("API CONTRACT INSPECTION COMPLETE")
    print("=" * 78)

    print("\nNo DWSIM calculation was performed.")
    print("No flowsheet values were modified.")
    print("The flowsheet was not saved.")

    try:
        automation.ReleaseResources()
    except Exception:
        pass


if __name__ == "__main__":
    main()