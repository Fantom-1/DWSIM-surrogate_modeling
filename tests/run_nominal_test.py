"""Run one automated nominal DWSIM case.

This is the gate before pilot execution.
"""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from automation.dwsim_runner import run_case

# Nominal screening point. Feed flow is deliberately read from the approved
# flowsheet configuration rather than invented here; set it after the base
# case is confirmed on the Windows machine.
#
# The uploaded base-case XML currently contains a fixed 100 kmol/h feed.
# We deliberately preserve that base-case feed flow rather than treating it
# as an ML variable. The bottoms specification is explicitly overridden to
# the project's nominal B = 40 kmol/h.
case = {
    "feed_temperature_C": 80.0,
    "feed_pressure_bar": 1.0,
    "feed_benzene_fraction": 0.50,
    "num_stages": 20,
    "feed_stage": 10,
    "reflux_ratio": 2.0,
    "bottoms_rate_kmol_h": 40.0,
}

result = run_case(case)
print(json.dumps(result, indent=2, default=str))

out = Path("data/raw/nominal_automation_test.json")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({**case, **result}, indent=2, default=str), encoding="utf-8")
print(f"\nSaved: {out}")
