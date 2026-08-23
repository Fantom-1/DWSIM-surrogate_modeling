# DWSIM Surrogate Modeling — Exploratory Data Analysis Report

> Generated from the EDA notebooks in `EDA/notebooks/`. Figures are saved as standalone PNG files for reuse in presentations and future analysis.

## Contents

1. Data Loading and Audit
2. Input Space and DOE EDA
3. Output and Relationship EDA
4. Physics, Outliers and EDA Decisions
5. Feature Engineering and ML Readiness

## ML-Ready Artifact Inventory

The EDA decisions are materialized in the following versioned development artifacts. Paths are relative to the project root.

- Source dataset: `data/raw/development_doe_results.csv` (500 rows)
- Clean development table: `data/clean/ml_ready/development_clean.csv` (500 rows x 31 columns)
- Baseline feature matrix: `data/clean/ml_ready/X_development_baseline.csv` (500 rows x 9 columns)
- Engineered feature matrix: `data/clean/ml_ready/X_development_engineered.csv` (500 rows x 13 columns)
- Target matrix: `data/clean/ml_ready/y_development.csv` (500 rows x 4 columns)

### Baseline features

- `input_feed_temperature_C`
- `input_feed_pressure_bar`
- `input_feed_flow_kmol_h`
- `input_feed_benzene_fraction`
- `input_feed_toluene_fraction`
- `input_reflux_ratio`
- `input_bottoms_rate_kmol_h`
- `input_num_stages`
- `input_feed_stage`

### Engineered features

- `input_feed_temperature_C`
- `input_feed_pressure_bar`
- `input_feed_flow_kmol_h`
- `input_feed_benzene_fraction`
- `input_feed_toluene_fraction`
- `input_reflux_ratio`
- `input_bottoms_rate_kmol_h`
- `input_num_stages`
- `input_feed_stage`
- `feed_benzene_to_toluene_ratio`
- `reflux_bottoms_interaction`
- `feed_temperature_pressure_interaction`
- `reflux_per_stage`

### Targets

- `distillate_benzene_purity`
- `bottoms_benzene_purity`
- `condenser_duty_kW`
- `reboiler_duty_kW`

### Integrity checks

- `500_rows`: `True`
- `unique_run_ids`: `True`
- `no_duplicate_rows`: `True`
- `no_missing_ml_values`: `True`
- `finite_ml_values`: `True`
- `all_converged`: `True`
- `N_NF_coupling`: `True`
- `feed_composition_closure`: `True`

Generated UTC: `2026-08-20T17:58:22.218001+00:00`. Independent validation data used: `False`.

## 01 Data Audit and Provenance

# 01 — Data Audit and Provenance


```text
Shape: (500, 42)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Column inventory


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>column</th>
      <th>dtype</th>
      <th>non_null</th>
      <th>unique</th>
      <th>missing</th>
      <th>missing_pct</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>input_run_id</td>
      <td>object</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>1</th>
      <td>timestamp_utc</td>
      <td>object</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>2</th>
      <td>input_feed_temperature_C</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>3</th>
      <td>input_feed_pressure_bar</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>4</th>
      <td>input_feed_flow_kmol_h</td>
      <td>float64</td>
      <td>500</td>
      <td>1</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>5</th>
      <td>input_feed_benzene_fraction</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>6</th>
      <td>input_feed_toluene_fraction</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>7</th>
      <td>input_reflux_ratio</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>8</th>
      <td>input_bottoms_rate_kmol_h</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>9</th>
      <td>input_configuration_id</td>
      <td>object</td>
      <td>500</td>
      <td>6</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>10</th>
      <td>input_num_stages</td>
      <td>int64</td>
      <td>500</td>
      <td>6</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>11</th>
      <td>input_feed_stage</td>
      <td>int64</td>
      <td>500</td>
      <td>6</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>12</th>
      <td>converged</td>
      <td>bool</td>
      <td>500</td>
      <td>1</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>13</th>
      <td>flowsheet_error</td>
      <td>float64</td>
      <td>0</td>
      <td>1</td>
      <td>500</td>
      <td>100.0</td>
    </tr>
    <tr>
      <th>14</th>
      <td>column_error</td>
      <td>float64</td>
      <td>0</td>
      <td>1</td>
      <td>500</td>
      <td>100.0</td>
    </tr>
    <tr>
      <th>15</th>
      <td>automation_exception_count</td>
      <td>int64</td>
      <td>500</td>
      <td>1</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>16</th>
      <td>automation_exceptions</td>
      <td>float64</td>
      <td>0</td>
      <td>1</td>
      <td>500</td>
      <td>100.0</td>
    </tr>
    <tr>
      <th>17</th>
      <td>feed_temperature_C_actual</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>18</th>
      <td>feed_pressure_bar_actual</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>19</th>
      <td>feed_flow_kmol_h_actual</td>
      <td>float64</td>
      <td>500</td>
      <td>1</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>20</th>
      <td>feed_benzene_fraction_actual</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>21</th>
      <td>feed_toluene_fraction_actual</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>22</th>
      <td>distillate_temperature_C</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>23</th>
      <td>distillate_pressure_bar</td>
      <td>float64</td>
      <td>500</td>
      <td>1</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>24</th>
      <td>distillate_flow_kmol_h</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>25</th>
      <td>distillate_benzene_purity</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>26</th>
      <td>distillate_toluene_fraction</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>27</th>
      <td>bottoms_temperature_C</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>28</th>
      <td>bottoms_pressure_bar</td>
      <td>float64</td>
      <td>500</td>
      <td>1</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>29</th>
      <td>bottoms_flow_kmol_h</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>30</th>
      <td>bottoms_benzene_purity</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>31</th>
      <td>bottoms_toluene_fraction</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>32</th>
      <td>num_stages_actual</td>
      <td>int64</td>
      <td>500</td>
      <td>6</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>33</th>
      <td>feed_stage_actual</td>
      <td>int64</td>
      <td>500</td>
      <td>6</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>34</th>
      <td>reflux_ratio_actual</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>35</th>
      <td>reflux_realization_error</td>
      <td>float64</td>
      <td>500</td>
      <td>6</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>36</th>
      <td>column_pressure_drop_Pa</td>
      <td>float64</td>
      <td>500</td>
      <td>1</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>37</th>
      <td>condenser_duty_kW</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>38</th>
      <td>reboiler_duty_kW</td>
      <td>float64</td>
      <td>500</td>
      <td>500</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>39</th>
      <td>condenser_type</td>
      <td>object</td>
      <td>500</td>
      <td>1</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>40</th>
      <td>absolute_material_balance_error_kmol_h</td>
      <td>float64</td>
      <td>500</td>
      <td>49</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
    <tr>
      <th>41</th>
      <td>relative_material_balance_error</td>
      <td>float64</td>
      <td>500</td>
      <td>49</td>
      <td>0</td>
      <td>0.0</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Duplicate and identifier audit


```text
Duplicate rows: 0
input_run_id: unique=500, duplicates=0
timestamp_utc: unique=500, duplicates=0
input_configuration_id: unique=6, duplicates=494
```


**Crux of this analysis:**

Crux: Duplicate DOE points or unstable identifiers can overweight individual simulations and make train/test results look better than they really are.

## Simulation and automation status


```text
converged                500
non_converged              0
automation_exceptions      0
Name: value, dtype: int64
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Numerical integrity


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>non_finite</th>
      <th>min</th>
      <th>max</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>column_error</th>
      <td>500</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>automation_exceptions</th>
      <td>500</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>flowsheet_error</th>
      <td>500</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
  </tbody>
</table>
</div>



```text
Total non-finite numeric values: 1500
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Input versus realized operating conditions


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>requested</th>
      <th>actual</th>
      <th>mean_abs_error</th>
      <th>max_abs_error</th>
      <th>rmse</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>input_feed_temperature_C</td>
      <td>feed_temperature_C_actual</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
    </tr>
    <tr>
      <th>1</th>
      <td>input_feed_pressure_bar</td>
      <td>feed_pressure_bar_actual</td>
      <td>7.771561e-18</td>
      <td>1.110223e-16</td>
      <td>2.937374e-17</td>
    </tr>
    <tr>
      <th>2</th>
      <td>input_feed_flow_kmol_h</td>
      <td>feed_flow_kmol_h_actual</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
    </tr>
    <tr>
      <th>3</th>
      <td>input_feed_benzene_fraction</td>
      <td>feed_benzene_fraction_actual</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
    </tr>
    <tr>
      <th>4</th>
      <td>input_feed_toluene_fraction</td>
      <td>feed_toluene_fraction_actual</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
    </tr>
    <tr>
      <th>5</th>
      <td>input_reflux_ratio</td>
      <td>reflux_ratio_actual</td>
      <td>2.238210e-16</td>
      <td>1.332268e-15</td>
      <td>3.544377e-16</td>
    </tr>
    <tr>
      <th>6</th>
      <td>input_num_stages</td>
      <td>num_stages_actual</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
    </tr>
    <tr>
      <th>7</th>
      <td>input_feed_stage</td>
      <td>feed_stage_actual</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
      <td>0.000000e+00</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Audit conclusion


```text
Rows: 500
Columns: 42
Missing values: 1500
Duplicate rows: 0
Configurations: 6
All converged: True
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## 02 Univariate Distribution and Range Analysis

# 02 — Univariate Distribution and Range Analysis


