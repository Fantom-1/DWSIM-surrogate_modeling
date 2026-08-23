from pathlib import Path
import json
from math import prod

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold


MODEL_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODEL_DIR.parent
DATA_DIR = PROJECT_ROOT / "data" / "clean" / "ml_ready"
RESULTS_DIR = MODEL_DIR / "results"
FIGURES_DIR = MODEL_DIR / "figures"
MODEL_ROOT = PROJECT_ROOT / "models" / "development"
XGB_DIR = MODEL_ROOT / "xgboost_target_specific"
FIGURES_DIR.mkdir(exist_ok=True)

FEATURES = [
    "input_feed_temperature_C", "input_feed_pressure_bar",
    "input_feed_benzene_fraction", "input_reflux_ratio",
    "input_bottoms_rate_kmol_h", "input_num_stages", "input_feed_stage",
]
TARGETS = [
    "distillate_benzene_purity", "bottoms_benzene_purity",
    "condenser_duty_kW", "reboiler_duty_kW",
]
CONFIG_MAP = {(10, 5): "C01", (12, 6): "C02", (14, 7): "C03", (16, 8): "C04", (18, 9): "C05", (20, 10): "C06"}


def table(frame):
    view = frame.copy()
    columns = list(view.columns)
    header = "| " + " | ".join(str(column) for column in columns) + " |"
    divider = "| " + " | ".join("---:" if pd.api.types.is_numeric_dtype(view[column]) else ":---" for column in columns) + " |"
    rows = []
    for row in view.itertuples(index=False, name=None):
        values = []
        for value in row:
            if isinstance(value, (float, np.floating)):
                values.append(f"{value:.6g}")
            else:
                values.append(str(value))
        rows.append("| " + " | ".join(values) + " |")
    return "\n".join([header, divider, *rows])


