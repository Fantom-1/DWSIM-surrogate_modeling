from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from automation.dwsim_runner import (
    get_object,
    invoke_method,
    get_property,
)


BASE_FLOWSHEET = (
    ROOT / "dwsim" / "BT_Distillation_C01_Converged.dwxmz"
)


def main():

    from DWSIM.Automation import Automation3

    automation = Automation3()

    flowsheet = automation.LoadFlowsheet(
        str(BASE_FLOWSHEET.resolve())
    )

    column = get_object(flowsheet, "Column")

    specs = invoke_method(
        column,
        "get_Specs"
    )

    reflux_spec = specs["C"]

    print("=" * 80)
    print("DWSIM REFLUX SPECIFICATION CONTROL TEST")
    print("=" * 80)

    test_values = [
        1.60,
        1.80,
        2.00,
        2.20,
        2.40,
    ]

    for value in test_values:

        print()
        print("-" * 80)
        print(f"REQUESTED REFLUX = {value:.2f}")
        print("-" * 80)

        reflux_spec.SpecValue = float(value)

        print("Before calculation:")
        print(
            f"  C.SpecValue       = "
            f"{reflux_spec.SpecValue}"
        )

        print(
            f"  C.CalculatedValue = "
            f"{reflux_spec.CalculatedValue}"
        )

        print(
            "  Column.RefluxRatio =",
            get_property(
                column,
                "RefluxRatio"
            )
        )

        try:

            automation_exceptions = (
                automation.CalculateFlowsheet3(
                    flowsheet,
                    120,
                )
            )

            print()
            print("After calculation:")

            print(
                f"  C.SpecValue        = "
                f"{reflux_spec.SpecValue}"
            )

            print(
                f"  C.CalculatedValue  = "
                f"{reflux_spec.CalculatedValue}"
            )

            print(
                "  Column.RefluxRatio =",
                get_property(
                    column,
                    "RefluxRatio"
                )
            )

            print()
            print("Calculation status:")
            print(
                f"  Exceptions = "
                f"{automation_exceptions}"
            )

            print(
                "  Flowsheet.Solved =",
                get_property(
                    flowsheet,
                    "Solved"
                )
            )

        except Exception as exc:

            print()
            print("CALCULATION ERROR:")
            print(type(exc).__name__)
            print(exc)


if __name__ == "__main__":
    main()