"""
Controlled DWSIM write-layer validation.

Test:
    Nominal B = 40 kmol/h
        ->
    Change B to 39 kmol/h
        ->
    Calculate
        ->
    Verify B ~= 39 kmol/h
        ->
    Restore B = 40 kmol/h
        ->
    Calculate
        ->
    Verify nominal state recovered

IMPORTANT
---------
This script NEVER saves the flowsheet.

The original nominal .dwxml file is therefore protected.
"""

import sys
from pathlib import Path


# ================================================================
# Project paths
# ================================================================

PROJECT_ROOT = Path(
    __file__
).resolve().parents[1]

AUTOMATION_DIR = (
    PROJECT_ROOT / "automation"
)

FLOWSHEET_PATH = (
    PROJECT_ROOT
    / "dwsim"
    / "BT_Distillation_Nominal_Converged.dwxml"
)

if str(AUTOMATION_DIR) not in sys.path:
    sys.path.insert(
        0,
        str(AUTOMATION_DIR)
    )


from dwsim_adapter import DWSIMAdapter


# ================================================================
# Constants
# ================================================================

NOMINAL_BOTTOMS_KMOL_H = 40.0
TEST_BOTTOMS_KMOL_H = 39.0

FEED_KMOL_H = 100.0

FLOW_TOLERANCE = 1e-6


# ================================================================
# Helpers
# ================================================================

def get_stream_flow(
    adapter,
    tag,
):
    state = (
        adapter.read_material_stream_state(
            tag
        )
    )

    return (
        state["converted"]
        ["molar_flow_kmol_h"]
    )


def assert_close(
    actual,
    expected,
    tolerance,
    label,
):

    error = abs(
        actual - expected
    )

    print(
        f"{label:<35}"
        f"actual={actual:.12f}  "
        f"expected={expected:.12f}  "
        f"error={error:.3e}"
    )

    if error > tolerance:

        raise RuntimeError(
            f"{label} failed: "
            f"actual={actual}, "
            f"expected={expected}, "
            f"error={error}"
        )


# ================================================================
# Main
# ================================================================