```text
Shape: (500, 42)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Continuous inputs


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>count</th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>25%</th>
      <th>50%</th>
      <th>75%</th>
      <th>max</th>
      <th>skewness</th>
      <th>cv_percent</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>500.0</td>
      <td>80.066955</td>
      <td>11.570282</td>
      <td>60.029262</td>
      <td>70.008221</td>
      <td>80.136882</td>
      <td>90.048054</td>
      <td>99.934220</td>
      <td>-0.004535</td>
      <td>14.450759</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>500.0</td>
      <td>1.000479</td>
      <td>0.115537</td>
      <td>0.800407</td>
      <td>0.901241</td>
      <td>1.000136</td>
      <td>1.100908</td>
      <td>1.199719</td>
      <td>-0.002204</td>
      <td>11.548163</td>
    </tr>
    <tr>
      <th>input_feed_flow_kmol_h</th>
      <td>500.0</td>
      <td>100.000000</td>
      <td>0.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>0.000000</td>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>500.0</td>
      <td>0.499820</td>
      <td>0.057626</td>
      <td>0.400208</td>
      <td>0.449959</td>
      <td>0.499741</td>
      <td>0.549541</td>
      <td>0.599237</td>
      <td>0.004910</td>
      <td>11.529336</td>
    </tr>
    <tr>
      <th>input_feed_toluene_fraction</th>
      <td>500.0</td>
      <td>0.500180</td>
      <td>0.057626</td>
      <td>0.400763</td>
      <td>0.450459</td>
      <td>0.500259</td>
      <td>0.550041</td>
      <td>0.599792</td>
      <td>-0.004910</td>
      <td>11.521015</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>500.0</td>
      <td>2.000532</td>
      <td>0.289529</td>
      <td>1.501089</td>
      <td>1.749691</td>
      <td>1.999765</td>
      <td>2.251801</td>
      <td>2.498408</td>
      <td>-0.005775</td>
      <td>14.472603</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>500.0</td>
      <td>37.496383</td>
      <td>7.215771</td>
      <td>25.018067</td>
      <td>31.324906</td>
      <td>37.513501</td>
      <td>43.696700</td>
      <td>49.954765</td>
      <td>0.001948</td>
      <td>19.243912</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Input distributions


```text
<Figure size 1000x1960 with 7 Axes>
```


#### Figure: 02 Univariate Distribution And Range Analysis Input Distributions Cell06 Input Feed Temperature C

![02 Univariate Distribution And Range Analysis Input Distributions Cell06 Input Feed Temperature C](figures/02_univariate_distribution_and_range_analysis_input_distributions_cell06_input_feed_temperature_c.png)

**Crux of this analysis:**

Crux: Broad, non-degenerate histograms support one-dimensional coverage. Clustering or empty regions are warning signs, while a flat histogram alone is not proof of a good DOE.

## Target distributions


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>count</th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>25%</th>
      <th>50%</th>
      <th>75%</th>
      <th>max</th>
      <th>skewness</th>
      <th>kurtosis</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>distillate_benzene_purity</th>
      <td>500.0</td>
      <td>0.793271</td>
      <td>0.114566</td>
      <td>0.547035</td>
      <td>0.710005</td>
      <td>0.791308</td>
      <td>0.882585</td>
      <td>0.999055</td>
      <td>-0.030006</td>
      <td>-0.862938</td>
    </tr>
    <tr>
      <th>bottoms_benzene_purity</th>
      <td>500.0</td>
      <td>0.022047</td>
      <td>0.036452</td>
      <td>0.000231</td>
      <td>0.002436</td>
      <td>0.007208</td>
      <td>0.024666</td>
      <td>0.232134</td>
      <td>2.926136</td>
      <td>9.667042</td>
    </tr>
    <tr>
      <th>distillate_flow_kmol_h</th>
      <td>500.0</td>
      <td>62.503617</td>
      <td>7.215771</td>
      <td>50.045235</td>
      <td>56.303300</td>
      <td>62.486499</td>
      <td>68.675094</td>
      <td>74.981933</td>
      <td>-0.001948</td>
      <td>-1.194273</td>
    </tr>
    <tr>
      <th>bottoms_flow_kmol_h</th>
      <td>500.0</td>
      <td>37.496383</td>
      <td>7.215771</td>
      <td>25.018067</td>
      <td>31.324906</td>
      <td>37.513501</td>
      <td>43.696700</td>
      <td>49.954765</td>
      <td>0.001948</td>
      <td>-1.194273</td>
    </tr>
    <tr>
      <th>condenser_duty_kW</th>
      <td>500.0</td>
      <td>1643.337082</td>
      <td>265.534657</td>
      <td>1118.000223</td>
      <td>1441.052688</td>
      <td>1631.773478</td>
      <td>1833.729128</td>
      <td>2353.258724</td>
      <td>0.235824</td>
      <td>-0.595991</td>
    </tr>
    <tr>
      <th>reboiler_duty_kW</th>
      <td>500.0</td>
      <td>-1583.608059</td>
      <td>409.110949</td>
      <td>-2425.090659</td>
      <td>-1862.585101</td>
      <td>-1639.302046</td>
      <td>-1395.746767</td>
      <td>-217.204813</td>
      <td>0.810585</td>
      <td>0.712189</td>
    </tr>
    <tr>
      <th>distillate_temperature_C</th>
      <td>500.0</td>
      <td>83.897961</td>
      <td>2.728901</td>
      <td>79.243277</td>
      <td>81.737961</td>
      <td>83.834070</td>
      <td>85.818667</td>
      <td>90.180787</td>
      <td>0.170390</td>
      <td>-0.803257</td>
    </tr>
    <tr>
      <th>bottoms_temperature_C</th>
      <td>500.0</td>
      <td>110.943429</td>
      <td>1.591970</td>
      <td>102.187863</td>
      <td>110.794427</td>
      <td>111.600959</td>
      <td>111.823887</td>
      <td>111.927242</td>
      <td>-2.771116</td>
      <td>8.472976</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: These plots expose skew, multimodality, clipping, or suspicious spikes that summary statistics can hide.


```text
<Figure size 1000x2240 with 8 Axes>
```


#### Figure: 02 Univariate Distribution And Range Analysis Target Distributions Cell09 Distillate Benzene Purity

![02 Univariate Distribution And Range Analysis Target Distributions Cell09 Distillate Benzene Purity](figures/02_univariate_distribution_and_range_analysis_target_distributions_cell09_distillate_benzene_purity.png)

## Configuration-wise target distribution


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead tr th {
        text-align: left;
    }

    .dataframe thead tr:last-of-type th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr>
      <th></th>
      <th colspan="4" halign="left">distillate_benzene_purity</th>
      <th colspan="4" halign="left">bottoms_benzene_purity</th>
    </tr>
    <tr>
      <th></th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>max</th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>max</th>
    </tr>
    <tr>
      <th>input_configuration_id</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>C01</th>
      <td>0.781315</td>
      <td>0.103530</td>
      <td>0.570331</td>
      <td>0.967064</td>
      <td>0.042281</td>
      <td>0.038164</td>
      <td>0.011077</td>
      <td>0.222458</td>
    </tr>
    <tr>
      <th>C02</th>
      <td>0.790040</td>
      <td>0.116313</td>
      <td>0.558638</td>
      <td>0.988195</td>
      <td>0.028320</td>
      <td>0.034380</td>
      <td>0.003827</td>
      <td>0.155341</td>
    </tr>
    <tr>
      <th>C03</th>
      <td>0.792283</td>
      <td>0.114357</td>
      <td>0.560503</td>
      <td>0.990238</td>
      <td>0.020466</td>
      <td>0.036318</td>
      <td>0.002283</td>
      <td>0.232134</td>
    </tr>
    <tr>
      <th>C04</th>
      <td>0.798052</td>
      <td>0.120473</td>
      <td>0.569912</td>
      <td>0.993055</td>
      <td>0.014794</td>
      <td>0.033226</td>
      <td>0.000962</td>
      <td>0.174983</td>
    </tr>
    <tr>
      <th>C05</th>
      <td>0.799072</td>
      <td>0.115880</td>
      <td>0.547035</td>
      <td>0.996717</td>
      <td>0.013782</td>
      <td>0.033426</td>
      <td>0.000617</td>
      <td>0.158553</td>
    </tr>
    <tr>
      <th>C06</th>
      <td>0.799046</td>
      <td>0.118583</td>
      <td>0.559767</td>
      <td>0.999055</td>
      <td>0.012322</td>
      <td>0.034564</td>
      <td>0.000231</td>
      <td>0.230921</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Discrete structure


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>input_configuration_id</th>
      <th>input_num_stages</th>
      <th>input_feed_stage</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>7</th>
      <td>C01</td>
      <td>10</td>
      <td>5</td>
    </tr>
    <tr>
      <th>3</th>
      <td>C02</td>
      <td>12</td>
      <td>6</td>
    </tr>
    <tr>
      <th>0</th>
      <td>C03</td>
      <td>14</td>
      <td>7</td>
    </tr>
    <tr>
      <th>1</th>
      <td>C04</td>
      <td>16</td>
      <td>8</td>
    </tr>
    <tr>
      <th>6</th>
      <td>C05</td>
      <td>18</td>
      <td>9</td>
    </tr>
    <tr>
      <th>2</th>
      <td>C06</td>
      <td>20</td>
      <td>10</td>
    </tr>
  </tbody>
</table>
</div>



```text
N/NF relation: True
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## 03 DOE Coverage and Heatmaps

# 03 — DOE Coverage, Correlation Heatmaps and Space Coverage


