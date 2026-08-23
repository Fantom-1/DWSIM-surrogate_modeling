from pathlib import Path
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold


MODEL_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODEL_DIR.parent
DATA_DIR = PROJECT_ROOT / "data" / "clean" / "ml_ready"
RESULTS_DIR = MODEL_DIR / "results"
FIGURES_DIR = MODEL_DIR / "figures"
MODEL_ROOT = PROJECT_ROOT / "models" / "development"
GPR_DIR = MODEL_ROOT / "gpr_target_specific"

FEATURES = [
    "input_feed_temperature_C", "input_feed_pressure_bar",
    "input_feed_benzene_fraction", "input_reflux_ratio",
    "input_bottoms_rate_kmol_h", "input_num_stages", "input_feed_stage",
]
TARGETS = [
    "distillate_benzene_purity", "bottoms_benzene_purity",
    "condenser_duty_kW", "reboiler_duty_kW",
]
CONFIG_MAP = {(10, 5): "C01", (12, 6): "C02", (14, 7): "C03",
              (16, 8): "C04", (18, 9): "C05", (20, 10): "C06"}


def table(frame):
    view = frame.copy()
    header = "| " + " | ".join(str(column) for column in view.columns) + " |"
    divider = "| " + " | ".join(
        "---:" if pd.api.types.is_numeric_dtype(view[column]) else ":---"
        for column in view.columns
    ) + " |"
    rows = []
    for row in view.itertuples(index=False, name=None):
        values = [f"{value:.6g}" if isinstance(value, (float, np.floating)) else str(value)
                  for value in row]
        rows.append("| " + " | ".join(values) + " |")
    return "\n".join([header, divider, *rows])


def save_grid(name, title, plotter):
    fig, axes = plt.subplots(2, 2, figsize=(13, 10))
    plotter(axes.ravel())
    fig.suptitle(title, fontsize=15, y=1.01)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, dpi=180, bbox_inches="tight")
    plt.close(fig)


