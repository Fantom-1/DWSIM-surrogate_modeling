"""
Read-only inspection of the DWSIM distillation column.

Purpose
-------
Identify:
    - column specifications
    - stage structure
    - connected material streams
    - feed-stage index
    - important column properties

No calculation.
No modification.
No save.
"""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
AUTOMATION_DIR = PROJECT_ROOT / "automation"

if str(AUTOMATION_DIR) not in sys.path:
    sys.path.insert(0, str(AUTOMATION_DIR))

from dwsim_adapter import DWSIMAdapter


FLOWSHEET_PATH = (
    PROJECT_ROOT
    / "dwsim"
    / "BT_Distillation_Nominal_Converged.dwxml"
)


def print_object_summary(adapter, tag):

    print()
    print(f"OBJECT: {tag}")
    print("-" * 70)

    obj = adapter.get_object(tag)

    runtime_type = obj.GetType()

    print(
        f"CLR type: {runtime_type.FullName}"
    )

    # MaterialStream-specific read attempts.
    material_methods = [
        "GetTemperature",
        "GetPressure",
        "GetMolarFlow",
        "GetMassFlow",
        "GetOverallComposition",
        "GetMassEnthalpy",
        "GetMassEntropy",
        "GetEnergyFlow",
    ]

    for method_name in material_methods:

        try:

            value = adapter.invoke_method(
                obj,
                method_name
            )

            if method_name == "GetOverallComposition":
                value = list(value)

            print(
                f"{method_name:<30} = {value}"
            )

        except Exception:

            pass


def main():

    print("=" * 70)
    print("DWSIM COLUMN SPECIFICATION / CONNECTION INSPECTION")
    print("=" * 70)

    adapter = DWSIMAdapter()

    try:

        adapter.load_flowsheet(
            FLOWSHEET_PATH
        )

        column = adapter.get_object(
            "Column"
        )

        column_type = column.GetType()

        # ============================================================
        # Basic column state
        # ============================================================

        print()
        print("-" * 70)
        print("COLUMN STATE")
        print("-" * 70)

        basic_properties = [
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
            "RefluxedAbsorber",
        ]

        for property_name in basic_properties:

            try:

                prop = column_type.GetProperty(
                    property_name
                )

                value = prop.GetValue(
                    column,
                    None
                )

                print(
                    f"{property_name:<30} = {value}"
                )

            except Exception as exc:

                print(
                    f"{property_name:<30} = "
                    f"[ERROR: {exc}]"
                )

        # ============================================================
        # Specifications
        # ============================================================

        print()
        print("-" * 70)
        print("COLUMN SPECIFICATIONS")
        print("-" * 70)

        specs_property = column_type.GetProperty(
            "Specs"
        )

        specs = specs_property.GetValue(
            column,
            None
        )

        print(
            f"Specs CLR type: "
            f"{specs.GetType().FullName}"
        )

        try:

            for key in specs.Keys:

                spec = specs[key]

                print()
                print(
                    f"Specification key: {key}"
                )

                spec_type = spec.GetType()

                spec_properties = [
                    "ID",
                    "Type",
                    "Value",
                    "Units",
                    "CalculatedValue",
                    "Compound",
                ]

                for property_name in spec_properties:

                    try:

                        prop = spec_type.GetProperty(
                            property_name
                        )

                        if prop is None:
                            continue

                        value = prop.GetValue(
                            spec,
                            None
                        )

                        print(
                            f"  {property_name:<22} = {value}"
                        )

                    except Exception:

                        pass

                print(
                    f"  CLR type                = "
                    f"{spec_type.FullName}"
                )

        except Exception as exc:

            print(
                f"Could not enumerate Specs: {exc}"
            )

        # ============================================================
        # Stage information
        # ============================================================

        print()
        print("-" * 70)
        print("STAGE COLLECTION")
        print("-" * 70)

        stages_property = column_type.GetProperty(
            "Stages"
        )

        stages = stages_property.GetValue(
            column,
            None
        )

        print(
            f"Number of stage objects: "
            f"{stages.Count}"
        )

        for index in range(stages.Count):

            stage = stages[index]
            stage_type = stage.GetType()

            print()
            print(
                f"Stage collection index: {index}"
            )

            print(
                f"CLR type: "
                f"{stage_type.FullName}"
            )

            interesting = [
                "Name",
                "Index",
                "Temperature",
                "Pressure",
                "VaporFlow",
                "LiquidFlow",
            ]

            for property_name in interesting:

                try:

                    prop = stage_type.GetProperty(
                        property_name
                    )

                    if prop is None:
                        continue

                    value = prop.GetValue(
                        stage,
                        None
                    )

                    print(
                        f"  {property_name:<20} = {value}"
                    )

                except Exception:

                    pass

        # ============================================================
        # Material stream objects
        # ============================================================

        print()
        print("-" * 70)
        print("KNOWN MATERIAL STREAMS")
        print("-" * 70)

        for tag in [
            "Feed",
            "3",
            "4",
        ]:

            try:

                print_object_summary(
                    adapter,
                    tag
                )

            except Exception as exc:

                print(
                    f"\n{tag}: ERROR: {exc}"
                )

        # ============================================================
        # Feed stage
        # ============================================================

        print()
        print("-" * 70)
        print("FEED STAGE")
        print("-" * 70)

        try:

            feed = adapter.get_object(
                "Feed"
            )

            feed_stage = adapter.invoke_method(
                column,
                "GetStreamFeedStageIndex",
                feed
            )

            print(
                f"Feed stage index: {feed_stage}"
            )

        except Exception as exc:

            print(
                f"Could not determine feed stage: {exc}"
            )

        # ============================================================
        # Finish
        # ============================================================

        print()
        print("=" * 70)
        print("COLUMN INSPECTION COMPLETE")
        print("=" * 70)

        print()
        print("No DWSIM calculation was performed.")
        print("No flowsheet values were modified.")
        print("The flowsheet was not saved.")

    finally:

        adapter.release()


if __name__ == "__main__":
    main()