```text
Shape: (500, 42)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Configuration balance


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>count</th>
    </tr>
    <tr>
      <th>input_configuration_id</th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>C01</th>
      <td>84</td>
    </tr>
    <tr>
      <th>C02</th>
      <td>84</td>
    </tr>
    <tr>
      <th>C03</th>
      <td>83</td>
    </tr>
    <tr>
      <th>C04</th>
      <td>83</td>
    </tr>
    <tr>
      <th>C05</th>
      <td>83</td>
    </tr>
    <tr>
      <th>C06</th>
      <td>83</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.


```text
<Figure size 800x400 with 1 Axes>
```


#### Figure: 03 Doe Coverage And Heatmaps Configuration Balance Cell05 Configuration Allocation

![03 Doe Coverage And Heatmaps Configuration Balance Cell05 Configuration Allocation](figures/03_doe_coverage_and_heatmaps_configuration_balance_cell05_configuration_allocation.png)

## Pearson correlation heatmap


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>input_feed_temperature_C</th>
      <th>input_feed_pressure_bar</th>
      <th>input_feed_benzene_fraction</th>
      <th>input_reflux_ratio</th>
      <th>input_bottoms_rate_kmol_h</th>
      <th>input_num_stages</th>
      <th>distillate_benzene_purity</th>
      <th>bottoms_benzene_purity</th>
      <th>distillate_flow_kmol_h</th>
      <th>bottoms_flow_kmol_h</th>
      <th>condenser_duty_kW</th>
      <th>reboiler_duty_kW</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>1.000</td>
      <td>-0.001</td>
      <td>0.000</td>
      <td>0.007</td>
      <td>0.006</td>
      <td>0.014</td>
      <td>-0.029</td>
      <td>0.134</td>
      <td>-0.006</td>
      <td>0.006</td>
      <td>0.002</td>
      <td>0.526</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>-0.001</td>
      <td>1.000</td>
      <td>-0.004</td>
      <td>-0.001</td>
      <td>0.005</td>
      <td>0.001</td>
      <td>0.016</td>
      <td>-0.060</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.006</td>
      <td>-0.194</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>0.000</td>
      <td>-0.004</td>
      <td>1.000</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.001</td>
      <td>0.720</td>
      <td>0.376</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.088</td>
      <td>0.157</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>0.007</td>
      <td>-0.001</td>
      <td>-0.005</td>
      <td>1.000</td>
      <td>-0.009</td>
      <td>-0.001</td>
      <td>0.021</td>
      <td>-0.136</td>
      <td>0.009</td>
      <td>-0.009</td>
      <td>0.602</td>
      <td>-0.400</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>0.006</td>
      <td>0.005</td>
      <td>0.005</td>
      <td>-0.009</td>
      <td>1.000</td>
      <td>-0.006</td>
      <td>0.676</td>
      <td>0.499</td>
      <td>-1.000</td>
      <td>1.000</td>
      <td>-0.796</td>
      <td>0.517</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>0.014</td>
      <td>0.001</td>
      <td>-0.001</td>
      <td>-0.001</td>
      <td>-0.006</td>
      <td>1.000</td>
      <td>0.052</td>
      <td>-0.267</td>
      <td>0.006</td>
      <td>-0.006</td>
      <td>-0.003</td>
      <td>0.016</td>
    </tr>
    <tr>
      <th>distillate_benzene_purity</th>
      <td>-0.029</td>
      <td>0.016</td>
      <td>0.720</td>
      <td>0.021</td>
      <td>0.676</td>
      <td>0.052</td>
      <td>1.000</td>
      <td>0.491</td>
      <td>-0.676</td>
      <td>0.676</td>
      <td>-0.585</td>
      <td>0.406</td>
    </tr>
    <tr>
      <th>bottoms_benzene_purity</th>
      <td>0.134</td>
      <td>-0.060</td>
      <td>0.376</td>
      <td>-0.136</td>
      <td>0.499</td>
      <td>-0.267</td>
      <td>0.491</td>
      <td>1.000</td>
      <td>-0.499</td>
      <td>0.499</td>
      <td>-0.484</td>
      <td>0.536</td>
    </tr>
    <tr>
      <th>distillate_flow_kmol_h</th>
      <td>-0.006</td>
      <td>-0.005</td>
      <td>-0.005</td>
      <td>0.009</td>
      <td>-1.000</td>
      <td>0.006</td>
      <td>-0.676</td>
      <td>-0.499</td>
      <td>1.000</td>
      <td>-1.000</td>
      <td>0.796</td>
      <td>-0.517</td>
    </tr>
    <tr>
      <th>bottoms_flow_kmol_h</th>
      <td>0.006</td>
      <td>0.005</td>
      <td>0.005</td>
      <td>-0.009</td>
      <td>1.000</td>
      <td>-0.006</td>
      <td>0.676</td>
      <td>0.499</td>
      <td>-1.000</td>
      <td>1.000</td>
      <td>-0.796</td>
      <td>0.517</td>
    </tr>
    <tr>
      <th>condenser_duty_kW</th>
      <td>0.002</td>
      <td>-0.006</td>
      <td>-0.088</td>
      <td>0.602</td>
      <td>-0.796</td>
      <td>-0.003</td>
      <td>-0.585</td>
      <td>-0.484</td>
      <td>0.796</td>
      <td>-0.796</td>
      <td>1.000</td>
      <td>-0.658</td>
    </tr>
    <tr>
      <th>reboiler_duty_kW</th>
      <td>0.526</td>
      <td>-0.194</td>
      <td>0.157</td>
      <td>-0.400</td>
      <td>0.517</td>
      <td>0.016</td>
      <td>0.406</td>
      <td>0.536</td>
      <td>-0.517</td>
      <td>0.517</td>
      <td>-0.658</td>
      <td>1.000</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.


```text
<Figure size 1300x1000 with 2 Axes>
```


#### Figure: 03 Doe Coverage And Heatmaps Pearson Correlation Heatmap Cell08 Pearson Correlation Heatmap

![03 Doe Coverage And Heatmaps Pearson Correlation Heatmap Cell08 Pearson Correlation Heatmap](figures/03_doe_coverage_and_heatmaps_pearson_correlation_heatmap_cell08_pearson_correlation_heatmap.png)

## Spearman correlation heatmap


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>input_feed_temperature_C</th>
      <th>input_feed_pressure_bar</th>
      <th>input_feed_benzene_fraction</th>
      <th>input_reflux_ratio</th>
      <th>input_bottoms_rate_kmol_h</th>
      <th>input_num_stages</th>
      <th>distillate_benzene_purity</th>
      <th>bottoms_benzene_purity</th>
      <th>distillate_flow_kmol_h</th>
      <th>bottoms_flow_kmol_h</th>
      <th>condenser_duty_kW</th>
      <th>reboiler_duty_kW</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>1.000</td>
      <td>-0.001</td>
      <td>0.000</td>
      <td>0.007</td>
      <td>0.006</td>
      <td>0.014</td>
      <td>-0.028</td>
      <td>0.120</td>
      <td>-0.006</td>
      <td>0.006</td>
      <td>0.002</td>
      <td>0.471</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>-0.001</td>
      <td>1.000</td>
      <td>-0.004</td>
      <td>-0.001</td>
      <td>0.005</td>
      <td>0.001</td>
      <td>0.019</td>
      <td>-0.058</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.009</td>
      <td>-0.140</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>0.000</td>
      <td>-0.004</td>
      <td>1.000</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.001</td>
      <td>0.715</td>
      <td>0.324</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.084</td>
      <td>0.148</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>0.007</td>
      <td>-0.001</td>
      <td>-0.005</td>
      <td>1.000</td>
      <td>-0.009</td>
      <td>-0.001</td>
      <td>0.019</td>
      <td>-0.174</td>
      <td>0.009</td>
      <td>-0.009</td>
      <td>0.583</td>
      <td>-0.447</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>0.006</td>
      <td>0.005</td>
      <td>0.005</td>
      <td>-0.009</td>
      <td>1.000</td>
      <td>-0.006</td>
      <td>0.671</td>
      <td>0.541</td>
      <td>-1.000</td>
      <td>1.000</td>
      <td>-0.802</td>
      <td>0.594</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>0.014</td>
      <td>0.001</td>
      <td>-0.001</td>
      <td>-0.001</td>
      <td>-0.006</td>
      <td>1.000</td>
      <td>0.049</td>
      <td>-0.655</td>
      <td>0.006</td>
      <td>-0.006</td>
      <td>-0.001</td>
      <td>0.010</td>
    </tr>
    <tr>
      <th>distillate_benzene_purity</th>
      <td>-0.028</td>
      <td>0.019</td>
      <td>0.715</td>
      <td>0.019</td>
      <td>0.671</td>
      <td>0.049</td>
      <td>1.000</td>
      <td>0.536</td>
      <td>-0.671</td>
      <td>0.671</td>
      <td>-0.586</td>
      <td>0.477</td>
    </tr>
    <tr>
      <th>bottoms_benzene_purity</th>
      <td>0.120</td>
      <td>-0.058</td>
      <td>0.324</td>
      <td>-0.174</td>
      <td>0.541</td>
      <td>-0.655</td>
      <td>0.536</td>
      <td>1.000</td>
      <td>-0.541</td>
      <td>0.541</td>
      <td>-0.558</td>
      <td>0.535</td>
    </tr>
    <tr>
      <th>distillate_flow_kmol_h</th>
      <td>-0.006</td>
      <td>-0.005</td>
      <td>-0.005</td>
      <td>0.009</td>
      <td>-1.000</td>
      <td>0.006</td>
      <td>-0.671</td>
      <td>-0.541</td>
      <td>1.000</td>
      <td>-1.000</td>
      <td>0.802</td>
      <td>-0.594</td>
    </tr>
    <tr>
      <th>bottoms_flow_kmol_h</th>
      <td>0.006</td>
      <td>0.005</td>
      <td>0.005</td>
      <td>-0.009</td>
      <td>1.000</td>
      <td>-0.006</td>
      <td>0.671</td>
      <td>0.541</td>
      <td>-1.000</td>
      <td>1.000</td>
      <td>-0.802</td>
      <td>0.594</td>
    </tr>
    <tr>
      <th>condenser_duty_kW</th>
      <td>0.002</td>
      <td>-0.009</td>
      <td>-0.084</td>
      <td>0.583</td>
      <td>-0.802</td>
      <td>-0.001</td>
      <td>-0.586</td>
      <td>-0.558</td>
      <td>0.802</td>
      <td>-0.802</td>
      <td>1.000</td>
      <td>-0.750</td>
    </tr>
    <tr>
      <th>reboiler_duty_kW</th>
      <td>0.471</td>
      <td>-0.140</td>
      <td>0.148</td>
      <td>-0.447</td>
      <td>0.594</td>
      <td>0.010</td>
      <td>0.477</td>
      <td>0.535</td>
      <td>-0.594</td>
      <td>0.594</td>
      <td>-0.750</td>
      <td>1.000</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.


```text
<Figure size 1300x1000 with 2 Axes>
```


#### Figure: 03 Doe Coverage And Heatmaps Spearman Correlation Heatmap Cell11 Spearman Rank Correlation Heatmap

![03 Doe Coverage And Heatmaps Spearman Correlation Heatmap Cell11 Spearman Rank Correlation Heatmap](figures/03_doe_coverage_and_heatmaps_spearman_correlation_heatmap_cell11_spearman_rank_correlation_heatmap.png)

## Continuous input pairwise coverage


```text
<Figure size 1400x1400 with 25 Axes>
```


#### Figure: 03 Doe Coverage And Heatmaps Continuous Input Pairwise Coverage Cell13 Continuous Input Pairwise Coverage

![03 Doe Coverage And Heatmaps Continuous Input Pairwise Coverage Cell13 Continuous Input Pairwise Coverage](figures/03_doe_coverage_and_heatmaps_continuous_input_pairwise_coverage_cell13_continuous_input_pairwise_coverage.png)

**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## 04 Input Output Relationships and Nonlinearity

# 04 — Input–Output Relationships and Nonlinearity


```text
Shape: (500, 42)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Relationship strength


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>distillate_benzene_purity</th>
      <th>bottoms_benzene_purity</th>
      <th>distillate_flow_kmol_h</th>
      <th>bottoms_flow_kmol_h</th>
      <th>condenser_duty_kW</th>
      <th>reboiler_duty_kW</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>-0.029</td>
      <td>0.134</td>
      <td>-0.006</td>
      <td>0.006</td>
      <td>0.002</td>
      <td>0.526</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>0.016</td>
      <td>-0.060</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.006</td>
      <td>-0.194</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>0.720</td>
      <td>0.376</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.088</td>
      <td>0.157</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>0.021</td>
      <td>-0.136</td>
      <td>0.009</td>
      <td>-0.009</td>
      <td>0.602</td>
      <td>-0.400</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>0.676</td>
      <td>0.499</td>
      <td>-1.000</td>
      <td>1.000</td>
      <td>-0.796</td>
      <td>0.517</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>0.052</td>
      <td>-0.267</td>
      <td>0.006</td>
      <td>-0.006</td>
      <td>-0.003</td>
      <td>0.016</td>
    </tr>
  </tbody>
