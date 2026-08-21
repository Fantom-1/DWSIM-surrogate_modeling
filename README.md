# DWSIM ML Surrogate Modeling

Reproducible dataset-generation and ML-surrogate project for a binary benzene–toluene distillation column modeled in DWSIM.

## Current project objective

The immediate objective is **trustworthy DWSIM dataset generation**. ML training, EDA notebooks, final figures, and the report are later stages.

The project separates:

1. DOE generation
2. physical/discrete mapping
3. constraint validation
4. DWSIM execution
5. raw data extraction
6. simulation QC
7. development-data preparation
8. independent DWSIM validation

The guiding rule is:

> Capture important information during simulation generation; select ML features only after EDA and validation.

---

## 1. Problem definition

### Required ML inputs

1. Feed temperature
2. Feed pressure
3. Feed benzene mole fraction
4. Number of stages
5. Feed stage
6. Reflux ratio
7. Bottoms withdrawal rate

### Required targets

1. Distillate benzene purity, xD
2. Bottoms benzene purity, xB
3. Condenser duty, QC
4. Reboiler duty, QR

### Thermodynamics

- Binary system: Benzene + Toluene
- Thermodynamic package: Peng–Robinson
- DWSIM is the simulation source of truth.

---

## 2. Operating design

### Continuous ranges

| Variable | Range |
|---|---:|
| Feed temperature | 60–100 °C |
| Feed pressure | 0.8–1.2 bar |
| Feed benzene fraction | 0.40–0.60 |
| Reflux ratio | 1.50–2.50 |
| Bottoms withdrawal | 25–50 kmol/h |

### Nominal operating point

| Variable | Nominal |
|---|---:|
| Feed temperature | 80 °C |
| Feed pressure | 1.00 bar |
| Feed benzene fraction | 0.50 |
| Number of stages | 20 |
| Feed stage | 10 |
| Reflux ratio | 2.00 |
| Bottoms withdrawal | 40 kmol/h |

The approved base-case flowsheet currently stores a 30 kmol/h bottoms specification, but the screening-study nominal value is 40 kmol/h. The automation runner overrides the bottoms specification according to the DOE point.

Feed flow is not a required ML input and is not varied by the current DOE. The actual feed-stream flow is recorded for validation/provenance.

---

## 3. Sampling methodology

A Sobol low-discrepancy design is used.

The ML problem has seven required inputs, consisting of five continuous variables plus two structurally coupled discrete variables.

### Continuous Sobol coordinates

- Feed temperature
- Feed pressure
- Feed benzene fraction
- Reflux ratio
- Bottoms withdrawal

For normalized coordinate `u`:

`x = xmin + u * (xmax - xmin)`

### Discrete stage handling

**Number of stages is never treated as continuous and never blindly rounded.**

Valid configurations:

| ID | Total stages | Feed stage |
|---|---:|---:|
| C01 | 12 | 6 |
| C02 | 16 | 8 |
| C03 | 20 | 10 |
| C04 | 24 | 12 |
| C05 | 28 | 14 |

Feed stage is derived structurally:

`feed_stage = num_stages / 2`

The stage configuration is selected through a normalized discrete-design coordinate. It is not independently sampled from a second unrelated discrete variable.

### Binary composition

`feed_toluene_fraction = 1 - feed_benzene_fraction`

No separate Sobol dimension is used for toluene fraction.

---

## 4. Constraint validation

Every DOE point must pass validation before DWSIM is called.

Checks include:

- all continuous variables inside their approved ranges;
- valid stage configuration;
- feed stage matches total stages;
- feed stage is exactly 50% of total stages;
- benzene + toluene composition equals 1;
- unique run identifier;
- no duplicate DOE records.

Invalid candidate points are rejected/logged rather than silently corrected.

---

## 5. DOE manifest

The DOE manifest is created before DWSIM execution.

It preserves:

- run ID
- Sobol index
- normalized Sobol coordinates
- configuration ID
- mapped physical inputs
- constraint status
- constraint errors

This separates DOE/mapping problems from DWSIM execution problems.

The current pilot manifest is:

`data/manifests/pilot_doe_manifest.csv`

Planned pilot:

- 125 points
- 25 points per valid stage configuration

Planned development dataset:

- 500 points

Planned independent validation dataset:

- 125 points

The independent validation set is not used for training, preprocessing/statistical fitting, feature selection, hyperparameter tuning, or model selection.

---

## 6. DWSIM base-case automation

Approved flowsheet:

`dwsim/BT_Distillation_Nominal_Converged.dwxml`

Recorded DWSIM build:

`10.1.9707.26953`

Verified DWSIM graphic tags:

| Role | Tag |
|---|---|
| Feed | `Feed` |
| Column | `Column` |
| Condenser energy | `E1` |
| Reboiler energy | `E2` |
| Distillate | `3` |
| Bottoms | `4` |

The automation runner uses the DWSIM Automation API and loads a fresh flowsheet for each run.

### Execution sequence

