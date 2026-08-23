# Dataset Generation — Current Workflow

## Phase 1: DOE only

Run:

```bash
python generate_pilot.py
```

This generates:

```text
data/manifests/pilot_doe_manifest.csv
```

and performs no DWSIM execution.

Then run:

```bash
python validation/dataset_qc.py
```

Inspect:

- row count
- exact five-way discrete balance
- continuous-variable min/max
- constraint validity
- Sobol coordinates
- mapped physical inputs

## Phase 2: DWSIM automation

Only after the DOE manifest passes inspection should the DWSIM runner be connected.

The runner must:

1. Load the approved base-case flowsheet.
2. Apply the mapped operating inputs.
3. Calculate DWSIM.
4. Detect convergence/status.
5. Extract required targets.
6. Extract approved raw candidate features.
7. Extract stream values needed for physical QC.
8. Save a raw record even when the run fails, with a clear status/reason.
9. Never silently modify the DOE point.

## Phase 3: Pilot

Execute the 125 approved pilot points.

Inspect convergence, extraction correctness, physical balances, target ranges, and coverage before production generation.

## Important

The discrete stage variables are coupled. Never independently sample or round total stages and feed stage.