</table>
</div>



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>distillate_benzene_purity</th>
      <th>bottoms_benzene_purity</th>
      <th>distillate_flow_kmol_h</th>
      <th>bottoms_flow_kmol_h</th>
      <th>condenser_duty_kW</th>
      <th>reboiler_duty_kW</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>-0.028</td>
      <td>0.120</td>
      <td>-0.006</td>
      <td>0.006</td>
      <td>0.002</td>
      <td>0.471</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>0.019</td>
      <td>-0.058</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.009</td>
      <td>-0.140</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>0.715</td>
      <td>0.324</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.084</td>
      <td>0.148</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>0.019</td>
      <td>-0.174</td>
      <td>0.009</td>
      <td>-0.009</td>
      <td>0.583</td>
      <td>-0.447</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>0.671</td>
      <td>0.541</td>
      <td>-1.000</td>
      <td>1.000</td>
      <td>-0.802</td>
      <td>0.594</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>0.049</td>
      <td>-0.655</td>
      <td>0.006</td>
      <td>-0.006</td>
      <td>-0.001</td>
      <td>0.010</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Pearson versus Spearman


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>distillate_benzene_purity</th>
      <th>bottoms_benzene_purity</th>
      <th>distillate_flow_kmol_h</th>
      <th>bottoms_flow_kmol_h</th>
      <th>condenser_duty_kW</th>
      <th>reboiler_duty_kW</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>0.002</td>
      <td>-0.014</td>
      <td>-0.0</td>
      <td>0.0</td>
      <td>0.000</td>
      <td>-0.055</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>0.004</td>
      <td>0.002</td>
      <td>0.0</td>
      <td>-0.0</td>
      <td>-0.003</td>
      <td>0.054</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>-0.004</td>
      <td>-0.052</td>
      <td>0.0</td>
      <td>-0.0</td>
      <td>0.003</td>
      <td>-0.009</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>-0.002</td>
      <td>-0.039</td>
      <td>0.0</td>
      <td>-0.0</td>
      <td>-0.019</td>
      <td>-0.046</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>-0.005</td>
      <td>0.043</td>
      <td>-0.0</td>
      <td>0.0</td>
      <td>-0.006</td>
      <td>0.077</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>-0.003</td>
      <td>-0.388</td>
      <td>0.0</td>
      <td>-0.0</td>
      <td>0.002</td>
      <td>-0.006</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Reflux response by configuration


```text
<Figure size 1000x800 with 2 Axes>
```


#### Figure: 04 Input Output Relationships And Nonlinearity Reflux Response By Configuration Cell08 Reflux Response By Configuration

![04 Input Output Relationships And Nonlinearity Reflux Response By Configuration Cell08 Reflux Response By Configuration](figures/04_input_output_relationships_and_nonlinearity_reflux_response_by_configuration_cell08_reflux_response_by_configuration.png)

**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Feed composition response


```text
<Figure size 1000x800 with 2 Axes>
```


#### Figure: 04 Input Output Relationships And Nonlinearity Feed Composition Response Cell10 Feed Composition Response

![04 Input Output Relationships And Nonlinearity Feed Composition Response Cell10 Feed Composition Response](figures/04_input_output_relationships_and_nonlinearity_feed_composition_response_cell10_feed_composition_response.png)

**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Stage count and separation performance


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead tr th {
        text-align: left;
    }

    .dataframe thead tr:last-of-type th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr>
      <th></th>
      <th colspan="4" halign="left">distillate_benzene_purity</th>
      <th colspan="4" halign="left">bottoms_benzene_purity</th>
    </tr>
    <tr>
      <th></th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>max</th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>max</th>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>10</th>
      <td>0.781315</td>
      <td>0.103530</td>
      <td>0.570331</td>
      <td>0.967064</td>
      <td>0.042281</td>
      <td>0.038164</td>
      <td>0.011077</td>
      <td>0.222458</td>
    </tr>
    <tr>
      <th>12</th>
      <td>0.790040</td>
      <td>0.116313</td>
      <td>0.558638</td>
      <td>0.988195</td>
      <td>0.028320</td>
      <td>0.034380</td>
      <td>0.003827</td>
      <td>0.155341</td>
    </tr>
    <tr>
      <th>14</th>
      <td>0.792283</td>
      <td>0.114357</td>
      <td>0.560503</td>
      <td>0.990238</td>
      <td>0.020466</td>
      <td>0.036318</td>
      <td>0.002283</td>
      <td>0.232134</td>
    </tr>
    <tr>
      <th>16</th>
      <td>0.798052</td>
      <td>0.120473</td>
      <td>0.569912</td>
      <td>0.993055</td>
      <td>0.014794</td>
      <td>0.033226</td>
      <td>0.000962</td>
      <td>0.174983</td>
    </tr>
    <tr>
      <th>18</th>
      <td>0.799072</td>
      <td>0.115880</td>
      <td>0.547035</td>
      <td>0.996717</td>
      <td>0.013782</td>
      <td>0.033426</td>
      <td>0.000617</td>
      <td>0.158553</td>
    </tr>
    <tr>
      <th>20</th>
      <td>0.799046</td>
      <td>0.118583</td>
      <td>0.559767</td>
      <td>0.999055</td>
      <td>0.012322</td>
      <td>0.034564</td>
      <td>0.000231</td>
      <td>0.230921</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.


```text
<Figure size 1000x800 with 2 Axes>
```


#### Figure: 04 Input Output Relationships And Nonlinearity Stage Count And Separation Performance Cell13 Stage Count And Separation Performance

![04 Input Output Relationships And Nonlinearity Stage Count And Separation Performance Cell13 Stage Count And Separation Performance](figures/04_input_output_relationships_and_nonlinearity_stage_count_and_separation_performance_cell13_stage_count_and_separation_performance.png)

## 05 Interaction Analysis and Configuration Effects

# 05 — Interaction Analysis and Configuration Effects


```text
Shape: (500, 42)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Two-factor interaction views


```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```



```text
<Figure size 700x500 with 2 Axes>
```


#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Bottoms Benzene Purity Input Feed Temperature C Input Feed Pressure Bar

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Bottoms Benzene Purity Input Feed Temperature C Input Feed Pressure Bar](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_bottoms_benzene_purity_input_feed_temperature_c_input_feed_pressure_bar.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Bottoms Benzene Purity Input Reflux Ratio Input Bottoms Rate Kmol H

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Bottoms Benzene Purity Input Reflux Ratio Input Bottoms Rate Kmol H](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_bottoms_benzene_purity_input_reflux_ratio_input_bottoms_rate_kmol_h.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Bottoms Benzene Purity Input Reflux Ratio Input Feed Benzene Fraction

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Bottoms Benzene Purity Input Reflux Ratio Input Feed Benzene Fraction](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_bottoms_benzene_purity_input_reflux_ratio_input_feed_benzene_fraction.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Bottoms Benzene Purity Input Reflux Ratio Input Feed Temperature C

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Bottoms Benzene Purity Input Reflux Ratio Input Feed Temperature C](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_bottoms_benzene_purity_input_reflux_ratio_input_feed_temperature_c.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Condenser Duty Kw Input Feed Temperature C Input Feed Pressure Bar

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Condenser Duty Kw Input Feed Temperature C Input Feed Pressure Bar](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_condenser_duty_kw_input_feed_temperature_c_input_feed_pressure_bar.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Condenser Duty Kw Input Reflux Ratio Input Bottoms Rate Kmol H

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Condenser Duty Kw Input Reflux Ratio Input Bottoms Rate Kmol H](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_condenser_duty_kw_input_reflux_ratio_input_bottoms_rate_kmol_h.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Condenser Duty Kw Input Reflux Ratio Input Feed Benzene Fraction

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Condenser Duty Kw Input Reflux Ratio Input Feed Benzene Fraction](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_condenser_duty_kw_input_reflux_ratio_input_feed_benzene_fraction.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Condenser Duty Kw Input Reflux Ratio Input Feed Temperature C

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Condenser Duty Kw Input Reflux Ratio Input Feed Temperature C](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_condenser_duty_kw_input_reflux_ratio_input_feed_temperature_c.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Distillate Benzene Purity Input Feed Temperature C Input Feed Pressure Bar

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Distillate Benzene Purity Input Feed Temperature C Input Feed Pressure Bar](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_distillate_benzene_purity_input_feed_temperature_c_input_feed_pressure_bar.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Distillate Benzene Purity Input Reflux Ratio Input Bottoms Rate Kmol H

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Distillate Benzene Purity Input Reflux Ratio Input Bottoms Rate Kmol H](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_distillate_benzene_purity_input_reflux_ratio_input_bottoms_rate_kmol_h.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Distillate Benzene Purity Input Reflux Ratio Input Feed Benzene Fraction

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Distillate Benzene Purity Input Reflux Ratio Input Feed Benzene Fraction](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_distillate_benzene_purity_input_reflux_ratio_input_feed_benzene_fraction.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Distillate Benzene Purity Input Reflux Ratio Input Feed Temperature C

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Distillate Benzene Purity Input Reflux Ratio Input Feed Temperature C](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_distillate_benzene_purity_input_reflux_ratio_input_feed_temperature_c.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Reboiler Duty Kw Input Feed Temperature C Input Feed Pressure Bar

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Reboiler Duty Kw Input Feed Temperature C Input Feed Pressure Bar](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_reboiler_duty_kw_input_feed_temperature_c_input_feed_pressure_bar.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Reboiler Duty Kw Input Reflux Ratio Input Bottoms Rate Kmol H

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Reboiler Duty Kw Input Reflux Ratio Input Bottoms Rate Kmol H](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_reboiler_duty_kw_input_reflux_ratio_input_bottoms_rate_kmol_h.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Reboiler Duty Kw Input Reflux Ratio Input Feed Benzene Fraction

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Reboiler Duty Kw Input Reflux Ratio Input Feed Benzene Fraction](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_reboiler_duty_kw_input_reflux_ratio_input_feed_benzene_fraction.png)

#### Figure: 05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Reboiler Duty Kw Input Reflux Ratio Input Feed Temperature C

![05 Interaction Analysis And Configuration Effects Two Factor Interaction Views Cell04 Reboiler Duty Kw Input Reflux Ratio Input Feed Temperature C](figures/05_interaction_analysis_and_configuration_effects_two_factor_interaction_views_cell04_reboiler_duty_kw_input_reflux_ratio_input_feed_temperature_c.png)

**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Configuration-specific correlations


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>configuration</th>
      <th>input</th>
      <th>target</th>
      <th>pearson</th>
      <th>spearman</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>9</th>
      <td>C01</td>
      <td>input_bottoms_rate_kmol_h</td>
      <td>bottoms_benzene_purity</td>
      <td>0.618950</td>
      <td>0.745712</td>
    </tr>
    <tr>
      <th>29</th>
      <td>C02</td>
      <td>input_bottoms_rate_kmol_h</td>
      <td>bottoms_benzene_purity</td>
      <td>0.600445</td>
      <td>0.786291</td>
    </tr>
    <tr>
      <th>49</th>
      <td>C03</td>
      <td>input_bottoms_rate_kmol_h</td>
      <td>bottoms_benzene_purity</td>
      <td>0.525497</td>
      <td>0.834096</td>
    </tr>
    <tr>
      <th>69</th>
      <td>C04</td>
      <td>input_bottoms_rate_kmol_h</td>
      <td>bottoms_benzene_purity</td>
      <td>0.462075</td>
      <td>0.836615</td>
    </tr>
    <tr>
      <th>89</th>
      <td>C05</td>
      <td>input_bottoms_rate_kmol_h</td>
      <td>bottoms_benzene_purity</td>
      <td>0.459584</td>
      <td>0.824210</td>
    </tr>
    <tr>
      <th>...</th>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr>
      <th>38</th>
      <td>C02</td>
      <td>input_reflux_ratio</td>
      <td>reboiler_duty_kW</td>
      <td>-0.380913</td>
      <td>-0.433775</td>
    </tr>
    <tr>
      <th>58</th>
      <td>C03</td>
      <td>input_reflux_ratio</td>
      <td>reboiler_duty_kW</td>
      <td>-0.287607</td>
      <td>-0.330885</td>
    </tr>
    <tr>
      <th>78</th>
      <td>C04</td>
      <td>input_reflux_ratio</td>
      <td>reboiler_duty_kW</td>
      <td>-0.266794</td>
      <td>-0.346102</td>
    </tr>
    <tr>
      <th>98</th>
      <td>C05</td>
      <td>input_reflux_ratio</td>
      <td>reboiler_duty_kW</td>
      <td>-0.384494</td>
      <td>-0.425738</td>
    </tr>
    <tr>
      <th>118</th>
      <td>C06</td>
      <td>input_reflux_ratio</td>
      <td>reboiler_duty_kW</td>
      <td>-0.555835</td>
      <td>-0.584148</td>
    </tr>
  </tbody>
</table>
<p>120 rows × 5 columns</p>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Between-configuration versus within-configuration variation


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>target</th>
      <th>overall_variance</th>
      <th>mean_within_config_variance</th>
      <th>between_config_mean_variance</th>
      <th>between_fraction_of_total</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>distillate_benzene_purity</td>
      <td>0.013125</td>
      <td>0.013221</td>
      <td>0.000049</td>
      <td>0.003721</td>
    </tr>
    <tr>
      <th>1</th>
      <td>bottoms_benzene_purity</td>
      <td>0.001329</td>
      <td>0.001229</td>
      <td>0.000133</td>
      <td>0.100358</td>
    </tr>
    <tr>
      <th>2</th>
      <td>condenser_duty_kW</td>
      <td>70508.654164</td>
      <td>71147.097088</td>
      <td>88.937626</td>
      <td>0.001261</td>
    </tr>
    <tr>
      <th>3</th>
      <td>reboiler_duty_kW</td>
      <td>167371.768508</td>
      <td>168875.878248</td>
      <td>232.826550</td>
      <td>0.001391</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Configuration × reflux response


```text
<Figure size 1000x1600 with 4 Axes>
```


#### Figure: 05 Interaction Analysis And Configuration Effects Configuration Reflux Response Cell10 Configuration Reflux Response

![05 Interaction Analysis And Configuration Effects Configuration Reflux Response Cell10 Configuration Reflux Response](figures/05_interaction_analysis_and_configuration_effects_configuration_reflux_response_cell10_configuration_reflux_response.png)

**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## 06 Physics Consistency Outliers and Regimes

# 06 — Physics Consistency, Outliers and Operating Regimes


```text
Shape: (500, 42)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Material balance


