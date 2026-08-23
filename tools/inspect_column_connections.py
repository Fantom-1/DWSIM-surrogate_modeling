from pathlib import Path
import os
import sys
import clr

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FLOWSHEET = (
    PROJECT_ROOT
    / "dwsim"
    / "BT_Distillation_Nominal_Converged.dwxml"
)

DWSIM_DIR = os.environ.get("DWSIM_DIR")

if not DWSIM_DIR:
    raise RuntimeError("DWSIM_DIR is not set.")

DWSIM_DIR = Path(DWSIM_DIR).resolve()

if not DWSIM_DIR.is_dir():
    raise RuntimeError(f"DWSIM_DIR does not exist:\n{DWSIM_DIR}")

if str(DWSIM_DIR) not in os.environ.get("PATH", ""):
    os.environ["PATH"] = (
        str(DWSIM_DIR)
        + os.pathsep
        + os.environ.get("PATH", "")
    )

sys.path.insert(0, str(DWSIM_DIR))

clr.AddReference("DWSIM.Automation")

from DWSIM.Automation import Automation3


def show_object(name, obj):
    print()
    print("=" * 70)
    print(name)
    print("=" * 70)

    print("CLR type:")
    print(obj.GetType().FullName)

    print()
    print("Relevant properties:")

    for prop in obj.GetType().GetProperties():
        pname = prop.Name

        if any(
            key in pname.lower()
            for key in (
                "material",
                "stream",
                "feed",
                "connection",
                "stage",
            )
        ):
            try:
                value = prop.GetValue(obj, None)
            except Exception as exc:
                value = f"<ERROR: {exc}>"

            print(f"{pname:35} = {value}")

    print()
    print("Relevant methods:")

    for method in obj.GetType().GetMethods():
        name = method.Name

        if any(
            key in name.lower()
            for key in (
                "stream",
                "feed",
                "connect",
                "stage",
            )
        ):
            params = method.GetParameters()

            signature = ", ".join(
                p.ParameterType.FullName
                for p in params
            )

            print(
                f"{name}({signature})"
            )


def main():

    print("=" * 70)
    print("DWSIM COLUMN CONNECTION INSPECTION")
    print("=" * 70)

    print()
    print(f"Project root : {PROJECT_ROOT}")
    print(f"Flowsheet    : {FLOWSHEET}")

    automation = Automation3()

    flowsheet = automation.LoadFlowsheet(
        str(FLOWSHEET)
    )

    print()
    print("Flowsheet loaded successfully.")

    column = flowsheet.GetFlowsheetSimulationObject(
        "Column"
    )

    feed = flowsheet.GetFlowsheetSimulationObject(
        "Feed"
    )

    show_object(
        "COLUMN",
        column,
    )

    show_object(
        "FEED",
        feed,
    )

    print()
    print("=" * 70)
    print("COLUMN MATERIAL STREAMS VALUE")
    print("=" * 70)

    try:
        material_streams = column.GetType().GetProperty(
            "MaterialStreams"
        )

        if material_streams is None:
            print("MaterialStreams property not found.")

        else:
            value = material_streams.GetValue(
                column,
                None,
            )

            print(
                "MaterialStreams CLR type:",
                value.GetType().FullName
                if value is not None
                else "None",
            )

            print(
                "MaterialStreams value:",
                value,
            )

            if value is not None:

                try:
                    print()
                    print("Enumerating MaterialStreams:")

                    for i, stream in enumerate(value):

                        if stream is None:
                            print(
                                f"[{i}] None"
                            )
                            continue

                        print(
                            f"[{i}] "
                            f"{stream.GetType().FullName}"
                        )

                        try:
                            print(
                                "     Name =",
                                stream.Name,
                            )
                        except Exception:
                            pass

                except Exception as exc:
                    print(
                        "Enumeration failed:",
                        exc,
                    )

    except Exception as exc:
        print(
            "MaterialStreams inspection failed:",
            exc,
        )

    print()
    print("=" * 70)
    print("CURRENT FEED STAGE")
    print("=" * 70)

    try:
        stage_method = column.GetType().GetMethod(
            "GetStreamFeedStageIndex",
            [feed.GetType()],
        )

        if stage_method is not None:
            stage = stage_method.Invoke(
                column,
                [feed],
            )

            print(
                "Feed stage index:",
                stage,
            )
        else:
            print(
                "Exact GetStreamFeedStageIndex overload "
                "not found."
            )

    except Exception as exc:
        print(
            "Could not read feed stage:",
            exc,
        )

    print()
    print("=" * 70)
    print("INSPECTION COMPLETE")
    print("=" * 70)

    print()
    print("No DWSIM calculation was performed.")
    print("No flowsheet values were modified.")
    print("The flowsheet was not saved.")

    try:
        automation.ReleaseResources()
    except Exception:
        pass


if __name__ == "__main__":
    main()