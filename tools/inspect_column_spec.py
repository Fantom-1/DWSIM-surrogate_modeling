"""
Inspect the actual DWSIM ColumnSpec CLR objects.

No DWSIM calculation is performed.
No flowsheet values are modified.
The flowsheet is not saved.
"""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Import the runner first.
# It performs the required DWSIM/pythonnet runtime initialization.
from automation.dwsim_runner import (
    get_object,
    invoke_method,
)

BASE_FLOWSHEET = ROOT / "dwsim" / "BT_Distillation_C01_Converged.dwxmz"


def main():

    print("=" * 70)
    print("DWSIM COLUMN SPECIFICATION INSPECTION")
    print("=" * 70)

    from DWSIM.Automation import Automation3

    automation = Automation3()
    flowsheet = automation.LoadFlowsheet(
        str(BASE_FLOWSHEET.resolve())
    )

    print()
    print("Flowsheet loaded successfully.")

    column = get_object(flowsheet, "Column")

    print()
    print("COLUMN")
    print("-" * 70)
    print("CLR type:")
    print(column.GetType().FullName)

    specs = invoke_method(column, "get_Specs")

    print()
    print("SPECIFICATIONS")
    print("-" * 70)

    for key in specs.Keys:

        spec = specs[key]

        print()
        print(f"SPECIFICATION KEY: {key}")
        print("-" * 50)

        spec_type = spec.GetType()

        print("CLR type:")
        print(spec_type.FullName)

        print()
        print("PUBLIC PROPERTIES:")

        for prop in spec_type.GetProperties():

            try:
                value = prop.GetValue(spec, None)
                print(f"{prop.Name:35} = {value}")
            except Exception as exc:
                print(
                    f"{prop.Name:35} = "
                    f"<unreadable: {exc}>"
                )


if __name__ == "__main__":
    main()