```text
count    5.000000e+02
mean    -3.815614e-15
std      6.319891e-14
min     -2.842171e-13
25%     -4.263256e-14
50%      0.000000e+00
75%      3.552714e-14
max      2.131628e-13
Name: material_balance_residual, dtype: float64
```



```text
Maximum absolute residual: 2.8421709430404007e-13
```


**Crux of this analysis:**

Crux: A tight balance-error distribution supports physical credibility. The tails matter because a small number of bad runs can distort target relationships and outlier decisions.

## Composition closure


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>count</th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>25%</th>
      <th>50%</th>
      <th>75%</th>
      <th>max</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>distillate</th>
      <td>500.0</td>
      <td>4.485301e-17</td>
      <td>7.243176e-17</td>
      <td>0.0</td>
      <td>0.0</td>
      <td>0.0</td>
      <td>1.110223e-16</td>
      <td>3.330669e-16</td>
    </tr>
    <tr>
      <th>bottoms</th>
      <td>500.0</td>
      <td>7.460699e-17</td>
      <td>8.809851e-17</td>
      <td>0.0</td>
      <td>0.0</td>
      <td>0.0</td>
      <td>1.110223e-16</td>
      <td>3.330669e-16</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Component fractions should close to the expected total. Closure failures point to extraction or flowsheet-state problems rather than unusual process behavior.

## Energy outputs


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>count</th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>25%</th>
      <th>50%</th>
      <th>75%</th>
      <th>max</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>condenser_duty_kW</th>
      <td>500.0</td>
      <td>1643.337082</td>
      <td>265.534657</td>
      <td>1118.000223</td>
      <td>1441.052688</td>
      <td>1631.773478</td>
      <td>1833.729128</td>
      <td>2353.258724</td>
    </tr>
    <tr>
      <th>reboiler_duty_kW</th>
      <td>500.0</td>
      <td>-1583.608059</td>
      <td>409.110949</td>
      <td>-2425.090659</td>
      <td>-1862.585101</td>
      <td>-1639.302046</td>
      <td>-1395.746767</td>
      <td>-217.204813</td>
    </tr>
  </tbody>
</table>
</div>



```text
Duty correlation: -0.658377356846751
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Reflux realization


```text
count    5.000000e+02
mean     2.269296e-16
std      2.345434e-16
min      0.000000e+00
25%      0.000000e+00
50%      2.220446e-16
75%      4.440892e-16
max      1.110223e-15
Name: reflux_realization_error, dtype: float64
```



```text
Maximum absolute reflux realization error: 1.1102230246251563e-15
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## IQR outliers


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>IQR_outliers</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>bottoms_benzene_purity</th>
      <td>52</td>
    </tr>
    <tr>
      <th>bottoms_temperature_C</th>
      <td>52</td>
    </tr>
    <tr>
      <th>reboiler_duty_kW</th>
      <td>23</td>
    </tr>
    <tr>
      <th>distillate_benzene_purity</th>
      <td>0</td>
    </tr>
    <tr>
      <th>condenser_duty_kW</th>
      <td>0</td>
    </tr>
    <tr>
      <th>distillate_temperature_C</th>
      <td>0</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Multivariate distance


```text
count    500.000000
mean       2.871928
std        0.868064
min        0.869018
25%        2.314289
50%        2.788385
75%        3.283742
max        7.530150
Name: standardized_distance, dtype: float64
```



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>input_run_id</th>
      <th>input_configuration_id</th>
      <th>standardized_distance</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>330</th>
      <td>DOE-0331</td>
      <td>C06</td>
      <td>7.530150</td>
    </tr>
    <tr>
      <th>29</th>
      <td>DOE-0030</td>
      <td>C03</td>
      <td>7.485628</td>
    </tr>
    <tr>
      <th>393</th>
      <td>DOE-0394</td>
      <td>C01</td>
      <td>6.979277</td>
    </tr>
    <tr>
      <th>261</th>
      <td>DOE-0262</td>
      <td>C04</td>
      <td>6.013381</td>
    </tr>
    <tr>
      <th>234</th>
      <td>DOE-0235</td>
      <td>C04</td>
      <td>5.895851</td>
    </tr>
    <tr>
      <th>165</th>
      <td>DOE-0166</td>
      <td>C05</td>
      <td>5.721935</td>
    </tr>
    <tr>
      <th>436</th>
      <td>DOE-0437</td>
      <td>C04</td>
      <td>5.717226</td>
    </tr>
    <tr>
      <th>102</th>
      <td>DOE-0103</td>
      <td>C01</td>
      <td>5.549958</td>
    </tr>
    <tr>
      <th>85</th>
      <td>DOE-0086</td>
      <td>C03</td>
      <td>5.325742</td>
    </tr>
    <tr>
      <th>293</th>
      <td>DOE-0294</td>
      <td>C01</td>
      <td>5.232549</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Operating regimes by configuration


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>simulations</th>
      <th>mean_distillate_purity</th>
      <th>mean_bottoms_purity</th>
      <th>mean_condenser_duty</th>
      <th>mean_reboiler_duty</th>
      <th>mean_column_dp</th>
    </tr>
    <tr>
      <th>input_configuration_id</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>C01</th>
      <td>84</td>
      <td>0.781315</td>
      <td>0.042281</td>
      <td>1632.607456</td>
      <td>-1575.882666</td>
      <td>5000.0</td>
    </tr>
    <tr>
      <th>C02</th>
      <td>84</td>
      <td>0.790040</td>
      <td>0.028320</td>
      <td>1646.652636</td>
      <td>-1596.807474</td>
      <td>5000.0</td>
    </tr>
    <tr>
      <th>C03</th>
      <td>83</td>
      <td>0.792283</td>
      <td>0.020466</td>
      <td>1652.934185</td>
      <td>-1596.772807</td>
      <td>5000.0</td>
    </tr>
    <tr>
      <th>C04</th>
      <td>83</td>
      <td>0.798052</td>
      <td>0.014794</td>
      <td>1653.987970</td>
      <td>-1589.350496</td>
      <td>5000.0</td>
    </tr>
    <tr>
      <th>C05</th>
      <td>83</td>
      <td>0.799072</td>
      <td>0.013782</td>
      <td>1640.953121</td>
      <td>-1585.963732</td>
      <td>5000.0</td>
    </tr>
    <tr>
      <th>C06</th>
      <td>83</td>
      <td>0.799046</td>
      <td>0.012322</td>
      <td>1632.976453</td>
      <td>-1556.805226</td>
      <td>5000.0</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## 07 Feature Engineering and ML Readiness

# 07 — Feature Engineering and ML Readiness


