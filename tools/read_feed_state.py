"""
Phase 4 — DWSIM MaterialStream method invocation test.

Purpose:
    Invoke the concrete MaterialStream GetTemperature() method through
    .NET reflection because Python.NET exposes the object through the
    ISimulationObject interface.

No calculation.
No modification.
No save.
"""

import os
import sys
from pathlib import Path


# ---------------------------------------------------------------------
# 1. DWSIM configuration
# ---------------------------------------------------------------------

DWSIM_DIR = os.environ.get("DWSIM_DIR")

if not DWSIM_DIR:
    raise RuntimeError("DWSIM_DIR is not set.")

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
# 5. Reflection method helper
# ---------------------------------------------------------------------

def invoke_dotnet_method(obj, method_name, *args):
    """
    Invoke a method on the object's concrete CLR runtime type.

    This bypasses the Python.NET ISimulationObject wrapper and invokes
    the method directly on the concrete DWSIM object.
    """

    runtime_type = obj.GetType()

    methods = [
        method
        for method in runtime_type.GetMethods()
        if method.Name == method_name
    ]

    if not methods:
        raise AttributeError(
            f"Method '{method_name}' was not found on "
            f"{runtime_type.FullName}"
        )

    if len(methods) > 1:
        print(
            f"WARNING: {method_name} has {len(methods)} overloads."
        )

    # For this test GetTemperature() has no arguments.
    method = methods[0]

    return method.Invoke(
        obj,
        list(args) if args else None
    )


# ---------------------------------------------------------------------
# 6. Load flowsheet
# ---------------------------------------------------------------------

automation = Automation3()

try:

    flowsheet = automation.LoadFlowsheet(
        str(flowsheet_path)
    )

    feed = flowsheet.GetFlowsheetSimulationObject(
        "Feed"
    )

    if feed is None:
        raise RuntimeError("Feed object was not found.")

    print("=" * 70)
    print("DWSIM MATERIALSTREAM METHOD INVOCATION TEST")
    print("=" * 70)

    print()
    print(
        f"Python type : {type(feed)}"
    )

    print(
        f"CLR type    : {feed.GetType().FullName}"
    )

    # ---------------------------------------------------------------
    # Locate GetTemperature()
    # ---------------------------------------------------------------

    print()
    print("-" * 70)
    print("GetTemperature()")
    print("-" * 70)

    temperature_methods = [
        method
        for method in feed.GetType().GetMethods()
        if method.Name == "GetTemperature"
    ]

    for method in temperature_methods:
        print(f"Method: {method}")
        print(f"Return type: {method.ReturnType.FullName}")

        for parameter in method.GetParameters():
            print(
                f"  Parameter: "
                f"{parameter.ParameterType.FullName} "
                f"{parameter.Name}"
            )

    # ---------------------------------------------------------------
    # Invoke method
    # ---------------------------------------------------------------

    temperature = invoke_dotnet_method(
        feed,
        "GetTemperature"
    )

    print()
    print(
        f"Temperature returned: {temperature}"
    )

    print()
    print("=" * 70)
    print("METHOD INVOCATION TEST PASSED")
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