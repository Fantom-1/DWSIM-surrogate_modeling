"""
DWSIM adapter integration test.

This test is intentionally repository-relative.

The repository may be cloned anywhere on any Windows machine.
The only external dependency is the DWSIM installation directory,
provided through the DWSIM_DIR environment variable.
"""

from pathlib import Path
import sys


# Repository root:
# tests/dwsim_adapter_test.py
#       ↑
#       parents[1] = project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from automation.dwsim_adapter import DWSIMAdapter


# -------------------------------------------------------------------
# REPOSITORY PATHS
# -------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

FLOWSHEET_PATH = (
    PROJECT_ROOT
    / "dwsim"
    / "BT_Distillation_Nominal_Converged.dwxml"
)


# -------------------------------------------------------------------
# EXPECTED NOMINAL VALUES
# -------------------------------------------------------------------

EXPECTED_FEED_FLOW_KMOL_H = 100.0
EXPECTED_BOTTOMS_FLOW_KMOL_H = 40.0
EXPECTED_DISTILLATE_FLOW_KMOL_H = 60.0

EXPECTED_FEED_TEMPERATURE_C = 80.0
EXPECTED_FEED_PRESSURE_BAR = 1.0

EXPECTED_BENZENE_FRACTION = 0.50
EXPECTED_TOLUENE_FRACTION = 0.50

FLOW_TOLERANCE = 1e-6
VALUE_TOLERANCE = 1e-8


# -------------------------------------------------------------------
# HELPERS
# -------------------------------------------------------------------

def assert_close(
    actual,
    expected,
    label,
    tolerance=VALUE_TOLERANCE,
):

    error = abs(
        float(actual) - float(expected)
    )

    print(
        f"{label:<35}"
        f"actual={float(actual):.10f} "
        f"expected={float(expected):.10f} "
        f"error={error:.3e}"
    )

    if error > tolerance:

        raise AssertionError(
            f"{label} failed: "
            f"actual={actual}, "
            f"expected={expected}, "
            f"error={error}"
        )


# -------------------------------------------------------------------
# MAIN TEST
# -------------------------------------------------------------------