```text
Shape: (500, 42)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Baseline predictive inputs


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>count</th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>25%</th>
      <th>50%</th>
      <th>75%</th>
      <th>max</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>500.0</td>
      <td>80.066955</td>
      <td>11.570282</td>
      <td>60.029262</td>
      <td>70.008221</td>
      <td>80.136882</td>
      <td>90.048054</td>
      <td>99.934220</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>500.0</td>
      <td>1.000479</td>
      <td>0.115537</td>
      <td>0.800407</td>
      <td>0.901241</td>
      <td>1.000136</td>
      <td>1.100908</td>
      <td>1.199719</td>
    </tr>
    <tr>
      <th>input_feed_flow_kmol_h</th>
      <td>500.0</td>
      <td>100.000000</td>
      <td>0.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>500.0</td>
      <td>0.499820</td>
      <td>0.057626</td>
      <td>0.400208</td>
      <td>0.449959</td>
      <td>0.499741</td>
      <td>0.549541</td>
      <td>0.599237</td>
    </tr>
    <tr>
      <th>input_feed_toluene_fraction</th>
      <td>500.0</td>
      <td>0.500180</td>
      <td>0.057626</td>
      <td>0.400763</td>
      <td>0.450459</td>
      <td>0.500259</td>
      <td>0.550041</td>
      <td>0.599792</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>500.0</td>
      <td>2.000532</td>
      <td>0.289529</td>
      <td>1.501089</td>
      <td>1.749691</td>
      <td>1.999765</td>
      <td>2.251801</td>
      <td>2.498408</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>500.0</td>
      <td>37.496383</td>
      <td>7.215771</td>
      <td>25.018067</td>
      <td>31.324906</td>
      <td>37.513501</td>
      <td>43.696700</td>
      <td>49.954765</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>500.0</td>
      <td>14.984000</td>
      <td>3.422158</td>
      <td>10.000000</td>
      <td>12.000000</td>
      <td>14.000000</td>
      <td>18.000000</td>
      <td>20.000000</td>
    </tr>
    <tr>
      <th>input_feed_stage</th>
      <td>500.0</td>
      <td>7.492000</td>
      <td>1.711079</td>
      <td>5.000000</td>
      <td>6.000000</td>
      <td>7.000000</td>
      <td>9.000000</td>
      <td>10.000000</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Derived feature candidates


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>count</th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>25%</th>
      <th>50%</th>
      <th>75%</th>
      <th>max</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>500.0</td>
      <td>80.066955</td>
      <td>11.570282</td>
      <td>60.029262</td>
      <td>70.008221</td>
      <td>80.136882</td>
      <td>90.048054</td>
      <td>99.934220</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>500.0</td>
      <td>1.000479</td>
      <td>0.115537</td>
      <td>0.800407</td>
      <td>0.901241</td>
      <td>1.000136</td>
      <td>1.100908</td>
      <td>1.199719</td>
    </tr>
    <tr>
      <th>input_feed_flow_kmol_h</th>
      <td>500.0</td>
      <td>100.000000</td>
      <td>0.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
      <td>100.000000</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>500.0</td>
      <td>0.499820</td>
      <td>0.057626</td>
      <td>0.400208</td>
      <td>0.449959</td>
      <td>0.499741</td>
      <td>0.549541</td>
      <td>0.599237</td>
    </tr>
    <tr>
      <th>input_feed_toluene_fraction</th>
      <td>500.0</td>
      <td>0.500180</td>
      <td>0.057626</td>
      <td>0.400763</td>
      <td>0.450459</td>
      <td>0.500259</td>
      <td>0.550041</td>
      <td>0.599792</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>500.0</td>
      <td>2.000532</td>
      <td>0.289529</td>
      <td>1.501089</td>
      <td>1.749691</td>
      <td>1.999765</td>
      <td>2.251801</td>
      <td>2.498408</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>500.0</td>
      <td>37.496383</td>
      <td>7.215771</td>
      <td>25.018067</td>
      <td>31.324906</td>
      <td>37.513501</td>
      <td>43.696700</td>
      <td>49.954765</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>500.0</td>
      <td>14.984000</td>
      <td>3.422158</td>
      <td>10.000000</td>
      <td>12.000000</td>
      <td>14.000000</td>
      <td>18.000000</td>
      <td>20.000000</td>
    </tr>
    <tr>
      <th>input_feed_stage</th>
      <td>500.0</td>
      <td>7.492000</td>
      <td>1.711079</td>
      <td>5.000000</td>
      <td>6.000000</td>
      <td>7.000000</td>
      <td>9.000000</td>
      <td>10.000000</td>
    </tr>
    <tr>
      <th>feed_benzene_to_toluene_ratio</th>
      <td>500.0</td>
      <td>1.026428</td>
      <td>0.237415</td>
      <td>0.667245</td>
      <td>0.818046</td>
      <td>0.998963</td>
      <td>1.219958</td>
      <td>1.495238</td>
    </tr>
    <tr>
      <th>reflux_bottoms_interaction</th>
      <td>500.0</td>
      <td>74.994665</td>
      <td>18.088262</td>
      <td>37.939222</td>
      <td>61.463768</td>
      <td>73.650496</td>
      <td>87.478336</td>
      <td>121.376745</td>
    </tr>
    <tr>
      <th>feed_temperature_pressure_interaction</th>
      <td>500.0</td>
      <td>80.104054</td>
      <td>14.881076</td>
      <td>50.194703</td>
      <td>69.122806</td>
      <td>78.764911</td>
      <td>90.541106</td>
      <td>117.770611</td>
    </tr>
    <tr>
      <th>reflux_per_stage</th>
      <td>500.0</td>
      <td>0.141102</td>
      <td>0.039792</td>
      <td>0.075755</td>
      <td>0.110105</td>
      <td>0.134017</td>
      <td>0.167001</td>
      <td>0.249660</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Feature correlation and redundancy


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>input_feed_temperature_C</th>
      <th>input_feed_pressure_bar</th>
      <th>input_feed_flow_kmol_h</th>
      <th>input_feed_benzene_fraction</th>
      <th>input_feed_toluene_fraction</th>
      <th>input_reflux_ratio</th>
      <th>input_bottoms_rate_kmol_h</th>
      <th>input_num_stages</th>
      <th>input_feed_stage</th>
      <th>feed_benzene_to_toluene_ratio</th>
      <th>reflux_bottoms_interaction</th>
      <th>feed_temperature_pressure_interaction</th>
      <th>reflux_per_stage</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>1.000</td>
      <td>-0.001</td>
      <td>NaN</td>
      <td>0.000</td>
      <td>-0.000</td>
      <td>0.007</td>
      <td>0.006</td>
      <td>0.014</td>
      <td>0.014</td>
      <td>-0.000</td>
      <td>0.011</td>
      <td>0.777</td>
      <td>-0.013</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>-0.001</td>
      <td>1.000</td>
      <td>NaN</td>
      <td>-0.004</td>
      <td>0.004</td>
      <td>-0.001</td>
      <td>0.005</td>
      <td>0.001</td>
      <td>0.001</td>
      <td>-0.003</td>
      <td>0.003</td>
      <td>0.622</td>
      <td>-0.002</td>
    </tr>
    <tr>
      <th>input_feed_flow_kmol_h</th>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>0.000</td>
      <td>-0.004</td>
      <td>NaN</td>
      <td>1.000</td>
      <td>-1.000</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.001</td>
      <td>-0.001</td>
      <td>0.995</td>
      <td>0.000</td>
      <td>-0.004</td>
      <td>-0.000</td>
    </tr>
    <tr>
      <th>input_feed_toluene_fraction</th>
      <td>-0.000</td>
      <td>0.004</td>
      <td>NaN</td>
      <td>-1.000</td>
      <td>1.000</td>
      <td>0.005</td>
      <td>-0.005</td>
      <td>0.001</td>
      <td>0.001</td>
      <td>-0.995</td>
      <td>-0.000</td>
      <td>0.004</td>
      <td>0.000</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>0.007</td>
      <td>-0.001</td>
      <td>NaN</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>1.000</td>
      <td>-0.009</td>
      <td>-0.001</td>
      <td>-0.001</td>
      <td>-0.005</td>
      <td>0.593</td>
      <td>0.004</td>
      <td>0.506</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>0.006</td>
      <td>0.005</td>
      <td>NaN</td>
      <td>0.005</td>
      <td>-0.005</td>
      <td>-0.009</td>
      <td>1.000</td>
      <td>-0.006</td>
      <td>-0.006</td>
      <td>0.005</td>
      <td>0.792</td>
      <td>0.007</td>
      <td>0.002</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>0.014</td>
      <td>0.001</td>
      <td>NaN</td>
      <td>-0.001</td>
      <td>0.001</td>
      <td>-0.001</td>
      <td>-0.006</td>
      <td>1.000</td>
      <td>1.000</td>
      <td>-0.001</td>
      <td>-0.007</td>
      <td>0.011</td>
      <td>-0.837</td>
    </tr>
    <tr>
      <th>input_feed_stage</th>
      <td>0.014</td>
      <td>0.001</td>
      <td>NaN</td>
      <td>-0.001</td>
      <td>0.001</td>
      <td>-0.001</td>
      <td>-0.006</td>
      <td>1.000</td>
      <td>1.000</td>
      <td>-0.001</td>
      <td>-0.007</td>
      <td>0.011</td>
      <td>-0.837</td>
    </tr>
    <tr>
      <th>feed_benzene_to_toluene_ratio</th>
      <td>-0.000</td>
      <td>-0.003</td>
      <td>NaN</td>
      <td>0.995</td>
      <td>-0.995</td>
      <td>-0.005</td>
      <td>0.005</td>
      <td>-0.001</td>
      <td>-0.001</td>
      <td>1.000</td>
      <td>0.001</td>
      <td>-0.004</td>
      <td>-0.000</td>
    </tr>
    <tr>
      <th>reflux_bottoms_interaction</th>
      <td>0.011</td>
      <td>0.003</td>
      <td>NaN</td>
      <td>0.000</td>
      <td>-0.000</td>
      <td>0.593</td>
      <td>0.792</td>
      <td>-0.007</td>
      <td>-0.007</td>
      <td>0.001</td>
      <td>1.000</td>
      <td>0.010</td>
      <td>0.306</td>
    </tr>
    <tr>
      <th>feed_temperature_pressure_interaction</th>
      <td>0.777</td>
      <td>0.622</td>
      <td>NaN</td>
      <td>-0.004</td>
      <td>0.004</td>
      <td>0.004</td>
      <td>0.007</td>
      <td>0.011</td>
      <td>0.011</td>
      <td>-0.004</td>
      <td>0.010</td>
      <td>1.000</td>
      <td>-0.011</td>
    </tr>
    <tr>
      <th>reflux_per_stage</th>
      <td>-0.013</td>
      <td>-0.002</td>
      <td>NaN</td>
      <td>-0.000</td>
      <td>0.000</td>
      <td>0.506</td>
      <td>0.002</td>
      <td>-0.837</td>
      <td>-0.837</td>
      <td>-0.000</td>
      <td>0.306</td>
      <td>-0.011</td>
      <td>1.000</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.


```text
<Figure size 1200x1000 with 2 Axes>
```


#### Figure: 07 Feature Engineering And Ml Readiness Feature Correlation And Redundancy Cell09 Candidate Feature Correlation

![07 Feature Engineering And Ml Readiness Feature Correlation And Redundancy Cell09 Candidate Feature Correlation](figures/07_feature_engineering_and_ml_readiness_feature_correlation_and_redundancy_cell09_candidate_feature_correlation.png)

## Mutual information with targets


```text
distillate_benzene_purity
```



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>mutual_information</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>0.455756</td>
    </tr>
    <tr>
      <th>input_feed_toluene_fraction</th>
      <td>0.455756</td>
    </tr>
    <tr>
      <th>feed_benzene_to_toluene_ratio</th>
      <td>0.446334</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>0.312085</td>
    </tr>
    <tr>
      <th>reflux_bottoms_interaction</th>
      <td>0.156204</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>0.035143</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>0.006981</td>
    </tr>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_flow_kmol_h</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_stage</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>feed_temperature_pressure_interaction</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>reflux_per_stage</th>
      <td>0.000000</td>
    </tr>
  </tbody>
</table>
</div>



```text
bottoms_benzene_purity
```



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>mutual_information</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_feed_stage</th>
      <td>0.473933</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>0.473282</td>
    </tr>
    <tr>
      <th>reflux_per_stage</th>
      <td>0.184231</td>
    </tr>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>0.126324</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>0.098990</td>
    </tr>
    <tr>
      <th>input_feed_toluene_fraction</th>
      <td>0.098990</td>
    </tr>
    <tr>
      <th>feed_benzene_to_toluene_ratio</th>
      <td>0.088681</td>
    </tr>
    <tr>
      <th>reflux_bottoms_interaction</th>
      <td>0.050613</td>
    </tr>
    <tr>
      <th>feed_temperature_pressure_interaction</th>
      <td>0.016249</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>0.000216</td>
    </tr>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_flow_kmol_h</th>
      <td>0.000000</td>
    </tr>
  </tbody>
</table>
</div>



```text
condenser_duty_kW
```



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>mutual_information</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>0.437647</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>0.133402</td>
    </tr>
    <tr>
      <th>reflux_bottoms_interaction</th>
      <td>0.097428</td>
    </tr>
    <tr>
      <th>reflux_per_stage</th>
      <td>0.064421</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>0.021303</td>
    </tr>
    <tr>
      <th>input_feed_stage</th>
      <td>0.013748</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>0.013120</td>
    </tr>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_flow_kmol_h</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_toluene_fraction</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>feed_benzene_to_toluene_ratio</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>feed_temperature_pressure_interaction</th>
      <td>0.000000</td>
    </tr>
  </tbody>
</table>
</div>



```text
reboiler_duty_kW
```



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>mutual_information</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>input_bottoms_rate_kmol_h</th>
      <td>0.336158</td>
    </tr>
    <tr>
      <th>input_reflux_ratio</th>
      <td>0.207121</td>
    </tr>
    <tr>
      <th>input_feed_temperature_C</th>
      <td>0.199019</td>
    </tr>
    <tr>
      <th>feed_temperature_pressure_interaction</th>
      <td>0.058338</td>
    </tr>
    <tr>
      <th>reflux_bottoms_interaction</th>
      <td>0.041755</td>
    </tr>
    <tr>
      <th>input_feed_pressure_bar</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_flow_kmol_h</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_benzene_fraction</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_toluene_fraction</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_num_stages</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>input_feed_stage</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>feed_benzene_to_toluene_ratio</th>
      <td>0.000000</td>
    </tr>
    <tr>
      <th>reflux_per_stage</th>
      <td>0.000000</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Mutual information screens for nonlinear dependence missed by correlations. It is useful for prioritization, not a substitute for cross-validated feature selection.

## Leakage audit


```text
Columns excluded from predictive input design:
['feed_temperature_C_actual', 'feed_pressure_bar_actual', 'feed_flow_kmol_h_actual', 'feed_benzene_fraction_actual', 'feed_toluene_fraction_actual', 'num_stages_actual', 'feed_stage_actual', 'reflux_ratio_actual', 'reflux_realization_error', 'absolute_material_balance_error_kmol_h', 'relative_material_balance_error']
```


**Crux of this analysis:**

Crux: This is a deployment constraint. Any feature unavailable before the simulation runs belongs to analysis or diagnostics, not to the predictive input matrix.

## Baseline ML tables


```text
X shape: (500, 9)
y shape: (500, 4)
Missing X: 0
Missing y: 0
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## 08 EDA Synthesis and Modeling Decisions

