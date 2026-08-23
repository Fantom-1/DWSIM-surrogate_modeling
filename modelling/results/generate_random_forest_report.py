from pathlib import Path
import json
from math import prod

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold


MODEL_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODEL_DIR.parent
DATA_DIR = PROJECT_ROOT / "data" / "clean" / "ml_ready"
RESULTS_DIR = MODEL_DIR / "results"
FIGURES_DIR = MODEL_DIR / "figures"
MODEL_ROOT = PROJECT_ROOT / "models" / "development" / "random_forest_target_specific"
FIGURES_DIR.mkdir(exist_ok=True)

FEATURES = [
    "input_feed_temperature_C",
    "input_feed_pressure_bar",
    "input_feed_benzene_fraction",
    "input_reflux_ratio",
    "input_bottoms_rate_kmol_h",
    "input_num_stages",
    "input_feed_stage",
]
TARGETS = [
    "distillate_benzene_purity",
    "bottoms_benzene_purity",
    "condenser_duty_kW",
    "reboiler_duty_kW",
]
CONFIG_MAP = {(10, 5): "C01", (12, 6): "C02", (14, 7): "C03", (16, 8): "C04", (18, 9): "C05", (20, 10): "C06"}


def table(frame, index=False):
    view = frame.reset_index() if index else frame.copy()
    columns = list(view.columns)
    header = "| " + " | ".join(str(column) for column in columns) + " |"
    divider = "| " + " | ".join("---:" if pd.api.types.is_numeric_dtype(view[column]) else ":---" for column in columns) + " |"
    rows = [
        "| " + " | ".join(
            f"{value:.6g}" if isinstance(value, (float, np.floating)) else str(value)
            for value in row
        ) + " |"
        for row in view.itertuples(index=False, name=None)
    ]
    return "\n".join([header, divider, *rows])