def configuration_results(X, Y, oof):
    configuration = [CONFIG_MAP[(stages, feed_stage)]
                     for stages, feed_stage in zip(X.input_num_stages, X.input_feed_stage)]
    rows = []
    for name in sorted(set(configuration)):
        mask = np.array(configuration) == name
        row = {"configuration": name, "samples": int(mask.sum())}
        for target in TARGETS:
            actual = Y.loc[mask, target]
            prediction = oof.loc[mask, target]
            row[f"{target}_MAE"] = mean_absolute_error(actual, prediction)
            row[f"{target}_RMSE"] = mean_squared_error(actual, prediction) ** 0.5
            row[f"{target}_R2"] = r2_score(actual, prediction)
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    X = pd.read_csv(DATA_DIR / "X_development_baseline.csv")[FEATURES]
    Y = pd.read_csv(DATA_DIR / "y_development.csv")[TARGETS]
    oof = pd.read_csv(GPR_DIR / "gpr_f0_7_oof_predictions.csv")[TARGETS]
    oof_std = pd.read_csv(GPR_DIR / "gpr_f0_7_oof_prediction_std.csv")[TARGETS]
    metrics = pd.read_csv(GPR_DIR / "gpr_f0_7_cv_metrics.csv")
    stability = pd.read_csv(GPR_DIR / "gpr_fold_stability.csv")
    overfitting = pd.read_csv(GPR_DIR / "gpr_train_vs_oof.csv")
    uncertainty = pd.read_csv(GPR_DIR / "gpr_uncertainty_summary.csv")
    calibration = pd.read_csv(GPR_DIR / "gpr_uncertainty_calibration.csv")
    comparison = pd.read_csv(GPR_DIR / "five_model_comparison.csv")
    manifest = json.loads((GPR_DIR / "gpr_manifest.json").read_text(encoding="utf-8"))
    cv = list(KFold(n_splits=5, shuffle=True, random_state=42).split(X))

    fold_rows = []
    for target in TARGETS:
        for fold, (_, valid_idx) in enumerate(cv, 1):
            actual, prediction = Y.loc[valid_idx, target], oof.loc[valid_idx, target]
            fold_rows.append({"target": target, "fold": fold,
                              "MAE": mean_absolute_error(actual, prediction),
                              "RMSE": mean_squared_error(actual, prediction) ** 0.5,
                              "R2": r2_score(actual, prediction)})
    fold_results = pd.DataFrame(fold_rows)
    configs = configuration_results(X, Y, oof)
    residual_summary = (Y - oof).describe().T.reset_index().rename(columns={"index": "target"})

    save_grid("23_gpr_oof_actual_vs_predicted.png", "GPR: Out-of-Fold Actual vs Predicted", lambda axes: [
        (ax.scatter(Y[target], oof[target], alpha=0.7),
         ax.plot([Y[target].min(), Y[target].max()], [Y[target].min(), Y[target].max()], "--"),
         ax.set_title(target), ax.set_xlabel("Actual"), ax.set_ylabel("OOF predicted"))
        for ax, target in zip(axes, TARGETS)])
    save_grid("24_gpr_oof_residuals.png", "GPR: Out-of-Fold Residuals vs Prediction", lambda axes: [
        (ax.scatter(oof[target], Y[target] - oof[target], alpha=0.7), ax.axhline(0, linestyle="--"),
         ax.set_title(target), ax.set_xlabel("OOF prediction"), ax.set_ylabel("Residual"))
        for ax, target in zip(axes, TARGETS)])
    save_grid("25_gpr_configuration_mae.png", "GPR: Out-of-Fold MAE by Configuration", lambda axes: [
        (ax.bar(configs.configuration, configs[f"{target}_MAE"]), ax.set_title(target),
         ax.set_xlabel("Configuration"), ax.set_ylabel("MAE"))
        for ax, target in zip(axes, TARGETS)])
    save_grid("26_gpr_predictive_uncertainty.png", "GPR: OOF Prediction Uncertainty", lambda axes: [
        (ax.scatter(oof_std[target], abs(Y[target] - oof[target]), alpha=0.7),
         ax.set_title(target), ax.set_xlabel("Prediction standard deviation"),
         ax.set_ylabel("Absolute error")) for ax, target in zip(axes, TARGETS)])
    save_grid("27_gpr_residual_histograms.png", "GPR: Out-of-Fold Residual Distributions", lambda axes: [
        (ax.hist(Y[target] - oof[target], bins=25), ax.axvline(0, linestyle="--"),
         ax.set_title(target), ax.set_xlabel("Residual"), ax.set_ylabel("Frequency"))
        for ax, target in zip(axes, TARGETS)])

    grid_size = len(manifest["kernel_candidates"]) * len(manifest["alpha_candidates"])
    report = [
        "# Gaussian Process Regression Target-Specific SME Report\n",
        "## 1. Executive Summary\n",
        "This report documents the executed results in `07.ipynb`. Four target-specific Gaussian Process Regression (GPR) pipelines use seven baseline process inputs and five-fold shuffled out-of-fold validation on 500 development samples. No independent validation set was used.\n",
        "GPR is highly accurate for distillate benzene purity and condenser duty, while bottoms purity and especially reboiler duty retain materially larger error. The model also provides predictive standard deviations, making it useful for screening uncertain operating regions.\n",
        "## 2. Dataset and Experimental Design\n",
        f"- Inputs: 7 baseline features: `{', '.join(FEATURES)}`.\n- Targets: `{', '.join(TARGETS)}`.\n- Samples: {len(X)}.\n- Validation: five fixed shuffled K-fold splits, random state 42; 400 training and 100 validation rows per fold.\n- Pipeline: `StandardScaler` followed by `GaussianProcessRegressor(normalize_y=True)`.\n- Tuning: `GridSearchCV`, RMSE scoring, {grid_size} kernel/alpha combinations per target and {grid_size * 5 * 4} total CV fits.\n- Independent validation: not used.\n",
        "Interpretation: scaling is fitted within each training fold, and OOF predictions are generated for rows excluded from their fold-specific fit. Results therefore estimate performance within the development domain, not final production generalization.\n",
        "## 3. Tuned Out-of-Fold Performance\n" + table(metrics) + "\n",
        "Interpretation: distillate purity and condenser duty have the strongest pooled scores. Bottoms purity is weaker but still useful for development screening. Reboiler duty has the highest normalized error and should drive further validation work.\n",
        "## 4. Selected Kernels and Noise Parameters\n" + table(pd.DataFrame([{"target": target, "best_parameters": manifest["best_parameters"][target]} for target in TARGETS])) + "\n",
        "Interpretation: the selected kernels are Matern variants, allowing less-smooth response surfaces than an RBF kernel. The `alpha` value acts as a noise/jitter term and differs by target, reflecting different residual structure and numerical requirements.\n",
        "## 5. Fold Stability\n### Fold-level results\n" + table(fold_results) + "\n### Persisted stability summary\n" + table(stability) + "\n",
        "Interpretation: fold standard deviations show sensitivity to the held-out split. Reboiler duty has the greatest uncertainty in its aggregate score, while condenser duty is comparatively stable.\n",
        "## 6. Overfitting Diagnostics\n" + table(overfitting) + "\n",
        "Interpretation: the train-to-OOF R2 gap identifies loss of fit on held-out rows. Bottoms purity and reboiler duty have the largest gaps and deserve closer inspection before deployment.\n",
        "## 7. Comparison Across Five Model Families\n" + table(comparison) + "\n",
        "Interpretation: the persisted leaders identify the strongest development candidate by R2 and RMSE. This is a common-domain screening comparison, not an independent benchmark.\n",
        "## 8. Configuration-Wise OOF Results\n" + table(configs) + "\n",
        "Interpretation: configuration-level results expose local weaknesses hidden by pooled metrics. C06 is expected to be reviewed closely because it represents the largest stage/feed-stage setting and can show different response behavior.\n",
        "## 9. Predictive Uncertainty\n### Uncertainty summary\n" + table(uncertainty) + "\n### Error-to-uncertainty calibration\n" + table(calibration) + "\n",
        "Interpretation: prediction standard deviation is an epistemic uncertainty signal from the fitted GPR. Its correlation with absolute OOF error is a useful calibration check, but it is not a guarantee of safe extrapolation.\n",
        "## 10. Residual Diagnostics\n" + table(residual_summary) + "\n",
        "Interpretation: residual means and medians indicate average bias, while spread and extremes identify difficult cases. Residual structure, configuration bands, or widening spread should be investigated before using the surrogate for optimization.\n",
        "## 11. Saved Figures\n",
    ]
    figures = [
        ("23_gpr_oof_actual_vs_predicted.png", "OOF actual versus predicted"),
        ("24_gpr_oof_residuals.png", "OOF residuals versus prediction"),
        ("25_gpr_configuration_mae.png", "OOF MAE by configuration"),
        ("26_gpr_predictive_uncertainty.png", "OOF predictive uncertainty"),
        ("27_gpr_residual_histograms.png", "OOF residual distributions"),
    ]
    for name, description in figures:
        report.append(f"### {description.title()}\n![{description}](../figures/{name})\n\n")
    report.extend([
        "## 12. Final Model Record\n",
        "- Model family: `GaussianProcessRegressor`.\n- Feature set: F0_7 baseline inputs.\n- Target strategy: one pipeline per target.\n- Preprocessing: `StandardScaler`.\n- Cross-validation: shuffled five-fold KFold, random state 42, fixed folds.\n- Selection metric: RMSE.\n- Independent validation: false.\n- Convergence audit: warning observed; verified optimizer results should be reviewed.\n- Artifact status: development candidate, not final.\n",
        "## 13. Conclusions and Use Guidance\n",
        "Use GPR as a development surrogate with uncertainty-aware screening, especially for distillate purity and condenser duty. Treat reboiler duty and the weakest configurations cautiously. Before deployment, run the untouched validation DOE, audit convergence warnings, verify physical plausibility, and define an uncertainty or extrapolation rejection rule.\n",
    ])
    report_path = RESULTS_DIR / "07_GPR_Target_Specific_SME_Report.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote report: {report_path}")
    print("Wrote figures: " + ", ".join(name for name, _ in figures))


if __name__ == "__main__":
    main()