# 08 — EDA Synthesis and Modeling Decisions


```text
Shape: (500, 42)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Dataset facts


```text
Rows: 500
Columns: 42
Configurations: 6
Stage values: [np.int64(10), np.int64(12), np.int64(14), np.int64(16), np.int64(18), np.int64(20)]
Feed-stage values: [np.int64(5), np.int64(6), np.int64(7), np.int64(8), np.int64(9), np.int64(10)]
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Target scale and variability


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>count</th>
      <th>mean</th>
      <th>std</th>
      <th>min</th>
      <th>25%</th>
      <th>50%</th>
      <th>75%</th>
      <th>max</th>
      <th>skewness</th>
      <th>cv_percent</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>distillate_benzene_purity</th>
      <td>500.0</td>
      <td>0.793271</td>
      <td>0.114566</td>
      <td>0.547035</td>
      <td>0.710005</td>
      <td>0.791308</td>
      <td>0.882585</td>
      <td>0.999055</td>
      <td>-0.030006</td>
      <td>14.442287</td>
    </tr>
    <tr>
      <th>bottoms_benzene_purity</th>
      <td>500.0</td>
      <td>0.022047</td>
      <td>0.036452</td>
      <td>0.000231</td>
      <td>0.002436</td>
      <td>0.007208</td>
      <td>0.024666</td>
      <td>0.232134</td>
      <td>2.926136</td>
      <td>165.338534</td>
    </tr>
    <tr>
      <th>condenser_duty_kW</th>
      <td>500.0</td>
      <td>1643.337082</td>
      <td>265.534657</td>
      <td>1118.000223</td>
      <td>1441.052688</td>
      <td>1631.773478</td>
      <td>1833.729128</td>
      <td>2353.258724</td>
      <td>0.235824</td>
      <td>16.158259</td>
    </tr>
    <tr>
      <th>reboiler_duty_kW</th>
      <td>500.0</td>
      <td>-1583.608059</td>
      <td>409.110949</td>
      <td>-2425.090659</td>
      <td>-1862.585101</td>
      <td>-1639.302046</td>
      <td>-1395.746767</td>
      <td>-217.204813</td>
      <td>0.810585</td>
      <td>25.834104</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Strongest linear relationships


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>input</th>
      <th>target</th>
      <th>pearson</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>18</th>
      <td>input_bottoms_rate_kmol_h</td>
      <td>condenser_duty_kW</td>
      <td>-0.795648</td>
    </tr>
    <tr>
      <th>8</th>
      <td>input_feed_benzene_fraction</td>
      <td>distillate_benzene_purity</td>
      <td>0.719877</td>
    </tr>
    <tr>
      <th>16</th>
      <td>input_bottoms_rate_kmol_h</td>
      <td>distillate_benzene_purity</td>
      <td>0.676220</td>
    </tr>
    <tr>
      <th>14</th>
      <td>input_reflux_ratio</td>
      <td>condenser_duty_kW</td>
      <td>0.601557</td>
    </tr>
    <tr>
      <th>3</th>
      <td>input_feed_temperature_C</td>
      <td>reboiler_duty_kW</td>
      <td>0.526171</td>
    </tr>
    <tr>
      <th>19</th>
      <td>input_bottoms_rate_kmol_h</td>
      <td>reboiler_duty_kW</td>
      <td>0.517485</td>
    </tr>
    <tr>
      <th>17</th>
      <td>input_bottoms_rate_kmol_h</td>
      <td>bottoms_benzene_purity</td>
      <td>0.498570</td>
    </tr>
    <tr>
      <th>15</th>
      <td>input_reflux_ratio</td>
      <td>reboiler_duty_kW</td>
      <td>-0.400435</td>
    </tr>
    <tr>
      <th>9</th>
      <td>input_feed_benzene_fraction</td>
      <td>bottoms_benzene_purity</td>
      <td>0.375797</td>
    </tr>
    <tr>
      <th>21</th>
      <td>input_num_stages</td>
      <td>bottoms_benzene_purity</td>
      <td>-0.267382</td>
    </tr>
    <tr>
      <th>7</th>
      <td>input_feed_pressure_bar</td>
      <td>reboiler_duty_kW</td>
      <td>-0.194434</td>
    </tr>
    <tr>
      <th>11</th>
      <td>input_feed_benzene_fraction</td>
      <td>reboiler_duty_kW</td>
      <td>0.157126</td>
    </tr>
    <tr>
      <th>13</th>
      <td>input_reflux_ratio</td>
      <td>bottoms_benzene_purity</td>
      <td>-0.135861</td>
    </tr>
    <tr>
      <th>1</th>
      <td>input_feed_temperature_C</td>
      <td>bottoms_benzene_purity</td>
      <td>0.134364</td>
    </tr>
    <tr>
      <th>10</th>
      <td>input_feed_benzene_fraction</td>
      <td>condenser_duty_kW</td>
      <td>-0.087653</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Configuration effects


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>distillate_benzene_purity</th>
      <th>bottoms_benzene_purity</th>
      <th>condenser_duty_kW</th>
      <th>reboiler_duty_kW</th>
    </tr>
    <tr>
      <th>input_configuration_id</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>C01</th>
      <td>0.781315</td>
      <td>0.042281</td>
      <td>1632.607456</td>
      <td>-1575.882666</td>
    </tr>
    <tr>
      <th>C02</th>
      <td>0.790040</td>
      <td>0.028320</td>
      <td>1646.652636</td>
      <td>-1596.807474</td>
    </tr>
    <tr>
      <th>C03</th>
      <td>0.792283</td>
      <td>0.020466</td>
      <td>1652.934185</td>
      <td>-1596.772807</td>
    </tr>
    <tr>
      <th>C04</th>
      <td>0.798052</td>
      <td>0.014794</td>
      <td>1653.987970</td>
      <td>-1589.350496</td>
    </tr>
    <tr>
      <th>C05</th>
      <td>0.799072</td>
      <td>0.013782</td>
      <td>1640.953121</td>
      <td>-1585.963732</td>
    </tr>
    <tr>
      <th>C06</th>
      <td>0.799046</td>
      <td>0.012322</td>
      <td>1632.976453</td>
      <td>-1556.805226</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Modeling implications to carry forward


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>area</th>
      <th>decision</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>Discrete structure</td>
      <td>num_stages and feed_stage remain structural/di...</td>
    </tr>
    <tr>
      <th>1</th>
      <td>Configuration effects</td>
      <td>evaluate models with explicit structural input...</td>
    </tr>
    <tr>
      <th>2</th>
      <td>Nonlinearity</td>
      <td>compare linear baselines with nonlinear tree/b...</td>
    </tr>
    <tr>
      <th>3</th>
      <td>Interactions</td>
      <td>retain interaction candidates for ablation rat...</td>
    </tr>
    <tr>
      <th>4</th>
      <td>Scaling</td>
      <td>scale continuous predictors for distance-based...</td>
    </tr>
    <tr>
      <th>5</th>
      <td>Targets</td>
      <td>evaluate each target separately and also asses...</td>
    </tr>
    <tr>
      <th>6</th>
      <td>Leakage</td>
      <td>actual simulation outputs, solver diagnostics,...</td>
    </tr>
    <tr>
      <th>7</th>
      <td>Validation</td>
      <td>the independent 125-point validation set remai...</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Report-ready EDA artifact list


