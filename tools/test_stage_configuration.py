from pathlib import Path
import os
import sys
import clr

from System import Array, Int32, Object


PROJECT_ROOT = Path(__file__).resolve().parents[1]

FLOWSHEET = (
    PROJECT_ROOT
    / "dwsim"
    / "BT_Distillation_Nominal_Converged.dwxml"
)


# ============================================================================
# DWSIM LOCATION
# ============================================================================

DWSIM_DIR = os.environ.get("DWSIM_DIR")

if not DWSIM_DIR:
    raise RuntimeError(
        "DWSIM_DIR is not set."
    )

DWSIM_DIR = Path(DWSIM_DIR).resolve()

if not DWSIM_DIR.is_dir():
    raise RuntimeError(
        f"DWSIM_DIR does not exist:\n{DWSIM_DIR}"
    )

if str(DWSIM_DIR) not in os.environ.get("PATH", ""):
    os.environ["PATH"] = (
        str(DWSIM_DIR)
        + os.pathsep
        + os.environ.get("PATH", "")
    )

if str(DWSIM_DIR) not in sys.path:
    sys.path.insert(
        0,
        str(DWSIM_DIR),
    )


# ============================================================================
# DWSIM
# ============================================================================

clr.AddReference("DWSIM.Automation")

from DWSIM.Automation import Automation3


# ============================================================================
# REFLECTION HELPERS
# ============================================================================

def get_property(obj, name):

    prop = obj.GetType().GetProperty(name)

    if prop is None:
        raise RuntimeError(
            f"Property '{name}' not found on "
            f"{obj.GetType().FullName}"
        )

    return prop.GetValue(
        obj,
        None,
    )


def invoke_method(obj, name, *args):

    methods = [
        method
        for method in obj.GetType().GetMethods()
        if method.Name == name
        and len(method.GetParameters()) == len(args)
    ]

    if not methods:
        raise RuntimeError(
            f"Method '{name}' with "
            f"{len(args)} argument(s) was not found on "
            f"{obj.GetType().FullName}"
        )

    for method in methods:

        parameters = method.GetParameters()

        compatible = True

        for parameter, argument in zip(
            parameters,
            args,
        ):

            if argument is None:
                continue

            expected = parameter.ParameterType
            actual = argument.GetType()

            if not expected.IsAssignableFrom(actual):
                compatible = False
                break

        if compatible:

            return method.Invoke(
                obj,
                Array[Object](list(args)),
            )

    raise RuntimeError(
        f"No compatible overload of '{name}' "
        f"was found on {obj.GetType().FullName}"
    )


# ============================================================================
# TEST
# ============================================================================

def main():

    print("=" * 70)
    print("DWSIM STAGE CONFIGURATION TEST")
    print("=" * 70)

    automation = Automation3()

    flowsheet = None

    try:

        flowsheet = automation.LoadFlowsheet(
            str(FLOWSHEET)
        )

        column = (
            flowsheet.GetFlowsheetSimulationObject(
                "Column"
            )
        )

        feed = (
            flowsheet.GetFlowsheetSimulationObject(
                "Feed"
            )
        )

        print()
        print("Runtime column type:")
        print(
            column.GetType().FullName
        )

        print()
        print("Runtime feed type:")
        print(
            feed.GetType().FullName
        )

        # --------------------------------------------------------------------
        # INITIAL STATE
        # --------------------------------------------------------------------

        print()
        print("Initial state")
        print("-" * 70)

        initial_stages = int(
            get_property(
                column,
                "NumberOfStages",
            )
        )

        initial_feed_stage = int(
            invoke_method(
                column,
                "GetStreamFeedStageIndex",
                feed,
            )
        )

        print(
            "Stages     :",
            initial_stages,
        )

        print(
            "Feed stage :",
            initial_feed_stage,
        )

        # --------------------------------------------------------------------
        # CHANGE STAGE COUNT
        # --------------------------------------------------------------------

        print()
        print("Applying C04 stage configuration")
        print("-" * 70)

        invoke_method(
            column,
            "SetNumberOfStages",
            Int32(24),
        )

        stages_after_change = int(
            get_property(
                column,
                "NumberOfStages",
            )
        )

        print(
            "Stages after SetNumberOfStages(24):",
            stages_after_change,
        )

        # --------------------------------------------------------------------
        # CHECK EXISTING FEED CONNECTION
        # --------------------------------------------------------------------

        print()
        print("Checking feed connection")
        print("-" * 70)

        stage_before_feed_change = int(
            invoke_method(
                column,
                "GetStreamFeedStageIndex",
                feed,
            )
        )

        print(
            "Feed stage after stage-count change:",
            stage_before_feed_change,
        )

        # --------------------------------------------------------------------
        # USE VERIFIED MaterialStream + Int32 OVERLOAD
        # --------------------------------------------------------------------

        print()
        print(
            "Applying feed stage using "
            "MaterialStream + Int32 overload"
        )
        print("-" * 70)

        invoke_method(
            column,
            "SetStreamFeedStage",
            feed,
            Int32(12),
        )

        final_feed_stage = int(
            invoke_method(
                column,
                "GetStreamFeedStageIndex",
                feed,
            )
        )

        print(
            "Feed stage after change:",
            final_feed_stage,
        )

        # --------------------------------------------------------------------
        # ASSERTIONS
        # --------------------------------------------------------------------

        if stages_after_change != 24:
            raise RuntimeError(
                "Stage count change failed: "
                f"expected 24, got {stages_after_change}"
            )

        if final_feed_stage != 12:
            raise RuntimeError(
                "Feed stage change failed: "
                f"expected 12, got {final_feed_stage}"
            )

        print()
        print("=" * 70)
        print("STAGE CONFIGURATION TEST PASSED")
        print("=" * 70)

        print()
        print("Verified:")
        print("  SetNumberOfStages(24)       -> 24")
        print("  Feed MaterialStream exists  -> yes")
        print("  SetStreamFeedStage(Feed,12) -> 12")

        print()
        print("No DWSIM calculation was performed.")
        print("No flowsheet values were saved.")

    finally:

        try:
            automation.ReleaseResources()
        except Exception:
            pass


if __name__ == "__main__":
    main()