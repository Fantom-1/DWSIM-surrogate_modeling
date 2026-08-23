# DWSIM ML Surrogate Modeling

**Reproducible DWSIM + Machine Learning surrogate-modeling study**

This repository implements an end-to-end computational workflow for developing machine-learning surrogate models of a **benzene–toluene binary distillation column simulated in DWSIM**.

The repository is organized as a reproducible research project rather than as a collection of independent notebooks. It contains the DWSIM flowsheets, DOE generation logic, automation layer, raw simulation outputs, quality-control utilities, EDA, five model families, target-specific frozen models, independent validation, figures, results, and report-supporting artifacts.

A new researcher should be able to read this document from top to bottom, prepare the required software environment, reproduce the simulation pipeline, reproduce the ML workflow, load the frozen models, and understand exactly which artifacts belong to each stage of the study.

> **Important:** DWSIM itself is an external desktop application/runtime and is not installed by Conda or pip. The Python automation layer communicates with the installed DWSIM runtime through `pythonnet`/CLR.

---

## Table of Contents

1. [Project at a Glance](#1-project-at-a-glance)
2. [Scientific Problem](#2-scientific-problem)
3. [Final Study Design](#3-final-study-design)
4. [Repository Layout](#4-repository-layout)
5. [Software Requirements](#5-software-requirements)
6. [Conda Environment](#6-conda-environment)
7. [Python Dependencies](#7-python-dependencies)
8. [DWSIM Installation and `DWSIM_DIR`](#8-dwsim-installation-and-dwsim_dir)
9. [Windows/PowerShell Setup](#9-windowspowershell-setup)
10. [DWSIM Flowsheet Files](#10-dwsim-flowsheet-files)
11. [DOE Architecture](#11-doe-architecture)
12. [Dataset Generation](#12-dataset-generation)
13. [DWSIM Automation Architecture](#13-dwsim-automation-architecture)
14. [Quality Control](#14-quality-control)
15. [Dataset Organization](#15-dataset-organization)
16. [EDA Workflow](#16-eda-workflow)
17. [ML Modeling Workflow](#17-ml-modeling-workflow)
18. [Five Model Families](#18-five-model-families)
19. [Frozen Models](#19-frozen-models)
20. [Independent Validation](#20-independent-validation)
21. [Results and Figures](#21-results-and-figures)
22. [Tests and Diagnostics](#22-tests-and-diagnostics)
23. [Reproduction From Scratch](#23-reproduction-from-scratch)
24. [Using the Frozen Models](#24-using-the-frozen-models)
25. [Data Leakage and Experimental Controls](#25-data-leakage-and-experimental-controls)
26. [Reproducibility and Provenance Rules](#26-reproducibility-and-provenance-rules)
27. [Expected Validation Results](#27-expected-validation-results)
28. [Troubleshooting](#28-troubleshooting)
29. [Submission/Publication Package](#29-submissionpublication-package)
30. [Research Extension Guidelines](#30-research-extension-guidelines)
31. [Project Status](#31-project-status)

---

# 1. Project at a Glance

### Process

**Benzene–toluene binary distillation column**

### Simulation platform

**DWSIM**

### Thermodynamic model

**Peng–Robinson**

### ML task

Nonlinear regression from process operating/structural inputs to four DWSIM outputs.

### Inputs used by the frozen model interface

```text
input_feed_temperature_C
input_feed_pressure_bar
input_feed_benzene_fraction
input_reflux_ratio
input_bottoms_rate_kmol_h
input_num_stages
input_feed_stage
```

### Targets

```text
distillate_benzene_purity
bottoms_benzene_purity
condenser_duty_kW
reboiler_duty_kW
```

### Dataset

```text
Pilot       : 125
Development : 500
Validation  : 125
Total       : 750 DWSIM simulations
```

### Final frozen models

| Target | Frozen model |
|---|---|
| Distillate benzene purity | GPR |
| Bottoms benzene purity | GPR |
| Condenser duty | GPR |
| Reboiler duty | XGBoost |

---

# 2. Scientific Problem

The purpose of the study is to replace repeated computationally expensive DWSIM calculations with ML surrogates that approximate the behavior of the validated DWSIM distillation model over a defined operating domain.

For a given process input vector

```text
x =
[T_feed,
 P_feed,
 x_Bz,
 R,
 B_target,
 N,
 NF]
```

the surrogate predicts

```text
y =
[distillate purity,
 bottoms purity,
 condenser duty,
 reboiler duty].
```

The surrogate is intended for interpolation within the validated simulation domain. It is **not automatically an extrapolator** outside the study domain.

The work follows a strict separation between:

```text
DWSIM simulation
      ↓
dataset generation
      ↓
quality control
      ↓
EDA
      ↓
model development
      ↓
model selection
      ↓
model freeze
      ↓
independent validation
```

The validation dataset is never allowed to influence model development.

---

# 3. Final Study Design

## 3.1 Continuous variables

| Variable | Range | Unit |
|---|---:|---|
| Feed temperature | 60–100 | °C |
| Feed pressure | 0.8–1.2 | bar |
| Feed benzene fraction | 0.40–0.60 | mole fraction |
| Reflux ratio | 1.50–2.50 | dimensionless |
| Bottoms-rate target | 25–50 | kmol/h |

Feed flow is fixed at:

```text
100 kmol/h
```

The feed is binary:

```text
x_benzene + x_toluene = 1
```

## 3.2 Discrete structural configurations

The final feasible configuration space is:

| Configuration | N: total stages | NF: feed stage |
|---|---:|---:|
| C01 | 10 | 5 |
| C02 | 12 | 6 |
| C03 | 14 | 7 |
| C04 | 16 | 8 |
| C05 | 18 | 9 |
| C06 | 20 | 10 |

`N` is **not** sampled as an arbitrary continuous variable and rounded afterwards.

`NF` is structurally coupled to `N`.

The validated relationship is:

```text
NF = N / 2
```

## 3.3 Why only six configurations?

The stage range was experimentally investigated in DWSIM. Larger structures, including 22- and 24-stage configurations, were not reliably convergent under the validated flowsheet/thermodynamic setup.

The project therefore defines C01–C06 as the final feasible structural domain rather than silently generating failed DOE cases.

This is a modeling-domain decision based on DWSIM numerical feasibility, not an arbitrary ML restriction.

---

# 4. Repository Layout

The current project follows this structure:

```text
DWSIM-ML-Surrogate/
│
├── .vscode/
│   └── settings.json
│
├── automation/
│   ├── dwsim_adapter.py
│   ├── dwsim_extractor.py
│   ├── dwsim_runner.py
│   ├── input_schema.py
│   └── __init__.py
│
├── config/
│   ├── design_config.py
│   └── __init__.py
│
├── data/
│   ├── clean/
│   │   └── ml_ready/
│   ├── manifests/
│   ├── raw/
│   └── validation/
│
├── doe/
│   ├── constraints.py
│   ├── mapper.py
│   ├── sobol_generator.py
│   └── __init__.py
│
├── dwsim/
│   ├── BT_Distillation_C01_Converged.dwxmz
│   ├── BT_Distillation_C02_Converged.dwxmz
│   ├── BT_Distillation_C03_Converged.dwxmz
│   ├── BT_Distillation_C04_Converged.dwxmz
│   ├── BT_Distillation_C05_Converged.dwxmz
│   ├── BT_Distillation_C06_Converged.dwxmz
│   └── backup/reference flowsheets
│
├── EDA/
│   ├── notebooks/
│   ├── figures/
│   ├── scripts/
│   ├── data/
│   └── EDA_REPORT.md
│
├── figures/
│   └── final_evaluation/
│
├── logs/
│
├── modelling/
│   ├── notebooks/
│   ├── figures/
│   ├── results/
│   └── modles/
│
├── models/
│   ├── development/
│   │   ├── ridge_target_specific/
│   │   ├── random_forest_target_specific/
│   │   ├── xgboost_target_specific/
│   │   ├── rbf_svr_target_specific/
│   │   └── gpr_target_specific/
│   └── frozen/
│
├── reports/
│
├── results/
│   ├── final_evaluation/
│   └── validation/
│
├── tests/
│
├── tools/
│
├── validation/
│
├── environment.yml
├── requirements.txt
├── requirements-doe.txt
├── generate_pilot.py
├── generate_development.py
├── generate_validation.py
├── README_GENERATION.md
└── Task-3-DWSIM-ML-Surrogate-Modeling.docx.pdf
```

The repository tree used for the final workflow contains the folders and artifacts listed above. fileciteturn31file3

---

# 5. Software Requirements

## 5.1 Operating system

The validated workflow was developed on:

```text
Windows
PowerShell
```

The repository can potentially be adapted to another operating system, but DWSIM automation is environment-dependent and the validated execution environment was Windows.

## 5.2 Required software

Install:

1. **Anaconda or Miniconda**
2. **DWSIM**
3. **Python through the Conda environment**
4. **Git** if obtaining the repository through version control
5. **Jupyter / VS Code Jupyter support** for notebooks

DWSIM must be installed separately from the Python environment.

## 5.3 Recommended editor

The project was developed with VS Code and Jupyter notebooks.

A researcher may instead use:

- JupyterLab;
- Jupyter Notebook;
- VS Code;
- another IDE capable of running Python notebooks.

---

# 6. Conda Environment

The project environment is named:

```text
dwsim-ml-surrogate
```

This is the environment used during the validated development workflow.

## 6.1 Create the environment

From the repository root:

```powershell
conda env create -f environment.yml
```

If the environment already exists:

```powershell
conda env update -f environment.yml --prune
```

Activate it:

```powershell
conda activate dwsim-ml-surrogate
```

Verify:

```powershell
conda env list
```

The active environment should be marked with `*`.

## 6.2 Confirm the environment

```powershell
python --version
where python
```

The Python executable should resolve to the `dwsim-ml-surrogate` environment.

For example:

```text
...\anaconda3\envs\dwsim-ml-surrogate\python.exe
```

Do not run the DWSIM automation scripts from a different Python environment unless that environment has been deliberately reconstructed with the same dependencies.

---

# 7. Python Dependencies

The repository separates general and DOE-specific requirements.

## 7.1 General requirements

```text
requirements.txt
```

Install after activating Conda:

```powershell
python -m pip install -r requirements.txt
```

## 7.2 DOE requirements

```text
requirements-doe.txt
```

Install:

```powershell
python -m pip install -r requirements-doe.txt
```

## 7.3 Important automation dependency

The DWSIM runner uses `pythonnet` to access the .NET/CLR-based DWSIM automation API.

If missing:

```powershell
python -m pip install pythonnet
```

The runner itself explicitly checks for `pythonnet`. fileciteturn31file5

## 7.4 Verify core libraries

```powershell
python -c "import numpy, pandas, scipy, sklearn; print('Core scientific/ML stack OK')"
```

Verify pythonnet:

```powershell
python -c "import clr; print('pythonnet OK')"
```

The exact package versions should be taken from:

```text
environment.yml
requirements.txt
requirements-doe.txt
```

rather than guessed from this README.

---

# 8. DWSIM Installation and `DWSIM_DIR`

This is one of the most important setup requirements.

The Python automation layer does **not** locate DWSIM automatically from an arbitrary installation.

The production runner reads:

```text
DWSIM_DIR
```

from the operating-system environment.

The runner then expects:

```text
<DWSIM_DIR>\ThermoCS
```

to exist.

The implementation also adds both directories to the process `PATH`/Python path before loading:

```text
DWSIM.Automation
```

through CLR/pythonnet. fileciteturn31file5

## 8.1 Find the DWSIM installation directory

Locate the directory containing the DWSIM installation.

The value of `DWSIM_DIR` must point to the **actual DWSIM installation directory used by the automation runtime**, not to a placeholder.

Do not copy this example literally:

```text
C:\Path\To\Your\DWSIM\bin
```

Use the real path on the machine running the experiment.

## 8.2 Set `DWSIM_DIR` for the current PowerShell session

Example:

```powershell
$env:DWSIM_DIR = "C:\Actual\Path\To\DWSIM"
```

Verify:

```powershell
$env:DWSIM_DIR
```

Then verify the expected directory:

```powershell
Test-Path "$env:DWSIM_DIR\ThermoCS"
```

It must return:

```text
True
```

## 8.3 Persist `DWSIM_DIR`

For a persistent Windows user-level environment variable:

```powershell
[Environment]::SetEnvironmentVariable(
    "DWSIM_DIR",
    "C:\Actual\Path\To\DWSIM",
    "User"
)
```

Close and reopen PowerShell/VS Code after setting a persistent environment variable.

Then verify:

```powershell
$env:DWSIM_DIR
Test-Path "$env:DWSIM_DIR\ThermoCS"
```

## 8.4 Why this variable matters

The automation layer requires DWSIM to:

- load the DWSIM automation assembly;
- access the DWSIM thermodynamics runtime;
- open the project flowsheet;
- apply simulation inputs;
- execute the flowsheet;
- extract outputs.

A missing or incorrect `DWSIM_DIR` should be treated as an environment configuration error, not as a Python code error.

---

# 9. Windows/PowerShell Setup

Open PowerShell and navigate to the repository:

```powershell
cd C:\Path\To\DWSIM-ML-Surrogate
```

Activate the environment:

```powershell
conda activate dwsim-ml-surrogate
```

Set DWSIM:

```powershell
$env:DWSIM_DIR = "C:\Actual\Path\To\DWSIM"
```

Verify:

```powershell
python --version
$env:DWSIM_DIR
Test-Path "$env:DWSIM_DIR\ThermoCS"
```

The normal prompt should resemble:

```text
(dwsim-ml-surrogate) PS C:\...\DWSIM-ML-Surrogate>
```

This project was actually executed from a Windows PowerShell prompt with the `dwsim-ml-surrogate` environment active. fileciteturn31file0

---

# 10. DWSIM Flowsheet Files

The `dwsim/` directory contains the structural DWSIM templates.

The six production templates are:

```text
BT_Distillation_C01_Converged.dwxmz
BT_Distillation_C02_Converged.dwxmz
BT_Distillation_C03_Converged.dwxmz
BT_Distillation_C04_Converged.dwxmz
BT_Distillation_C05_Converged.dwxmz
BT_Distillation_C06_Converged.dwxmz
```

They correspond to:

```text
C01 → N=10, NF=5
C02 → N=12, NF=6
C03 → N=14, NF=7
C04 → N=16, NF=8
C05 → N=18, NF=9
C06 → N=20, NF=10
```

Backup flowsheets are retained for provenance.

The nominal/reference flowsheet is also retained.

## Critical rule

The production runner uses **saved structural templates**.

It does not dynamically change the number of stages or feed stage during execution.

The runner documentation explicitly states:

> One DOE row → one fresh DWSIM flowsheet → one calculation → one result.

and that structural configurations are represented by saved templates. fileciteturn31file5

This prevents accidental structural mutation during a large DOE campaign.

---

# 11. DOE Architecture

The DOE layer is:

```text
doe/
├── sobol_generator.py
├── mapper.py
├── constraints.py
└── __init__.py
```

## `sobol_generator.py`

Generates the normalized Sobol candidate/design space.

## `mapper.py`

Maps normalized Sobol coordinates into the physical operating domain.

This includes explicit mapping of the discrete structural variable.

## `constraints.py`

Defines feasibility rules.

Examples:

```text
x_benzene + x_toluene = 1
NF = N / 2
N ∈ {10,12,14,16,18,20}
```

## Why this architecture matters

A discrete process structure should not be generated as:

```text
N = continuous_value
N = round(N)
```

Instead:

```text
u_stage
   ↓
explicit discrete mapping
   ↓
C01/C02/C03/C04/C05/C06
   ↓
known N and NF pair
```

This keeps the structural variable valid by construction.

---

# 12. Dataset Generation

There are three top-level entry points:

```text
generate_pilot.py
generate_development.py
generate_validation.py
```

The production execution utilities are:

```text
tools/run_pilot_doe.py
tools/run_development_doe.py
tools/run_validation_doe.py
```

---

## 12.1 Pilot

Generate:

```powershell
python -u .\generate_pilot.py
```

Execute:

```powershell
python -u .\tools\run_pilot_doe.py
```

Expected completed campaign:

```text
125 rows
125 converged
0 failed
```

Outputs:

```text
data/manifests/pilot_doe_manifest.csv
data/raw/pilot_doe_results.csv
```

---

## 12.2 Development

Generate:

```powershell
python -u .\generate_development.py
```

Execute:

```powershell
python -u .\tools\run_development_doe.py
```

Expected completed campaign:

```text
500 rows
500 converged
0 failed
```

Outputs:

```text
data/manifests/development_doe_manifest.csv
data/raw/development_doe_results.csv
```

This is the dataset used for:

- EDA;
- preprocessing;
- feature engineering;
- model training;
- hyperparameter tuning;
- cross-validation;
- model comparison;
- model selection.

---

## 12.3 Independent validation

The validation experiment contains:

```text
125 DOE points
```

The frozen manifest is:

```text
data/manifests/validation_doe_manifest.csv
data/manifests/validation_doe_manifest.json
```

Execute the frozen validation DOE:

```powershell
python -u .\tools\run_validation_doe.py
```

The completed campaign produced:

```text
125 manifest rows
125 result rows
125 converged
0 failed
```

The validation manifest must not be regenerated merely to reproduce a notebook.

If the frozen validation DOE is changed, it becomes a new experiment.

---

# 13. DWSIM Automation Architecture

## `automation/dwsim_adapter.py`

Low-level DWSIM integration.

It isolates DWSIM-specific implementation details.

## `automation/dwsim_runner.py`

Production simulation runner.

Responsibilities include:

1. read a DOE case;
2. identify the structural configuration;
3. select the corresponding DWSIM template;
4. load a fresh flowsheet;
5. apply process inputs;
6. execute the simulation;
7. extract outputs;
8. record convergence/errors;
9. write the result.

The runner uses explicit CLR types for DWSIM method calls, including:

```text
System.Double
System.Int32
System.Double[]
System.String
System.Boolean
```

This is required because DWSIM's .NET API is not equivalent to passing arbitrary Python primitives.

## `automation/dwsim_extractor.py`

Extracts simulation results from the DWSIM flowsheet.

## `automation/input_schema.py`

Defines the structured input representation passed through the automation pipeline.

---

# 14. Quality Control

Quality control is implemented under:

```text
validation/
├── dataset_qc.py
├── simulation_qc.py
└── audit_flowsheet_xml.py
```

## Simulation-level QC

Checks include:

- convergence;
- flowsheet errors;
- automation exceptions;
- finite numerical outputs;
- configuration integrity;
- material balance;
- composition consistency;
- expected process outputs.

## Dataset-level QC

Checks include:

- duplicate rows;
- invalid records;
- expected sample count;
- configuration allocation;
- feature ranges;
- structural constraints;
- composition closure;
- development/validation overlap.

For the frozen validation dataset, the completed checks established:

```text
Validation duplicates       : 0
Development duplicates      : 0
Development-validation overlap: 0
Constraint failures         : 0
Composition max error       : 1.11e-16
N/NF valid                  : True
```

---

# 15. Dataset Organization

## `data/raw/`

Raw DWSIM outputs:

```text
pilot_doe_results.csv
development_doe_results.csv
validation_doe_results.csv
```

These are provenance artifacts.

Do not manually edit them.

## `data/manifests/`

DOE specifications and metadata:

```text
pilot_doe_manifest.csv
development_doe_manifest.csv
validation_doe_manifest.csv
validation_doe_manifest.json
```

## `data/clean/ml_ready/`

Processed development artifacts:

```text
development_clean.csv
X_development_baseline.csv
X_development_engineered.csv
y_development.csv
ml_artifact_manifest.json
```

The clean/ML-ready layer is generated from the development data and is what the modeling workflow consumes.

---

# 16. EDA Workflow

EDA is performed exclusively on the development dataset.

Run the notebooks in this order:

```text
EDA/notebooks/

01_Data_Audit_and_Provenance.ipynb
02_Univariate_Distribution_and_Range_Analysis.ipynb
03_DOE_Coverage_and_Heatmaps.ipynb
04_Input_Output_Relationships_and_Nonlinearity.ipynb
05_Interaction_Analysis_and_Configuration_Effects.ipynb
06_Physics_Consistency_Outliers_and_Regimes.ipynb
07_Feature_Engineering_and_ML_Readiness.ipynb
08_EDA_Synthesis_and_Modeling_Decisions.ipynb
09_Generate_Clean_and_ML_Ready_Artifacts.ipynb
```

The intended flow is:

```text
raw development data
        ↓
data audit
        ↓
univariate analysis
        ↓
DOE coverage
        ↓
input/output relationships
        ↓
interaction/configuration analysis
        ↓
physics/outlier/regime analysis
        ↓
feature engineering
        ↓
EDA synthesis
        ↓
ML-ready artifacts
```

The EDA directory also contains report-quality figures and:

```text
EDA/EDA_REPORT.md
```

---

# 17. ML Modeling Workflow

Model development is performed against the development dataset.

The notebook sequence is:

```text
modelling/notebooks/

01_Model_Data_Loading_and_Protocol.ipynb
02_Preprocessing_Feature_and_Target_Analysis.ipynb
03_Ridge_Target_Specific.ipynb
04_Random_Forest_Target_Specific.ipynb
05_XGBoost_Target_Specific.ipynb
06_RBF_SVR_Target_Specific.ipynb
07_GPR_Target_Specific.ipynb
08_Final_Model_Selection_and_Evaluation.ipynb
09_Independent_Validation_DOE.ipynb
```

## Development sequence

```text
01
 ↓
02
 ↓
03 ── Ridge
04 ── Random Forest
05 ── XGBoost
06 ── RBF-SVR
07 ── GPR
 ↓
08 ── model comparison + freeze
 ↓
09 ── independent validation
```

The validation notebook is intentionally last.

---

# 18. Five Model Families

The study compares:

1. Ridge regression
2. Random Forest
3. XGBoost
4. RBF-SVR
5. Gaussian Process Regression

Each is implemented target-specifically.

This allows different outputs to use different inductive biases.

The final model need not be the same algorithm for every target.

Development evaluation uses cross-validation/OOF predictions, with accuracy and robustness considered together.

---

# 19. Frozen Models

Final models are stored in:

```text
models/frozen/
```

Current final artifacts:

```text
GPR_bottoms_benzene_purity.joblib
GPR_condenser_duty_kW.joblib
GPR_distillate_benzene_purity.joblib
XGB_reboiler_duty_kW.joblib
```

These are the authoritative final models.

The development model directories retain the candidate models from all five families.

## Frozen-model rule

Do not modify the `.joblib` files after freezing.

If a model is changed:

```text
new experiment
→ new model artifact
→ new manifest/version
```

rather than silently replacing the old frozen artifact.

---

# 20. Independent Validation

Independent validation is deliberately separated from development.

The correct order is:

```text
Development dataset
      ↓
EDA
      ↓
preprocessing decisions
      ↓
model training
      ↓
CV/OOF
      ↓
hyperparameter tuning
      ↓
model comparison
      ↓
final model selection
      ↓
freeze
      ↓
independent validation DOE
      ↓
DWSIM execution
      ↓
validation metrics
```

The validation set must not influence:

- feature selection;
- preprocessing decisions;
- hyperparameter tuning;
- model selection;
- threshold selection;
- ensemble weighting.

The final frozen validation manifest records:

```text
dataset                 = independent_validation
status                  = FROZEN
n_points                = 125
sobol_seed              = 20260818
sobol_dimensions       = 6
candidate_pool_size     = 512
development_overlap     = 0
validation_duplicates   = 0
constraint_failures     = 0
dwsim_executed          = true
used_for_model_training = false
used_for_tuning         = false
used_for_model_selection= false
```

The manifest SHA-256 is recorded in:

```text
data/manifests/validation_doe_manifest.json
```

---

# 21. Results and Figures

## `results/final_evaluation/`

Important files include:

```text
five_model_comparison_long.csv
five_model_r2_comparison.csv
five_model_rmse_comparison.csv
five_model_rankings.csv
final_target_wise_selection.csv
primary_second_best_candidates.csv
FINAL_MODEL_FREEZE_RECORD.csv
FINAL_MODEL_MANIFEST.json
final_feature_importance.csv
residual_summary.csv
configuration_robustness_summary.csv
boundary_robustness.csv
physics_dwsim_reference.csv
physics_surrogate_predictions.csv
physics_relationship_comparison.csv
```

## `results/validation/`

```text
independent_validation_metrics.csv
independent_validation_predictions.csv
validation_configuration_metrics.csv
figures/
```

## Final evaluation figures

`figures/final_evaluation/` contains:

```text
predicted_vs_actual_*.png
residual_distribution_*.png
residual_vs_prediction_*.png
permutation_importance_*.png
```

## Validation figures

`results/validation/figures/` contains:

```text
validation_R2.png
validation_MAE.png
validation_RMSE.png
validation_NRMSE_range.png

validation_parity_*.png
validation_residuals_*.png
validation_configuration_R2_*.png
```

These are the preferred figures for the final report.

---

# 22. Tests and Diagnostics

## `tests/`

Contains infrastructure and DWSIM integration tests such as:

```text
dwsim_adapter_test.py
read_nominal_state.py
run_nominal_test.py
test_load_flowsheet.py
test_write_bottoms.py
```

Use these when:

- changing DWSIM;
- moving the project to another machine;
- changing the automation layer;
- replacing flowsheet files;
- debugging input setters.

## `tools/`

Contains reusable execution and diagnostic utilities.

Important production runners:

```text
run_pilot_doe.py
run_development_doe.py
run_validation_doe.py
```

Diagnostic utilities include tools for:

- inspecting column connections;
- inspecting column members;
- inspecting column specifications;
- inspecting input setters;
- inspecting runtime types;
- reading feed state;
- testing reflux;
- testing stage configurations;
- running a single simulation case.

Diagnostic scripts should not be confused with the primary reproducibility pipeline.

---

# 23. Reproduction From Scratch

This section is the canonical reproduction procedure.

## Step 1 — Obtain the repository

Using Git:

```powershell
git clone <repository-url>
cd DWSIM-ML-Surrogate
```

Or place the repository directory on the machine and open PowerShell at its root.

## Step 2 — Install Conda

Install either:

- Miniconda, or
- Anaconda.

Verify:

```powershell
conda --version
```

## Step 3 — Create the project environment

```powershell
conda env create -f environment.yml
conda activate dwsim-ml-surrogate
```

## Step 4 — Install pip requirements

```powershell
python -m pip install -r requirements.txt
python -m pip install -r requirements-doe.txt
```

## Step 5 — Install/configure DWSIM

Install DWSIM separately.

Set:

```powershell
$env:DWSIM_DIR = "C:\Actual\Path\To\DWSIM"
```

Verify:

```powershell
Test-Path "$env:DWSIM_DIR\ThermoCS"
```

## Step 6 — Verify Python and automation

```powershell
python --version
python -c "import numpy, pandas, scipy, sklearn; print('ML stack OK')"
python -c "import clr; print('pythonnet OK')"
```

## Step 7 — Verify flowsheet access

Run the appropriate nominal/load-flow tests under:

```text
tests/
tools/
```

Do not launch a 125- or 500-point DOE before a single DWSIM case has been confirmed.

## Step 8 — Reproduce pilot

```powershell
python -u .\generate_pilot.py
python -u .\tools\run_pilot_doe.py
```

Then run simulation/dataset QC.

## Step 9 — Reproduce development

```powershell
python -u .\generate_development.py
python -u .\tools\run_development_doe.py
```

Run QC.

## Step 10 — Reproduce EDA

Execute EDA notebooks 01–09 in order.

This generates the clean/ML-ready artifacts.

## Step 11 — Reproduce model development

Execute modelling notebooks:

```text
01 → 02 → 03 → 04 → 05 → 06 → 07 → 08
```

The development dataset is used for all model selection decisions.

## Step 12 — Freeze final models

Verify:

```text
models/frozen/
results/final_evaluation/
```

Do not use validation data during this stage.

## Step 13 — Generate/verify independent validation DOE

Use the controlled validation workflow.

Once the validation manifest is frozen, do not modify it.

## Step 14 — Execute validation

```powershell
python -u .\tools\run_validation_doe.py
```

Run validation QC.

## Step 15 — Evaluate frozen models

Run:

```text
modelling/notebooks/09_Independent_Validation_DOE.ipynb
```

The notebook should load frozen `.joblib` artifacts and validation results without retraining.

## Step 16 — Generate final figures and report

Use:

```text
results/validation/
figures/final_evaluation/
EDA/figures/
modelling/results/
reports/
```

to assemble the final report.

---

# 24. Using the Frozen Models

A frozen artifact can be loaded with `joblib`.

Example:

```python
from pathlib import Path
import joblib

PROJECT_ROOT = Path.cwd()

model_path = (
    PROJECT_ROOT
    / "models"
    / "frozen"
    / "GPR_distillate_benzene_purity.joblib"
)

model = joblib.load(model_path)
```

The expected frozen input interface is:

```text
input_feed_temperature_C
input_feed_pressure_bar
input_feed_benzene_fraction
input_reflux_ratio
input_bottoms_rate_kmol_h
input_num_stages
input_feed_stage
```

Example input:

```python
import pandas as pd

X = pd.DataFrame([{
    "input_feed_temperature_C": 80.0,
    "input_feed_pressure_bar": 1.0,
    "input_feed_benzene_fraction": 0.50,
    "input_reflux_ratio": 2.0,
    "input_bottoms_rate_kmol_h": 37.5,
    "input_num_stages": 16,
    "input_feed_stage": 8,
}])

prediction = model.predict(X)
print(prediction)
```

For a production application, validate that:

1. feature names match the artifact;
2. feature order is preserved;
3. units match the study definition;
4. `N/NF` is a valid structural pair;
5. inputs lie inside the studied domain.

Do not pass arbitrary extrapolation points and interpret the output as validated DWSIM behavior.

---

# 25. Data Leakage and Experimental Controls

The study uses three distinct datasets.

## Pilot

Purpose:

- simulation-pipeline verification;
- early dataset behavior;
- execution validation.

## Development

Purpose:

- EDA;
- feature engineering;
- training;
- tuning;
- cross-validation;
- model selection.

## Independent validation

Purpose:

- final generalization assessment.

The validation dataset is not a second training/test split.

It is an independently generated DWSIM experiment.

This distinction is critical for the scientific interpretation of the reported validation metrics.

---

# 26. Reproducibility and Provenance Rules

## Rule 1 — Never manually edit raw simulation outputs

If an output is wrong:

```text
diagnose simulation
→ correct execution path
→ rerun
```

Do not manually alter CSV values.

## Rule 2 — Never tune against validation

Any change prompted by validation performance invalidates the original independent validation claim.

## Rule 3 — Preserve manifests

Manifests define the experiment.

## Rule 4 — Preserve hashes

The validation manifest JSON records a SHA-256 checksum.

## Rule 5 — Keep structural variables discrete

Never replace:

```text
C01–C06
```

with arbitrary continuous `N`.

## Rule 6 — Preserve DWSIM templates

The structural `.dwxmz` files are part of the computational model.

## Rule 7 — Use project-relative paths

Avoid hard-coded machine-specific paths in project code.

## Rule 8 — Keep environment configuration external

DWSIM installation paths should be supplied through `DWSIM_DIR`.

## Rule 9 — Do not overwrite frozen artifacts

Version a new experiment/model instead.

## Rule 10 — Re-run notebooks from clean kernels

This reduces hidden-state errors.

---

# 27. Expected Validation Results

The completed independent validation experiment produced:

| Target | Model | MAE | RMSE | R² | NRMSE-range |
|---|---|---:|---:|---:|---:|
| Distillate benzene purity | GPR | 0.003653 | 0.006602 | 0.996686 | 0.014509 |
| Bottoms benzene purity | GPR | 0.004178 | 0.007338 | 0.956620 | 0.040616 |
| Condenser duty | GPR | 0.979050 kW | 1.643561 kW | 0.999962 | 0.001386 |
| Reboiler duty | XGBoost | 53.302682 kW | 82.252563 kW | 0.958034 | 0.043638 |

All four frozen models achieved:

```text
R² > 0.95
```

on the 125 independent validation cases.

The condenser-duty surrogate produced the strongest validation performance.

Reboiler duty was the most difficult target in absolute error terms, while still achieving strong normalized and R² performance.

---

# 28. Troubleshooting

## `ModuleNotFoundError: automation`

Run scripts from the project root:

```powershell
cd C:\Path\To\DWSIM-ML-Surrogate
```

The project automation scripts are designed around repository-relative paths/imports.

## `ModuleNotFoundError: config`

Same remedy:

```powershell
cd C:\Path\To\DWSIM-ML-Surrogate
```

Use the intended project environment.

## `DWSIM_DIR is not set`

Set:

```powershell
$env:DWSIM_DIR = "C:\Actual\Path\To\DWSIM"
```

Then verify:

```powershell
Test-Path "$env:DWSIM_DIR\ThermoCS"
```

## `ThermoCS directory does not exist`

The value of `DWSIM_DIR` is pointing to the wrong directory.

Locate the actual DWSIM installation directory and set the variable again.

## `pythonnet is required`

Install into the active environment:

```powershell
python -m pip install pythonnet
```

Then verify:

```powershell
python -c "import clr; print('pythonnet OK')"
```

## DWSIM automation assembly cannot be loaded

Check:

1. `DWSIM_DIR`;
2. `DWSIM_DIR\ThermoCS`;
3. DWSIM installation integrity;
4. Python architecture compatibility;
5. active Conda environment;
6. whether the DWSIM automation assemblies are present.

Do not immediately modify the runner. First verify the installation/runtime.

## Simulation does not converge

Do not silently discard the point.

Check:

```text
flowsheet
configuration
input ranges
DWSIM version
thermodynamics
material stream state
column specification
automation log
```

Then determine whether the case is genuinely outside the validated feasible domain or whether the automation path is defective.

## Notebook variable missing

Restart the kernel and run the notebook from the first cell.

Do not manually recreate hidden variables unless the notebook itself is being repaired.

---

# 29. Submission/Publication Package

The final submission should contain:

```text
FINAL_SUBMISSION_DWSIM_ML_SURROGATE/
│
├── Report.pdf
├── Results_Summary.pdf
├── README.md
│
├── Dataset/
│   ├── development_clean.csv
│   ├── validation_doe_results.csv
│   ├── validation_doe_manifest.csv
│   └── validation_doe_manifest.json
│
├── DWSIM/
│   └── *.dwxmz
│
├── Code/
│   ├── generation scripts
│   ├── DOE modules
│   ├── automation modules
│   ├── validation modules
│   └── modelling notebooks
│
├── Models/
│   └── frozen/*.joblib
│
└── Results/
    ├── final evaluation
    └── independent validation
```

The original assignment explicitly requires the final compressed submission to contain the report, dataset, DWSIM flowsheet, code, results summary and README with instructions for opening DWSIM, running code, training models and reproducing results. fileciteturn31file16

---

# 30. Research Extension Guidelines

Future work should not overwrite the current study.

Instead, create a new experiment/version if changing:

- operating ranges;
- thermodynamic model;
- flowsheet structure;
- feed flow;
- stage configurations;
- DOE seed;
- sample size;
- target definitions;
- feature representation;
- model family;
- validation protocol.

A new model should produce its own:

```text
model artifact
model manifest
evaluation results
validation results
figures
report/update
```

The current frozen artifacts should remain available for comparison.

---

# 31. Project Status

The completed workflow has reached the independent-validation stage.

```text
DWSIM model/structure                    COMPLETE
DOE architecture                         COMPLETE
Pilot DOE                                COMPLETE
Pilot DWSIM execution                    COMPLETE
Pilot QC                                 COMPLETE
Development DOE                          COMPLETE
Development DWSIM execution              COMPLETE
Development QC                           COMPLETE
Development ML-ready artifacts            COMPLETE
EDA                                       COMPLETE
Ridge                                     COMPLETE
Random Forest                             COMPLETE
XGBoost                                   COMPLETE
RBF-SVR                                   COMPLETE
GPR                                       COMPLETE
Five-model comparison                     COMPLETE
Target-specific model selection           COMPLETE
Primary/second-best candidate record       COMPLETE
Final model freeze                        COMPLETE
Independent validation DOE                COMPLETE
Validation DWSIM execution                COMPLETE
Validation QC                             COMPLETE
Independent model evaluation               COMPLETE
Final validation figures                   COMPLETE
Final report package                       IN PROGRESS
Submission packaging                       IN PROGRESS
```

The validation experiment is independent and contains 125 previously unseen DWSIM simulations. It was not used for model training, tuning or model selection.

---

# Appendix A — Core Commands

## Environment

```powershell
conda env create -f environment.yml
conda activate dwsim-ml-surrogate
python -m pip install -r requirements.txt
python -m pip install -r requirements-doe.txt
```

## DWSIM path

```powershell
$env:DWSIM_DIR = "C:\Actual\Path\To\DWSIM"
Test-Path "$env:DWSIM_DIR\ThermoCS"
```

## Pilot

```powershell
python -u .\generate_pilot.py
python -u .\tools\run_pilot_doe.py
```

## Development

```powershell
python -u .\generate_development.py
python -u .\tools\run_development_doe.py
```

## Validation

```powershell
python -u .\tools\run_validation_doe.py
```

## Notebook execution

Use VS Code/Jupyter and execute the notebooks in their documented numerical order.

---

# Appendix B — Artifact Dependency Graph

```text
environment.yml
requirements.txt
requirements-doe.txt
        │
        ▼
Python + pythonnet + DWSIM
        │
        ▼
config/design_config.py
        │
        ▼
doe/
├── sobol_generator.py
├── mapper.py
└── constraints.py
        │
        ▼
DOE manifest
        │
        ▼
automation/
├── dwsim_adapter.py
├── dwsim_runner.py
├── dwsim_extractor.py
└── input_schema.py
        │
        ▼
DWSIM flowsheets
        │
        ▼
data/raw/
        │
        ▼
validation/
        │
        ▼
EDA
        │
        ▼
data/clean/ml_ready/
        │
        ▼
modelling/notebooks/
        │
        ▼
models/development/
        │
        ▼
results/final_evaluation/
        │
        ▼
models/frozen/
        │
        ▼
independent validation
        │
        ▼
results/validation/
        │
        ▼
figures + Report
```

This dependency graph is the intended architecture of the repository.

---

# Appendix C — Artifact Ownership

| Artifact | Authoritative role |
|---|---|
| `config/design_config.py` | Study/design configuration |
| `doe/*.py` | DOE generation and constraints |
| `dwsim/*.dwxmz` | DWSIM structural simulation models |
| `data/manifests/*.csv` | Experiment definitions |
| `data/manifests/validation_doe_manifest.json` | Frozen validation metadata |
| `data/raw/*.csv` | Raw simulation provenance |
| `data/clean/ml_ready/*` | Development ML inputs |
| `modelling/notebooks/*` | ML methodology and execution |
| `models/development/*` | Candidate model artifacts |
| `models/frozen/*` | Final selected models |
| `results/final_evaluation/*` | Model-selection evidence |
| `results/validation/*` | Independent validation evidence |
| `figures/*` | Scientific visualizations |
| `reports/*` | Reporting artifacts |

---

# Appendix D — Final Principle

The repository should be reproducible in this order:

```text
INSTALL
   ↓
CONFIGURE DWSIM
   ↓
VERIFY FLOWSHEET
   ↓
GENERATE DOE
   ↓
EXECUTE DWSIM
   ↓
QC
   ↓
PREPARE DATA
   ↓
EDA
   ↓
TRAIN/CV/TUNE
   ↓
COMPARE MODELS
   ↓
FREEZE MODELS
   ↓
EXECUTE INDEPENDENT VALIDATION
   ↓
EVALUATE
   ↓
REPORT
```

No downstream stage should silently modify an upstream experimental artifact.

That separation is the central reproducibility principle of the project.
