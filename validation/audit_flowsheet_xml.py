"""Audit the approved DWSIM XML without executing DWSIM."""

from pathlib import Path
from lxml import etree
import json

FLOWSHEET = Path(__file__).resolve().parents[1] / "dwsim" / "BT_Distillation_Nominal_Converged.dwxml"

tree = etree.parse(str(FLOWSHEET))
objects = tree.xpath("//*[local-name()='SimulationObject']")

summary = {"flowsheet": str(FLOWSHEET), "objects": []}

for obj in objects:
    typ = obj.findtext("Type")
    name = obj.findtext("Name")
    summary["objects"].append({
        "type": typ,
        "name": name,
    })

print(json.dumps(summary, indent=2))

# Locate the graphic tags to confirm the automation tags used by the runner.
tags = [x.text for x in tree.xpath("//*[local-name()='GraphicObject']/*[local-name()='Tag']")]
print("\nGraphic tags:", tags)

# Extract the current reboiler specification from the column object.
col = next(o for o in objects if (o.findtext("Type") or "").endswith("DistillationColumn"))
specs = []
for s in col.xpath("./Specs/Spec"):
    specs.append({
        "id": s.get("ID"),
        "type": s.findtext("SType"),
        "value": s.findtext("SpecValue"),
        "units": s.findtext("SpecUnit"),
        "calculated_value": s.findtext("CalculatedValue"),
    })

print("\nColumn specifications:", json.dumps(specs, indent=2))