def main():

    print("=" * 70)
    print("DWSIM CONTROLLED WRITE TEST")
    print("=" * 70)

    print()
    print(
        f"Project root : {PROJECT_ROOT}"
    )

    print(
        f"Flowsheet    : {FLOWSHEET_PATH}"
    )

    adapter = DWSIMAdapter()

    try:

        # ============================================================
        # Load
        # ============================================================

        print()
        print("-" * 70)
        print("1. LOAD NOMINAL FLOWSHEET")
        print("-" * 70)

        adapter.load_flowsheet(
            FLOWSHEET_PATH
        )

        print(
            "Flowsheet loaded successfully."
        )

        # ============================================================
        # Capture nominal state
        # ============================================================

        print()
        print("-" * 70)
        print("2. VERIFY INITIAL NOMINAL STATE")
        print("-" * 70)

        initial_feed = get_stream_flow(
            adapter,
            "Feed"
        )

        initial_distillate = get_stream_flow(
            adapter,
            "3"
        )

        initial_bottoms = get_stream_flow(
            adapter,
            "4"
        )

        print(
            f"Feed       : "
            f"{initial_feed:.12f} kmol/h"
        )

        print(
            f"Distillate : "
            f"{initial_distillate:.12f} kmol/h"
        )

        print(
            f"Bottoms    : "
            f"{initial_bottoms:.12f} kmol/h"
        )

        assert_close(
            initial_feed,
            FEED_KMOL_H,
            FLOW_TOLERANCE,
            "Initial feed flow"
        )

        assert_close(
            initial_bottoms,
            NOMINAL_BOTTOMS_KMOL_H,
            FLOW_TOLERANCE,
            "Initial bottoms flow"
        )

        assert_close(
            initial_distillate
            + initial_bottoms,
            FEED_KMOL_H,
            FLOW_TOLERANCE,
            "Initial material balance"
        )

        # ============================================================
        # Modify B = 39
        # ============================================================

        print()
        print("-" * 70)
        print("3. APPLY CONTROLLED CHANGE: B = 39 kmol/h")
        print("-" * 70)

        adapter.set_bottoms_flow_kmol_h(
            TEST_BOTTOMS_KMOL_H
        )

        print(
            "Bottoms specification changed "
            "in memory only."
        )

        # ============================================================
        # Calculate
        # ============================================================

        print()
        print("-" * 70)
        print("4. CALCULATE MODIFIED CASE")
        print("-" * 70)

        solved = (
            adapter.calculate_flowsheet()
        )

        print(
            f"DWSIM Solved state : {solved}"
        )

        if not solved:

            raise RuntimeError(
                "DWSIM did not report a solved "
                "state after changing B to 39 kmol/h."
            )

        # ============================================================
        # Read modified outputs
        # ============================================================

        print()
        print("-" * 70)
        print("5. VERIFY MODIFIED CASE")
        print("-" * 70)

        modified_feed = get_stream_flow(
            adapter,
            "Feed"
        )

        modified_distillate = get_stream_flow(
            adapter,
            "3"
        )

        modified_bottoms = get_stream_flow(
            adapter,
            "4"
        )

        print(
            f"Feed       : "
            f"{modified_feed:.12f} kmol/h"
        )

        print(
            f"Distillate : "
            f"{modified_distillate:.12f} kmol/h"
        )

        print(
            f"Bottoms    : "
            f"{modified_bottoms:.12f} kmol/h"
        )

        assert_close(
            modified_feed,
            FEED_KMOL_H,
            FLOW_TOLERANCE,
            "Modified feed flow"
        )

        assert_close(
            modified_bottoms,
            TEST_BOTTOMS_KMOL_H,
            FLOW_TOLERANCE,
            "Modified bottoms flow"
        )

        assert_close(
            modified_distillate
            + modified_bottoms,
            FEED_KMOL_H,
            FLOW_TOLERANCE,
            "Modified material balance"
        )

        # ============================================================
        # Restore B = 40
        # ============================================================

        print()
        print("-" * 70)
        print("6. RESTORE NOMINAL B = 40 kmol/h")
        print("-" * 70)

        adapter.set_bottoms_flow_kmol_h(
            NOMINAL_BOTTOMS_KMOL_H
        )

        print(
            "Nominal bottoms specification "
            "restored in memory."
        )

        # ============================================================
        # Recalculate nominal
        # ============================================================

        print()
        print("-" * 70)
        print("7. RECALCULATE RESTORED NOMINAL CASE")
        print("-" * 70)

        solved = (
            adapter.calculate_flowsheet()
        )

        print(
            f"DWSIM Solved state : {solved}"
        )

        if not solved:

            raise RuntimeError(
                "DWSIM did not report a solved "
                "state after restoring B = 40 kmol/h."
            )

        # ============================================================
        # Verify restoration
        # ============================================================

        print()
        print("-" * 70)
        print("8. VERIFY NOMINAL RECOVERY")
        print("-" * 70)

        restored_feed = get_stream_flow(
            adapter,
            "Feed"
        )

        restored_distillate = get_stream_flow(
            adapter,
            "3"
        )

        restored_bottoms = get_stream_flow(
            adapter,
            "4"
        )

        print(
            f"Feed       : "
            f"{restored_feed:.12f} kmol/h"
        )

        print(
            f"Distillate : "
            f"{restored_distillate:.12f} kmol/h"
        )

        print(
            f"Bottoms    : "
            f"{restored_bottoms:.12f} kmol/h"
        )

        assert_close(
            restored_feed,
            FEED_KMOL_H,
            FLOW_TOLERANCE,
            "Restored feed flow"
        )

        assert_close(
            restored_bottoms,
            NOMINAL_BOTTOMS_KMOL_H,
            FLOW_TOLERANCE,
            "Restored bottoms flow"
        )

        assert_close(
            restored_distillate,
            initial_distillate,
            FLOW_TOLERANCE,
            "Restored distillate flow"
        )

        assert_close(
            restored_distillate
            + restored_bottoms,
            FEED_KMOL_H,
            FLOW_TOLERANCE,
            "Restored material balance"
        )

        # ============================================================
        # Success
        # ============================================================

        print()
        print("=" * 70)
        print("CONTROLLED WRITE TEST PASSED")
        print("=" * 70)

        print()
        print(
            "Verified:"
        )

        print(
            "  B = 40 -> 39 kmol/h"
        )

        print(
            "  DWSIM recalculated successfully"
        )

        print(
            "  B responded to the requested change"
        )

        print(
            "  Material balance remained valid"
        )

        print(
            "  B = 40 kmol/h was restored"
        )

        print(
            "  Nominal distillate was recovered"
        )

        print()
        print(
            "The original flowsheet file was NOT saved."
        )

    finally:

        adapter.release()


if __name__ == "__main__":
    main()