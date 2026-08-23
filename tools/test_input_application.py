"""
Verify that one DOE point is applied to DWSIM correctly.

No calculation is performed.
No flowsheet is saved.
"""

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from automation.dwsim_runner import (
    get_object,
    invoke_method,
    set_inputs,
    BASE_FLOWSHEET,
    TAGS,
)

from DWSIM.Automation import Automation3


MANIFEST = ROOT / "data" / "manifests" / "pilot_doe_manifest.csv"


def main():

    print("=" * 70)
    print("DWSIM DOE INPUT APPLICATION TEST")
    print("=" * 70)

    with MANIFEST.open(encoding="utf-8") as f:
        row = next(csv.DictReader(f))

    print()
    print("DOE POINT")
    print("-" * 70)

    print("run_id              :", row["run_id"])
    print("feed temperature    :", row["feed_temperature_C"], "°C")
    print("feed pressure       :", row["feed_pressure_bar"], "bar")
    print("feed benzene        :", row["feed_benzene_fraction"])
    print("reflux ratio        :", row["reflux_ratio"])
    print("bottoms target      :", row["bottoms_rate_kmol_h"], "kmol/h")
    print("configuration       :", row["configuration_id"])
    print("number of stages    :", row["num_stages"])
    print("feed stage          :", row["feed_stage"])

    automation = Automation3()

    flowsheet = automation.LoadFlowsheet(
        str(BASE_FLOWSHEET.resolve())
    )

    print()
    print("Flowsheet loaded successfully.")

    feed = get_object(flowsheet, TAGS["feed"])
    column = get_object(flowsheet, TAGS["column"])

    print()
    print("RUNTIME TYPES")
    print("-" * 70)

    print("Feed   :", feed.GetType().FullName)
    print("Column :", column.GetType().FullName)

    # ------------------------------------------------------------
    # Apply exactly the same input sequence used by the runner.
    # ------------------------------------------------------------

    set_inputs(flowsheet, row)

    print()
    print("APPLIED DWSIM STATE")
    print("-" * 70)

    temperature = float(
        invoke_method(feed, "GetTemperature")
    )

    pressure = float(
        invoke_method(feed, "GetPressure")
    )

    molar_flow = float(
        invoke_method(feed, "GetMolarFlow")
    )

    composition = list(
        invoke_method(feed, "GetOverallComposition")
    )

    number_of_stages = int(
        invoke_method(column, "get_NumberOfStages")
    )

    reflux_ratio = float(
        invoke_method(column, "get_RefluxRatio")
    )

    print(
        "Temperature        :",
        temperature - 273.15,
        "°C",
    )

    print(
        "Pressure           :",
        pressure / 100000.0,
        "bar",
    )

    print(
        "Feed flow          :",
        molar_flow * 3.6,
        "kmol/h",
    )

    print(
        "Benzene fraction   :",
        composition[0],
    )

    print(
        "Stages             :",
        number_of_stages,
    )

    print(
        "Reflux ratio       :",
        reflux_ratio,
    )

    specs = invoke_method(column, "get_Specs")

    print()
    print("COLUMN SPECIFICATIONS")
    print("-" * 70)

    for key, spec in specs.items():
        print(
            f"{key}: "
            f"SpecValue={invoke_method(spec, 'get_SpecValue')}, "
            f"SpecUnit={invoke_method(spec, 'get_SpecUnit')}, "
            f"SType={invoke_method(spec, 'get_SType')}, "
            f"CalculatedValue={invoke_method(spec, 'get_CalculatedValue')}"
        )

    automation.ReleaseResources()

    print()
    print("=" * 70)
    print("INPUT APPLICATION TEST COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()