1. Load fresh approved flowsheet.
2. Apply DOE inputs.
3. Set valid stage configuration.
4. Set feed stage.
5. Set reflux ratio.
6. Set bottoms specification.
7. Calculate DWSIM.
8. Check convergence/status.
9. Extract targets and candidate features.
10. Perform physical QC.
11. Write raw record and log.

A single nominal automated run must pass before the pilot is launched.

---

## 7. Data capture

### Required inputs

- `feed_temperature_C`
- `feed_pressure_bar`
- `feed_benzene_fraction`
- `num_stages`
- `feed_stage`
- `reflux_ratio`
- `bottoms_rate_kmol_h`

### Candidate raw features

Capture during generation when available:

- `feed_vapor_fraction`
- `feed_enthalpy_kJ_kmol`
- `feed_flow_kmol_h`
- `column_pressure_bar`
- top/bottom pressure if reliably available

These are candidates for later feature selection, not automatically final ML inputs.

### Validation fields

Capture:

- actual feed flow
- actual distillate flow
- actual bottoms flow
- component flows where available
- mass-balance diagnostics
- component-balance diagnostics
- energy-balance diagnostics
- convergence/status
- error message
- extraction status

### Targets

- `distillate_benzene_purity`
- `bottoms_benzene_purity`
- `condenser_duty_kW`
- `reboiler_duty_kW`

---

## 8. Stage-level data

Detailed stage profiles should be preserved separately from the primary ML table where practical.

Potential fields:

- run ID
- stage number
- stage temperature
- stage pressure
- vapor flow
- liquid flow
- vapor benzene fraction
- liquid benzene fraction
- benzene K-value
- toluene K-value

Do not expand the main ML table into dozens of stage-specific columns unless a later experiment justifies it.

---

## 9. Reproducibility

Record:

- project version
- dataset version
- timestamp
- DWSIM version
- flowsheet version/file
- thermodynamic package
- component list
- sampling method
- Sobol scrambling/seed
- normalized coordinates
- mapped physical inputs
- discrete configuration
- simulation status
- extraction status
- QC results

The central decision register is:

`PROJECT_DECISION_REGISTER.md`

It is the authoritative record of methodological decisions.

---

## 10. Environment setup

### Option A — Conda

Recommended for the project.

```bash
conda env create -f environment.yml
conda activate dwsim-ml-surrogate
```

### Option B — pip

```bash
python -m pip install -r requirements.txt
```

Use a 64-bit Python installation on Windows for the DWSIM automation environment.

DWSIM itself must be installed separately on the Windows machine.

Set the DWSIM `bin` directory before running automation:

PowerShell:

```powershell
$env:DWSIM_DIR="<your-local-DWSIM-installation-directory>"
```

Replace this with the actual installation path.

---

## 11. Current scripts

### Generate pilot DOE

```bash
python generate_pilot.py
```

This does **not** run DWSIM.

### Audit the DOE

```bash
python validation/dataset_qc.py
```

### Audit the approved flowsheet XML

```bash
python validation/audit_flowsheet_xml.py
```

### Run the nominal DWSIM automation test

On the Windows/DWSIM machine:

```powershell
python automation
un_nominal_test.py
```

Do not launch the 125-point pilot until the nominal automation test has been manually compared against the approved DWSIM nominal case.

---

## 12. Project directory

```text
DWSIM-ML-Surrogate/
├── dwsim/
│   └── BT_Distillation_Nominal_Converged.dwxml
├── config/
│   └── design_config.py
├── doe/
│   ├── sobol_generator.py
│   ├── mapper.py
│   └── constraints.py
├── automation/
│   ├── dwsim_runner.py
│   └── run_nominal_test.py
├── validation/
│   ├── dataset_qc.py
│   ├── audit_flowsheet_xml.py
│   └── simulation_qc.py
├── data/
│   ├── manifests/
│   ├── raw/
│   ├── clean/
│   ├── validation/
│   └── stage_profiles/
├── logs/
├── generate_pilot.py
├── generate_development.py
├── generate_validation.py
├── environment.yml
├── requirements.txt
├── requirements-doe.txt
├── PROJECT_DECISION_REGISTER.md
└── README.md
```

---

## 13. Experimental policy

The project follows:

`Raw capture → QC → EDA → baseline ML → feature experiments → final feature selection → final model → independent DWSIM validation`

Do not use the independent validation dataset to make any modeling decision.

Do not silently change a DOE value to make DWSIM converge. Failed runs are retained with their status and reason and handled explicitly during dataset QC.

---

## 14. Immediate milestone

Current stage:

**Nominal DWSIM automation test**

After it passes:

1. Run 125-point pilot.
2. Inspect convergence and extraction.
3. Verify physical balances and output distributions.
4. Freeze the generation pipeline.
5. Generate the 500-point development dataset.
6. Generate the 125-point independent validation dataset.
7. Only then move to EDA and ML.

---

## 15. Decision history

Important decisions are maintained in `PROJECT_DECISION_REGISTER.md`. Do not rely on README alone for the complete decision history; update the register whenever a methodological choice changes.
#   D W S I M - s u r r o g a t e _ m o d e l i n g  
 