def save_grid(name, title, plotter):
    fig, axes = plt.subplots(2, 2, figsize=(13, 10))
    plotter(axes.ravel())
    fig.suptitle(title, fontsize=15, y=1.01)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    X = pd.read_csv(DATA_DIR / "X_development_baseline.csv")[FEATURES]
    Y = pd.read_csv(DATA_DIR / "y_development.csv")[TARGETS]
    oof = pd.read_csv(XGB_DIR / "xgboost_f0_7_oof_predictions.csv")[TARGETS]
    metrics = pd.read_csv(XGB_DIR / "xgboost_f0_7_cv_metrics.csv")
    config_results = pd.read_csv(XGB_DIR / "xgboost_configuration_results.csv")
    importance = pd.read_csv(XGB_DIR / "xgboost_feature_importance.csv", index_col=0)
    manifest = json.loads((XGB_DIR / "xgboost_manifest.json").read_text(encoding="utf-8"))
    models = {target: joblib.load(XGB_DIR / f"xgboost_{target}.joblib") for target in TARGETS}
    cv = list(KFold(n_splits=5, shuffle=True, random_state=42).split(X))

    fold_rows = []
    for target in TARGETS:
        for fold, (_, valid_idx) in enumerate(cv, 1):
            actual, prediction = Y.loc[valid_idx, target], oof.loc[valid_idx, target]
            fold_rows.append({
                "target": target, "fold": fold,
                "MAE": mean_absolute_error(actual, prediction),
                "RMSE": mean_squared_error(actual, prediction) ** 0.5,
                "R2": r2_score(actual, prediction),
            })
    fold_results = pd.DataFrame(fold_rows)
    stability = fold_results.groupby("target", sort=False).agg(
        MAE_mean=("MAE", "mean"), MAE_std=("MAE", "std"),
        RMSE_mean=("RMSE", "mean"), RMSE_std=("RMSE", "std"),
        R2_mean=("R2", "mean"), R2_std=("R2", "std"),
    ).reset_index()

    train_rows = []
    for target, model in models.items():
        prediction = model.predict(X)
        train_rows.append({
            "target": target,
            "train_MAE": mean_absolute_error(Y[target], prediction),
            "train_RMSE": mean_squared_error(Y[target], prediction) ** 0.5,
            "train_R2": r2_score(Y[target], prediction),
        })
    overfitting = pd.DataFrame(train_rows).merge(metrics[["target", "RMSE", "R2"]], on="target")
    overfitting = overfitting.rename(columns={"RMSE": "OOF_RMSE", "R2": "OOF_R2"})
    overfitting["R2_gap"] = overfitting["train_R2"] - overfitting["OOF_R2"]

    permutation_rows = []
    for target in TARGETS:
        fold_importances = []
        params = manifest["best_parameters"][target]
        for train_idx, valid_idx in cv:
            fold_model = models[target].__class__(**params, objective="reg:squarederror", random_state=42, n_jobs=-1)
            fold_model.fit(X.iloc[train_idx], Y[target].iloc[train_idx])
            result = permutation_importance(
                fold_model, X.iloc[valid_idx], Y[target].iloc[valid_idx],
                scoring="neg_root_mean_squared_error", n_repeats=10,
                random_state=42, n_jobs=-1,
            )
            fold_importances.append(result.importances_mean)
        for feature, value in zip(FEATURES, np.mean(fold_importances, axis=0)):
            permutation_rows.append({"target": target, "feature": feature, "permutation_importance": value})
    permutation = pd.DataFrame(permutation_rows)

    save_grid("12_xgb_oof_actual_vs_predicted.png", "XGBoost: Out-of-Fold Actual vs Predicted", lambda axes: [
        (ax.scatter(Y[target], oof[target], alpha=0.7),
         ax.plot([Y[target].min(), Y[target].max()], [Y[target].min(), Y[target].max()], "--"),
         ax.set_title(target), ax.set_xlabel("Actual"), ax.set_ylabel("OOF predicted"))
        for ax, target in zip(axes, TARGETS)])
    save_grid("13_xgb_oof_residuals.png", "XGBoost: Out-of-Fold Residuals vs Prediction", lambda axes: [
        (ax.scatter(oof[target], Y[target] - oof[target], alpha=0.7), ax.axhline(0, linestyle="--"),
         ax.set_title(target), ax.set_xlabel("OOF prediction"), ax.set_ylabel("Residual"))
        for ax, target in zip(axes, TARGETS)])
    save_grid("14_xgb_configuration_mae.png", "XGBoost: Out-of-Fold MAE by Configuration", lambda axes: [
        (ax.bar(config_results.configuration, config_results[f"{target}_MAE"]), ax.set_title(target),
         ax.set_xlabel("Configuration"), ax.set_ylabel("MAE")) for ax, target in zip(axes, TARGETS)])
    save_grid("15_xgb_feature_importance.png", "XGBoost: Feature Importance", lambda axes: [
        (lambda data: (ax.barh(data.index, data.values), ax.set_title(target), ax.set_xlabel("Gain-based importance")))
        (importance[target].sort_values()) for ax, target in zip(axes, TARGETS)])
    save_grid("16_xgb_permutation_importance.png", "XGBoost: Cross-Validated Permutation Importance", lambda axes: [
        (lambda data: (ax.barh(data.feature, data.permutation_importance), ax.set_title(target),
                       ax.set_xlabel("RMSE increase after permutation")))
        (permutation[permutation.target == target].sort_values("permutation_importance"))
        for ax, target in zip(axes, TARGETS)])
    save_grid("17_xgb_residual_histograms.png", "XGBoost: Out-of-Fold Residual Distributions", lambda axes: [
        (ax.hist(Y[target] - oof[target], bins=25), ax.axvline(0, linestyle="--"), ax.set_title(target),
         ax.set_xlabel("Residual"), ax.set_ylabel("Frequency")) for ax, target in zip(axes, TARGETS)])

    ridge = pd.read_csv(MODEL_ROOT / "ridge_target_specific" / "ridge_f0_7_cv_metrics.csv")
    rf = pd.read_csv(MODEL_ROOT / "random_forest_target_specific" / "random_forest_f0_7_cv_metrics.csv")
    comparison = ridge[["target", "R2", "RMSE"]].rename(columns={"R2": "Ridge_R2", "RMSE": "Ridge_RMSE"})
    comparison = comparison.merge(rf[["target", "R2", "RMSE"]].rename(columns={"R2": "RF_R2", "RMSE": "RF_RMSE"}), on="target")
    comparison = comparison.merge(metrics[["target", "R2", "RMSE"]].rename(columns={"R2": "XGB_R2", "RMSE": "XGB_RMSE"}), on="target")
    comparison["R2_leader"] = comparison[["Ridge_R2", "RF_R2", "XGB_R2"]].idxmax(axis=1).str.replace("_R2", "", regex=False)
    comparison["RMSE_leader"] = comparison[["Ridge_RMSE", "RF_RMSE", "XGB_RMSE"]].idxmin(axis=1).str.replace("_RMSE", "", regex=False)
    residual_summary = (Y - oof).describe().T

    grid = manifest["parameter_grid"]
    report = [
        "# XGBoost Target-Specific Modeling Report\n",
        "## 1. Executive Summary\n",
        "This report documents the executed results in `05_XGBoost_Target_Specific.ipynb`. Four target-specific `XGBRegressor` models use seven baseline process inputs and five-fold shuffled out-of-fold validation on 500 development samples. No independent validation set was used.\n",
        "XGBoost is the strongest development model for all four targets in the notebook comparison: distillate benzene purity (`R2 = 0.9854`, range-normalized RMSE `3.06%`), bottoms benzene purity (`R2 = 0.8781`, `5.48%`), condenser duty (`R2 = 0.9965`, `1.27%`), and reboiler duty (`R2 = 0.9253`, `5.06%`).\n",
        "## 2. Dataset and Experimental Design\n",
        f"- Inputs: 7 baseline features: `{', '.join(FEATURES)}`.\n- Targets: `{', '.join(TARGETS)}`.\n- Samples: 500.\n- Validation: five fixed shuffled K-fold splits, random state 42; 400 training and 100 validation rows per fold.\n- Model strategy: one boosted-tree model per target; no feature scaling.\n- Tuning: `GridSearchCV`, RMSE scoring, {prod(len(values) for values in grid.values())} combinations per target and {prod(len(values) for values in grid.values()) * 5 * 4} total CV fits.\n- Independent validation: not used.\n",
        "Interpretation: OOF predictions are produced for rows excluded from the corresponding fold fit, so the reported metrics and residuals are more informative than in-sample diagnostics. They still estimate performance only within the sampled development domain.\n",
        "## 3. Tuned Out-of-Fold Performance\n" + table(metrics) + "\n",
        "Interpretation: condenser duty is the most predictable target by both R2 and range-normalized RMSE. Distillate purity is also highly accurate. Bottoms purity and reboiler duty show the largest remaining errors, although both are modeled strongly relative to the Ridge and Random Forest references.\n",
        "## 4. Selected Hyperparameters\n" + table(pd.DataFrame([{"target": target, "best_parameters": manifest["best_parameters"][target]} for target in TARGETS])) + "\n",
        "Interpretation: all selected models use 400 boosting rounds and 0.8 row/feature subsampling. Shallow depth 2 is selected for distillate purity, condenser duty, and reboiler duty, while depth 4 is selected for bottoms purity, allowing more interaction structure for that target.\n",
        "## 5. Fold Stability\n### Fold-level results\n" + table(fold_results) + "\n### Stability summary\n" + table(stability) + "\n",
        "Interpretation: fold standard deviations show how much scores change with the validation split. Small variation supports stable use across the sampled domain; larger variation identifies targets for additional DOE coverage and independent testing.\n",
        "## 6. Overfitting Diagnostics\n" + table(overfitting) + "\n",
        "Interpretation: the train-to-OOF R2 gap is the main warning signal. A positive gap means the refit model explains more training variation than held-out variation. These gaps should be considered alongside OOF residual plots rather than used as a standalone deployment decision.\n",
        "## 7. Comparison with Ridge and Random Forest\n" + table(comparison) + "\n",
        "Interpretation: `R2_leader` and `RMSE_leader` identify the best development model by each metric. XGBoost leads each target in this comparison, indicating that boosted nonlinear interactions capture useful structure beyond the baseline linear and bagged-tree models.\n",
        "## 8. Configuration-Wise OOF Results\n" + table(config_results) + "\n",
        "Interpretation: configuration-specific rows reveal whether accuracy changes across C01-C06. For example, C06 has the weakest distillate and bottoms purity R2, while C05 has the strongest reboiler and condenser results. These local differences matter when a surrogate will be used across all column configurations.\n",
        "## 9. Feature Importance\n### Gain-based importance\n" + table(importance.reset_index().rename(columns={"index": "feature"})) + "\n### Cross-validated permutation importance\n" + table(permutation.sort_values(["target", "permutation_importance"], ascending=[True, False])) + "\n",
        "Interpretation: gain-based importance summarizes how much each feature contributes to tree splits. Permutation importance instead measures the increase in validation RMSE when a feature is shuffled. Agreement between the two methods is stronger evidence of predictive relevance; neither is a causal sensitivity analysis, especially when inputs are correlated.\n",
        "## 10. Residual Diagnostics\n" + table(residual_summary) + "\n",
        "Interpretation: residual means and medians indicate average bias, while spread and extreme values show uncertainty and difficult cases. A balanced cloud around zero in the residual plot supports low systematic bias; curvature, funnels, or configuration bands indicate remaining structure.\n",
        "## 11. Saved Figures\n",
    ]
    figures = [
        ("12_xgb_oof_actual_vs_predicted.png", "OOF actual versus predicted"),
        ("13_xgb_oof_residuals.png", "OOF residuals versus prediction"),
        ("14_xgb_configuration_mae.png", "OOF MAE by configuration"),
        ("15_xgb_feature_importance.png", "gain-based feature importance"),
        ("16_xgb_permutation_importance.png", "cross-validated permutation importance"),
        ("17_xgb_residual_histograms.png", "OOF residual distributions"),
    ]
    for name, description in figures:
        report.append(f"### {description.title()}\n![{description}](../figures/{name})\n\nInterpretation: this figure provides a visual check of the corresponding metrics or rankings reported above.\n\n")
    report.extend([
        "## 12. Final Model Record\n",
        "- Model family: `XGBRegressor`.\n- Feature set: F0_7 baseline inputs.\n- Target strategy: one model per target.\n- Scaling: none.\n- Cross-validation: shuffled five-fold KFold, random state 42, fixed folds.\n- Selection metric: RMSE.\n- Independent validation: false.\n- Artifact status: development candidate, not final.\n",
        "## 13. Conclusions and Use Guidance\n",
        "The XGBoost target-specific models are the strongest of the three compared development surrogates for all four outputs. They are especially effective for condenser duty and distillate purity, while bottoms purity and reboiler duty still warrant configuration-level review. Before deployment, run the untouched validation DOE, check physical plausibility and extrapolation behavior, and reassess feature-importance stability on new samples.\n",
    ])
    report_path = RESULTS_DIR / "05_XGBoost_Target_Specific_Report.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote report: {report_path}")
    print("Wrote figures: " + ", ".join(name for name, _ in figures))


if __name__ == "__main__":
    main()