```text
01. Dataset audit and provenance table
02. Input distribution plots
03. Target distribution plots
04. Configuration balance chart
05. Pearson correlation heatmap
06. Spearman correlation heatmap
07. Input pairwise coverage matrix
08. Input-output relationship tables
09. Configuration-specific response plots
10. Interaction plots
11. Physics consistency tables
12. Outlier screening table
13. Feature correlation heatmap
14. Mutual-information rankings
15. ML leakage audit
16. Final modeling decisions
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## 09 Generate Clean and ML Ready Artifacts

# 09 — Generate Clean and ML-Ready Development Artifacts

Creates the clean development dataset, baseline ML inputs, engineered ML inputs, targets, and an artifact manifest from the verified 500-point development results.


```text
Project root: C:\Users\yashk\OneDrive\Desktop\DWSIM\DWSIM-ML-Surrogate
Source: C:\Users\yashk\OneDrive\Desktop\DWSIM\DWSIM-ML-Surrogate\data\raw\development_doe_results.csv
Output: C:\Users\yashk\OneDrive\Desktop\DWSIM\DWSIM-ML-Surrogate\data\clean\ml_ready
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.


```text
Shape: (500, 42)
```



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>input_run_id</th>
      <th>timestamp_utc</th>
      <th>input_feed_temperature_C</th>
      <th>input_feed_pressure_bar</th>
      <th>input_feed_flow_kmol_h</th>
      <th>input_feed_benzene_fraction</th>
      <th>input_feed_toluene_fraction</th>
      <th>input_reflux_ratio</th>
      <th>input_bottoms_rate_kmol_h</th>
      <th>input_configuration_id</th>
      <th>...</th>
      <th>num_stages_actual</th>
      <th>feed_stage_actual</th>
      <th>reflux_ratio_actual</th>
      <th>reflux_realization_error</th>
      <th>column_pressure_drop_Pa</th>
      <th>condenser_duty_kW</th>
      <th>reboiler_duty_kW</th>
      <th>condenser_type</th>
      <th>absolute_material_balance_error_kmol_h</th>
      <th>relative_material_balance_error</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>DOE-0001</td>
      <td>2026-08-20T16:52:11.848680+00:00</td>
      <td>78.689396</td>
      <td>1.037163</td>
      <td>100.0</td>
      <td>0.412213</td>
      <td>0.587787</td>
      <td>2.270885</td>
      <td>46.766735</td>
      <td>C03</td>
      <td>...</td>
      <td>14</td>
      <td>7</td>
      <td>2.270885</td>
      <td>0.000000e+00</td>
      <td>5000.0</td>
      <td>1531.670825</td>
      <td>-1617.369471</td>
      <td>Total_Condenser</td>
      <td>4.263256e-14</td>
      <td>4.263256e-16</td>
    </tr>
    <tr>
      <th>1</th>
      <td>DOE-0002</td>
      <td>2026-08-20T16:52:13.253261+00:00</td>
      <td>84.806736</td>
      <td>0.909434</td>
      <td>100.0</td>
      <td>0.588642</td>
      <td>0.411358</td>
      <td>1.721330</td>
      <td>35.656803</td>
      <td>C04</td>
      <td>...</td>
      <td>16</td>
      <td>8</td>
      <td>1.721330</td>
      <td>0.000000e+00</td>
      <td>5000.0</td>
      <td>1502.722172</td>
      <td>-1539.023701</td>
      <td>Total_Condenser</td>
      <td>7.815970e-14</td>
      <td>7.815970e-16</td>
    </tr>
    <tr>
      <th>2</th>
      <td>DOE-0003</td>
      <td>2026-08-20T16:52:14.954386+00:00</td>
      <td>92.001492</td>
      <td>1.185816</td>
      <td>100.0</td>
      <td>0.453913</td>
      <td>0.546087</td>
      <td>2.163218</td>
      <td>30.049263</td>
      <td>C06</td>
      <td>...</td>
      <td>20</td>
      <td>10</td>
      <td>2.163218</td>
      <td>0.000000e+00</td>
      <td>5000.0</td>
      <td>1979.406889</td>
      <td>-1994.767850</td>
      <td>Total_Condenser</td>
      <td>1.918465e-13</td>
      <td>1.918465e-15</td>
    </tr>
    <tr>
      <th>3</th>
      <td>DOE-0004</td>
      <td>2026-08-20T16:52:16.131443+00:00</td>
      <td>65.869639</td>
      <td>0.861215</td>
      <td>100.0</td>
      <td>0.546747</td>
      <td>0.453253</td>
      <td>1.828996</td>
      <td>37.542839</td>
      <td>C02</td>
      <td>...</td>
      <td>12</td>
      <td>6</td>
      <td>1.828996</td>
      <td>0.000000e+00</td>
      <td>5000.0</td>
      <td>1529.854240</td>
      <td>-1648.846499</td>
      <td>Total_Condenser</td>
      <td>7.815970e-14</td>
      <td>7.815970e-16</td>
    </tr>
    <tr>
      <th>4</th>
      <td>DOE-0005</td>
      <td>2026-08-20T16:52:17.375757+00:00</td>
      <td>60.918806</td>
      <td>1.133304</td>
      <td>100.0</td>
      <td>0.567029</td>
      <td>0.432971</td>
      <td>1.937851</td>
      <td>42.940881</td>
      <td>C02</td>
      <td>...</td>
      <td>12</td>
      <td>6</td>
      <td>1.937851</td>
      <td>4.440892e-16</td>
      <td>5000.0</td>
      <td>1425.845007</td>
      <td>-1564.113426</td>
      <td>Total_Condenser</td>
      <td>7.105427e-15</td>
      <td>7.105427e-17</td>
    </tr>
  </tbody>
</table>
<p>5 rows × 42 columns</p>
</div>


## Define predictive inputs and targets


```text
Baseline features: 9
Targets: 4
Required columns: 16
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Development dataset integrity checks


```text
500_rows                    True
unique_run_ids              True
no_duplicate_rows           True
no_missing_ml_values        True
finite_ml_values            True
all_converged               True
N_NF_coupling               True
feed_composition_closure    True
Name: passed, dtype: bool
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Create clean development artifact


```text
development_clean: (500, 31)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Create baseline ML inputs and targets


```text
X: (500, 9)
y: (500, 4)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Create engineered feature candidate artifact


```text
Engineered X: (500, 13)
```



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>input_feed_temperature_C</th>
      <th>input_feed_pressure_bar</th>
      <th>input_feed_flow_kmol_h</th>
      <th>input_feed_benzene_fraction</th>
      <th>input_feed_toluene_fraction</th>
      <th>input_reflux_ratio</th>
      <th>input_bottoms_rate_kmol_h</th>
      <th>input_num_stages</th>
      <th>input_feed_stage</th>
      <th>feed_benzene_to_toluene_ratio</th>
      <th>reflux_bottoms_interaction</th>
      <th>feed_temperature_pressure_interaction</th>
      <th>reflux_per_stage</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>78.689396</td>
      <td>1.037163</td>
      <td>100.0</td>
      <td>0.412213</td>
      <td>0.587787</td>
      <td>2.270885</td>
      <td>46.766735</td>
      <td>14</td>
      <td>7</td>
      <td>0.701296</td>
      <td>106.201883</td>
      <td>81.613716</td>
      <td>0.162206</td>
    </tr>
    <tr>
      <th>1</th>
      <td>84.806736</td>
      <td>0.909434</td>
      <td>100.0</td>
      <td>0.588642</td>
      <td>0.411358</td>
      <td>1.721330</td>
      <td>35.656803</td>
      <td>16</td>
      <td>8</td>
      <td>1.430973</td>
      <td>61.377121</td>
      <td>77.126105</td>
      <td>0.107583</td>
    </tr>
    <tr>
      <th>2</th>
      <td>92.001492</td>
      <td>1.185816</td>
      <td>100.0</td>
      <td>0.453913</td>
      <td>0.546087</td>
      <td>2.163218</td>
      <td>30.049263</td>
      <td>20</td>
      <td>10</td>
      <td>0.831212</td>
      <td>65.003101</td>
      <td>109.096861</td>
      <td>0.108161</td>
    </tr>
    <tr>
      <th>3</th>
      <td>65.869639</td>
      <td>0.861215</td>
      <td>100.0</td>
      <td>0.546747</td>
      <td>0.453253</td>
      <td>1.828996</td>
      <td>37.542839</td>
      <td>12</td>
      <td>6</td>
      <td>1.206272</td>
      <td>68.665687</td>
      <td>56.727933</td>
      <td>0.152416</td>
    </tr>
    <tr>
      <th>4</th>
      <td>60.918806</td>
      <td>1.133304</td>
      <td>100.0</td>
      <td>0.567029</td>
      <td>0.432971</td>
      <td>1.937851</td>
      <td>42.940881</td>
      <td>12</td>
      <td>6</td>
      <td>1.309621</td>
      <td>83.213050</td>
      <td>69.039553</td>
      <td>0.161488</td>
    </tr>
  </tbody>
</table>
</div>


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Verify artifact alignment


```text
Artifact alignment checks passed.
Clean: (500, 31)
Baseline X: (500, 9)
Engineered X: (500, 13)
Targets y: (500, 4)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Create artifact manifest


```text
ARTIFACT VERIFICATION PASSED

Clean: (500, 31)
Baseline X: (500, 9)
Engineered X: (500, 13)
Targets y: (500, 4)
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Final artifact summary


```text
Manifest: C:\Users\yashk\OneDrive\Desktop\DWSIM\DWSIM-ML-Surrogate\data\clean\ml_ready\ml_artifact_manifest.json
```


**Crux of this analysis:**

Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made.

## Figure Inventory

The report build produced **27 standalone figures** in `EDA/figures/`. Each figure is placed beside the table or analysis step that produced it above. Filenames include the source notebook, analysis section, cell number, and plot title where available.

## Reproduction

```powershell
python EDA/scripts/build_eda_report.py
```