def save_grid(name, title, plotter, figsize=(13, 10)):
    fig, axes = plt.subplots(2, 2, figsize=figsize)
    plotter(axes.ravel())
    fig.suptitle(title, fontsize=15, y=1.01)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    X = pd.read_csv(DATA_DIR / "X_development_baseline.csv")[FEATURES]
    Y = pd.read_csv(DATA_DIR / "y_development.csv")[TARGETS]
    oof = pd.read_csv(MODEL_ROOT / "random_forest_f0_7_oof_predictions.csv")[TARGETS]
    manifest = json.loads((MODEL_ROOT / "random_forest_manifest.json").read_text(encoding="utf-8"))
    models = {target: joblib.load(MODEL_ROOT / f"random_forest_{target}.joblib") for target in TARGETS}
    cv = list(KFold(n_splits=5, shuffle=True, random_state=42).split(X))

    baseline_oof = pd.DataFrame(index=X.index, columns=TARGETS, dtype=float)
    baseline_folds = []
    for target in TARGETS:
        for fold, (train_idx, valid_idx) in enumerate(cv, 1):
            model = RandomForestRegressor(
                n_estimators=200, max_depth=None, min_samples_split=2,
                min_samples_leaf=1, max_features=1.0, random_state=42, n_jobs=-1,
            )
            model.fit(X.iloc[train_idx], Y[target].iloc[train_idx])
            train_prediction = model.predict(X.iloc[train_idx])
            valid_prediction = model.predict(X.iloc[valid_idx])
            baseline_oof.loc[valid_idx, target] = valid_prediction
            baseline_folds.append({
                "target": target, "fold": fold,
                "train_MAE": mean_absolute_error(Y[target].iloc[train_idx], train_prediction),
                "validation_MAE": mean_absolute_error(Y[target].iloc[valid_idx], valid_prediction),
                "train_RMSE": mean_squared_error(Y[target].iloc[train_idx], train_prediction) ** 0.5,
                "validation_RMSE": mean_squared_error(Y[target].iloc[valid_idx], valid_prediction) ** 0.5,
                "train_R2": r2_score(Y[target].iloc[train_idx], train_prediction),
                "validation_R2": r2_score(Y[target].iloc[valid_idx], valid_prediction),
            })
    baseline_folds = pd.DataFrame(baseline_folds)
    baseline_summary = baseline_folds.groupby("target", sort=False).agg(
        MAE_mean=("validation_MAE", "mean"), MAE_std=("validation_MAE", "std"),
        RMSE_mean=("validation_RMSE", "mean"), RMSE_std=("validation_RMSE", "std"),
        R2_mean=("validation_R2", "mean"), R2_std=("validation_R2", "std"),
        train_R2_mean=("train_R2", "mean"),
    ).reset_index()
    ranges = Y.max() - Y.min()
    baseline_summary["target_range"] = baseline_summary["target"].map(ranges)
    baseline_summary["NRMSE_range"] = baseline_summary["RMSE_mean"] / baseline_summary["target_range"]
    baseline_summary["R2_gap"] = baseline_summary["train_R2_mean"] - baseline_summary["R2_mean"]

    tuned_metrics = pd.read_csv(MODEL_ROOT / "random_forest_f0_7_cv_metrics.csv")
    tuned_metrics["target_range"] = tuned_metrics["target"].map(ranges)
    tuned_metrics["best_parameters"] = tuned_metrics["target"].map(manifest["best_parameters"])
    train_metrics = []
    for target, model in models.items():
        prediction = model.predict(X)
        train_metrics.append({
            "target": target,
            "train_MAE": mean_absolute_error(Y[target], prediction),
            "train_RMSE": mean_squared_error(Y[target], prediction) ** 0.5,
            "train_R2": r2_score(Y[target], prediction),
        })
    overfitting = tuned_metrics.merge(pd.DataFrame(train_metrics), on="target")
    overfitting["R2_gap"] = overfitting["train_R2"] - overfitting["R2"]

    stability_rows = []
    configuration = pd.Series([CONFIG_MAP[(n, s)] for n, s in zip(X.input_num_stages, X.input_feed_stage)])
    config_rows = []
    for target in TARGETS:
        for fold, (_, valid_idx) in enumerate(cv, 1):
            actual, prediction = Y.loc[valid_idx, target], oof.loc[valid_idx, target]
            stability_rows.append({"target": target, "fold": fold,
                                   "MAE": mean_absolute_error(actual, prediction),
                                   "RMSE": mean_squared_error(actual, prediction) ** 0.5,
                                   "R2": r2_score(actual, prediction)})
    stability_folds = pd.DataFrame(stability_rows)
    stability = stability_folds.groupby("target", sort=False).agg(
        MAE_mean=("MAE", "mean"), MAE_std=("MAE", "std"), RMSE_mean=("RMSE", "mean"),
        RMSE_std=("RMSE", "std"), R2_mean=("R2", "mean"), R2_std=("R2", "std"),
    ).reset_index()
    for config, indices in configuration.groupby(configuration).groups.items():
        row = {"configuration": config, "samples": len(indices)}
        for target in TARGETS:
            row[f"{target}_MAE"] = mean_absolute_error(Y.loc[indices, target], oof.loc[indices, target])
            row[f"{target}_RMSE"] = mean_squared_error(Y.loc[indices, target], oof.loc[indices, target]) ** 0.5
            row[f"{target}_R2"] = r2_score(Y.loc[indices, target], oof.loc[indices, target])
        config_rows.append(row)
    config_results = pd.DataFrame(config_rows).sort_values("configuration")

    impurity = pd.DataFrame({target: model.feature_importances_ for target, model in models.items()}, index=FEATURES)
    permutation_rows = []
    for target in TARGETS:
        fold_importances = []
        params = manifest["best_parameters"][target].copy()
        for train_idx, valid_idx in cv:
            fold_model = RandomForestRegressor(**params, random_state=42, n_jobs=-1)
            fold_model.fit(X.iloc[train_idx], Y[target].iloc[train_idx])
            result = permutation_importance(fold_model, X.iloc[valid_idx], Y[target].iloc[valid_idx],
                                            scoring="neg_root_mean_squared_error", n_repeats=10,
                                            random_state=42, n_jobs=-1)
            fold_importances.append(result.importances_mean)
        for feature, value in zip(FEATURES, np.mean(fold_importances, axis=0)):
            permutation_rows.append({"target": target, "feature": feature, "permutation_importance": value})
    permutation_results = pd.DataFrame(permutation_rows)

    save_grid("06_rf_oof_actual_vs_predicted.png", "Random Forest: Out-of-Fold Actual vs Predicted",
              lambda axes: [
                  (ax.scatter(Y[target], oof[target], alpha=0.7),
                   ax.plot([Y[target].min(), Y[target].max()], [Y[target].min(), Y[target].max()], "--"),
                   ax.set_title(target), ax.set_xlabel("Actual"), ax.set_ylabel("OOF predicted"))
                  for ax, target in zip(axes, TARGETS)])
    save_grid("07_rf_oof_residuals.png", "Random Forest: Out-of-Fold Residuals vs Prediction",
              lambda axes: [
                  (ax.scatter(oof[target], Y[target] - oof[target], alpha=0.7), ax.axhline(0, linestyle="--"),
                   ax.set_title(target), ax.set_xlabel("OOF prediction"), ax.set_ylabel("Residual"))
                  for ax, target in zip(axes, TARGETS)])
    save_grid("08_rf_configuration_mae.png", "Random Forest: Out-of-Fold MAE by Configuration",
              lambda axes: [
                  (ax.bar(config_results.configuration, config_results[f"{target}_MAE"]), ax.set_title(target),
                   ax.set_xlabel("Configuration"), ax.set_ylabel("MAE")) for ax, target in zip(axes, TARGETS)])
    save_grid("09_rf_impurity_feature_importance.png", "Random Forest: Impurity Feature Importance",
              lambda axes: [
                  (ax.barh(impurity[target].sort_values().index, impurity[target].sort_values().values),
                   ax.set_title(target), ax.set_xlabel("Mean decrease in impurity")) for ax, target in zip(axes, TARGETS)])
    save_grid("10_rf_permutation_importance.png", "Random Forest: Cross-Validated Permutation Importance",
              lambda axes: [
                  (lambda data: (ax.barh(data.feature, data.permutation_importance), ax.set_title(target),
                                 ax.set_xlabel("RMSE increase after permutation")))
                  (permutation_results[permutation_results.target == target].sort_values("permutation_importance"))
                  for ax, target in zip(axes, TARGETS)])
    save_grid("11_rf_residual_histograms.png", "Random Forest: Out-of-Fold Residual Distributions",
              lambda axes: [
                  (ax.hist(Y[target] - oof[target], bins=25), ax.axvline(0, linestyle="--"), ax.set_title(target),
                   ax.set_xlabel("Residual"), ax.set_ylabel("Frequency")) for ax, target in zip(axes, TARGETS)])

    ridge_r2 = {"distillate_benzene_purity": 0.975552, "bottoms_benzene_purity": 0.483155,
                "condenser_duty_kW": 0.993083, "reboiler_duty_kW": 0.756604}
    comparison = tuned_metrics[["target", "MAE", "RMSE", "R2", "NRMSE_range"]].copy()
    comparison["Ridge_R2"] = comparison["target"].map(ridge_r2)
    comparison["R2_change_vs_Ridge"] = comparison["R2"] - comparison["Ridge_R2"]
    residual_summary = (Y - oof).describe().T
    report = ["# Random Forest Target-Specific Modeling Report\n",
              "## 1. Executive Summary\n",
              "This report documents the executed results in `04_Random_Forest_Target_Specific.ipynb`. Four separate `RandomForestRegressor` models use seven baseline process inputs and five-fold shuffled cross-validation on 500 development samples. No independent validation set was used.\n",
              "The tuned models are strongest for distillate benzene purity (`R2 = 0.9817`, range-normalized RMSE `3.43%`) and reboiler duty (`R2 = 0.8747`, `6.55%`). Bottoms purity improves substantially over Ridge (`R2 = 0.8440`, `6.20%`), while condenser duty remains strong but is less accurate than Ridge (`R2 = 0.9863`, `2.52%`).\n",
              "## 2. Dataset and Experimental Design\n",
              f"- Inputs: 7 baseline features: `{', '.join(FEATURES)}`.\n- Targets: `{', '.join(TARGETS)}`.\n- Samples: 500.\n- Validation: five fixed shuffled K-fold splits, random state 42; 400 training and 100 validation rows per fold.\n- Preprocessing: none; tree splits operate on the native feature values.\n- Tuning: `GridSearchCV`, RMSE scoring, {prod(len(values) for values in manifest['hyperparameter_selection']['parameter_grid'].values())} parameter combinations.\n- Independent validation: not used.\n",
              "Interpretation: OOF predictions are generated only for rows held out from their fold-specific fit, making them the appropriate basis for generalization-oriented diagnostics. The scores remain development-domain estimates because all folds come from the same dataset.\n",
              "## 3. Baseline Five-Fold Results\n### Fold-level results\n" + table(baseline_folds) + "\n",
              "Interpretation: the fold table exposes target-specific variability. Random forests normally fit the training folds closely; the train-versus-validation gap should therefore be read with the OOF metrics and fold spread, not training fit alone.\n",
              "### Baseline summary\n" + table(baseline_summary) + "\n",
              "Interpretation: range-normalized RMSE makes native-unit targets comparable. The baseline identifies which outputs are intrinsically harder for the untuned forest and establishes the benefit of the later search.\n",
              "## 4. Tuned Model Performance\n" + table(tuned_metrics[["target", "MAE", "RMSE", "R2", "target_range", "NRMSE_range", "best_parameters"]]) + "\n",
              "Interpretation: distillate purity and condenser duty have the tightest OOF agreement. Bottoms purity is now substantially more predictable than in the Ridge reference, supporting the presence of nonlinear or interaction effects. Reboiler duty also benefits from the forest, although its native-unit error remains large.\n",
              "## 5. Random Forest Versus Ridge\n" + table(comparison) + "\n",
              "Interpretation: positive `R2_change_vs_Ridge` indicates an improvement over the reported tuned Ridge reference. The largest gain is expected for bottoms purity, while condenser duty is the exception where the linear Ridge model remains better.\n",
              "## 6. Fold Stability and Overfitting\n### Tuned fold stability\n" + table(stability) + "\n### Train versus OOF performance\n" + table(overfitting) + "\n",
              "Interpretation: fold standard deviations indicate how sensitive each target is to the particular validation split. The train-to-OOF `R2_gap` is a direct overfitting warning: larger positive gaps mean the forest explains training variation that does not carry through to held-out rows.\n",
              "## 7. Configuration-Wise OOF Results\n" + table(config_results) + "\n",
              "Interpretation: these rows use OOF predictions and therefore show whether accuracy changes across the six stage/feed-stage configurations. A configuration with high MAE or low R2 is a localized weakness that pooled metrics can hide; it should receive extra validation before deployment.\n",
              "## 8. Feature Importance\n### Impurity-based importance\n" + table(impurity) + "\n### Cross-validated permutation importance\n" + table(permutation_results.sort_values(["target", "permutation_importance"], ascending=[True, False])) + "\n",
              "Interpretation: impurity importance measures split usage inside the refit forest, whereas permutation importance measures the validation RMSE increase when a feature is shuffled. Features that rank highly by both methods are the most consistent predictors. Neither measure is causal, and correlated inputs can share or mask importance.\n",
              "## 9. Residual Diagnostics\n" + table(residual_summary) + "\n",
              "Interpretation: residual means and medians indicate average bias; standard deviation and quartiles describe typical spread; extrema identify difficult cases. In the residual plots, balanced scatter around zero supports low bias, while curvature, funnels, or configuration bands suggest remaining structure.\n",
              "## 10. Saved Figures\n",
              "The figures below are regenerated from the persisted models and OOF predictions. Titles, axis labels, and filenames identify the statistic and validation basis.\n"]
    figures = [
        ("06_rf_oof_actual_vs_predicted.png", "OOF actual versus predicted"),
        ("07_rf_oof_residuals.png", "OOF residuals versus prediction"),
        ("08_rf_configuration_mae.png", "OOF MAE by configuration"),
        ("09_rf_impurity_feature_importance.png", "impurity-based feature importance"),
        ("10_rf_permutation_importance.png", "cross-validated permutation importance"),
        ("11_rf_residual_histograms.png", "OOF residual distributions"),
    ]
    for name, description in figures:
        report.append(f"### {description.title()}\n![{description}](../figures/{name})\n\nInterpretation: see the corresponding diagnostic section above; this view is a visual check of the reported table values.\n\n")
    report.extend([
        "## 11. Final Model Record\n",
        "- Model family: `RandomForestRegressor`.\n- Feature set: F0_7 baseline inputs.\n- Target strategy: one model per target.\n- Scaling: none.\n- Cross-validation: shuffled five-fold KFold, random state 42.\n- Selection metric: RMSE.\n- Artifact status: development candidate, not final.\n- Independent validation: false.\n",
        "## 12. Conclusions and Use Guidance\n",
        "The target-specific Random Forest is a strong development surrogate for distillate purity, bottoms purity, and reboiler duty over the sampled domain. Condenser duty is also accurate, but the Ridge reference performs better for that target. Before deployment, inspect the configuration-specific errors, confirm importance stability, run an independent validation DOE, and verify that predictions remain physically plausible outside the sampled ranges.\n",
    ])
    report_path = RESULTS_DIR / "04_Random_Forest_Target_Specific_Report.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote report: {report_path}")
    print("Wrote figures: " + ", ".join(name for name, _ in figures))


if __name__ == "__main__":
    main()