def main():

    print("=" * 70)
    print("DWSIM ADAPTER TEST")
    print("=" * 70)

    print()
    print(f"Project root : {PROJECT_ROOT}")
    print(f"Flowsheet    : {FLOWSHEET_PATH}")

    if not FLOWSHEET_PATH.exists():

        raise FileNotFoundError(
            f"Nominal flowsheet not found:\n"
            f"{FLOWSHEET_PATH}"
        )

    print()
    print("Loading flowsheet...")

    adapter = DWSIMAdapter()

    try:

        adapter.load_flowsheet(
            FLOWSHEET_PATH
        )

        print("Flowsheet loaded successfully.")

        # -----------------------------------------------------------
        # FEED
        # -----------------------------------------------------------

        feed = (
            adapter.read_material_stream_state(
                "Feed"
            )
        )

        feed_values = feed["converted"]

        print()
        print("-" * 70)
        print("FEED")
        print("-" * 70)

        print(
            f"Temperature : "
            f"{feed_values['temperature_C']:.10f} °C"
        )

        print(
            f"Pressure    : "
            f"{feed_values['pressure_bar']:.10f} bar"
        )

        print(
            f"Molar flow  : "
            f"{feed_values['molar_flow_kmol_h']:.10f} kmol/h"
        )

        print(
            f"Composition : "
            f"{feed_values['overall_molar_composition']}"
        )

        # -----------------------------------------------------------
        # NOMINAL FEED CHECKS
        # -----------------------------------------------------------

        print()
        print("-" * 70)
        print("NOMINAL FEED CHECKS")
        print("-" * 70)

        assert_close(
            feed_values["temperature_C"],
            EXPECTED_FEED_TEMPERATURE_C,
            "Feed temperature",
        )

        assert_close(
            feed_values["pressure_bar"],
            EXPECTED_FEED_PRESSURE_BAR,
            "Feed pressure",
        )

        assert_close(
            feed_values["molar_flow_kmol_h"],
            EXPECTED_FEED_FLOW_KMOL_H,
            "Feed flow",
            FLOW_TOLERANCE,
        )

        composition = (
            feed_values[
                "overall_molar_composition"
            ]
        )

        assert_close(
            composition[0],
            EXPECTED_BENZENE_FRACTION,
            "Benzene fraction",
        )

        assert_close(
            composition[1],
            EXPECTED_TOLUENE_FRACTION,
            "Toluene fraction",
        )

        assert_close(
            sum(composition),
            1.0,
            "Composition sum",
        )

        # -----------------------------------------------------------
        # COLUMN
        # -----------------------------------------------------------

        column = (
            adapter.read_column_streams()
        )

        column_values = column["column"]

        print()
        print("-" * 70)
        print("COLUMN")
        print("-" * 70)

        print(
            f"Number of stages : "
            f"{column_values['number_of_stages']}"
        )

        print(
            f"Feed stage       : "
            f"{column_values['feed_stage']}"
        )

        print(
            f"Reflux ratio     : "
            f"{column_values['reflux_ratio']}"
        )

        print(
            f"Pressure drop    : "
            f"{column_values['column_pressure_drop_Pa']} Pa"
        )

        print(
            f"Condenser duty   : "
            f"{column_values['condenser_duty_kW']} kW"
        )

        print(
            f"Reboiler duty    : "
            f"{column_values['reboiler_duty_kW']} kW"
        )

        print(
            f"Condenser type   : "
            f"{column_values['condenser_type']}"
        )

        # -----------------------------------------------------------
        # DISTILLATE
        # -----------------------------------------------------------

        distillate = (
            column["distillate"]["converted"]
        )

        print()
        print("-" * 70)
        print("DISTILLATE — STREAM 3")
        print("-" * 70)

        print(
            f"Temperature : "
            f"{distillate['temperature_C']} °C"
        )

        print(
            f"Pressure    : "
            f"{distillate['pressure_bar']} bar"
        )

        print(
            f"Molar flow  : "
            f"{distillate['molar_flow_kmol_h']} kmol/h"
        )

        print(
            f"Composition : "
            f"{distillate['overall_molar_composition']}"
        )

        # -----------------------------------------------------------
        # BOTTOMS
        # -----------------------------------------------------------

        bottoms = (
            column["bottoms"]["converted"]
        )

        print()
        print("-" * 70)
        print("BOTTOMS — STREAM 4")
        print("-" * 70)

        print(
            f"Temperature : "
            f"{bottoms['temperature_C']} °C"
        )

        print(
            f"Pressure    : "
            f"{bottoms['pressure_bar']} bar"
        )

        print(
            f"Molar flow  : "
            f"{bottoms['molar_flow_kmol_h']} kmol/h"
        )

        print(
            f"Composition : "
            f"{bottoms['overall_molar_composition']}"
        )

        # -----------------------------------------------------------
        # MATERIAL BALANCE
        # -----------------------------------------------------------

        feed_flow = (
            feed_values[
                "molar_flow_kmol_h"
            ]
        )

        distillate_flow = (
            distillate[
                "molar_flow_kmol_h"
            ]
        )

        bottoms_flow = (
            bottoms[
                "molar_flow_kmol_h"
            ]
        )

        balance_error = abs(
            feed_flow
            - distillate_flow
            - bottoms_flow
        )

        print()
        print("-" * 70)
        print("MATERIAL BALANCE")
        print("-" * 70)

        print(
            f"Feed                  : "
            f"{feed_flow:.10f} kmol/h"
        )

        print(
            f"Distillate + bottoms  : "
            f"{distillate_flow + bottoms_flow:.10f} kmol/h"
        )

        print(
            f"Balance error         : "
            f"{balance_error:.3e} kmol/h"
        )

        if balance_error > FLOW_TOLERANCE:

            raise AssertionError(
                "Material balance check failed."
            )

        # -----------------------------------------------------------
        # NOMINAL BOTTOMS / DISTILLATE
        # -----------------------------------------------------------

        assert_close(
            bottoms_flow,
            EXPECTED_BOTTOMS_FLOW_KMOL_H,
            "Bottoms flow",
            FLOW_TOLERANCE,
        )

        assert_close(
            distillate_flow,
            EXPECTED_DISTILLATE_FLOW_KMOL_H,
            "Distillate flow",
            FLOW_TOLERANCE,
        )

        print()
        print("=" * 70)
        print("DWSIM ADAPTER TEST PASSED")
        print("=" * 70)

        print()
        print("No DWSIM calculation was performed.")
        print("No flowsheet inputs were modified.")
        print("The flowsheet was not saved.")

    finally:

        adapter.release()


if __name__ == "__main__":
    main()