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
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR


MODEL_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODEL_DIR.parent
DATA_DIR = PROJECT_ROOT / "data" / "clean" / "ml_ready"
RESULTS_DIR = MODEL_DIR / "results"
FIGURES_DIR = MODEL_DIR / "figures"
MODEL_ROOT = PROJECT_ROOT / "models" / "development"
SVR_DIR = MODEL_ROOT / "rbf_svr_target_specific"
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
        values = [f"{value:.6g}" if isinstance(value, (float, np.floating)) else str(value) for value in row]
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
    oof = pd.read_csv(SVR_DIR / "rbf_svr_f0_7_oof_predictions.csv")[TARGETS]
    metrics = pd.read_csv(SVR_DIR / "rbf_svr_f0_7_cv_metrics.csv")
    stability = pd.read_csv(SVR_DIR / "rbf_svr_fold_stability.csv")
    config_results = pd.read_csv(SVR_DIR / "rbf_svr_configuration_results.csv")
    manifest = json.loads((SVR_DIR / "rbf_svr_manifest.json").read_text(encoding="utf-8"))
    models = {target: joblib.load(SVR_DIR / f"rbf_svr_{target}.joblib") for target in TARGETS}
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

    train_rows = []
    for target, model in models.items():
        prediction = model.predict(X)
        train_rows.append({"target": target,
                           "train_MAE": mean_absolute_error(Y[target], prediction),
                           "train_RMSE": mean_squared_error(Y[target], prediction) ** 0.5,
                           "train_R2": r2_score(Y[target], prediction)})
    overfitting = pd.DataFrame(train_rows).merge(metrics[["target", "RMSE", "R2"]], on="target")
    overfitting = overfitting.rename(columns={"RMSE": "OOF_RMSE", "R2": "OOF_R2"})
    overfitting["R2_gap"] = overfitting["train_R2"] - overfitting["OOF_R2"]

    permutation_rows = []
    for target in TARGETS:
        fold_importances = []
        params = {key.replace("svr__", ""): value for key, value in manifest["best_parameters"][target].items()}
        for train_idx, valid_idx in cv:
            fold_model = Pipeline([("scaler", StandardScaler()), ("svr", SVR(kernel="rbf", **params))])
            fold_model.fit(X.iloc[train_idx], Y[target].iloc[train_idx])
            result = permutation_importance(fold_model, X.iloc[valid_idx], Y[target].iloc[valid_idx],
                                            scoring="neg_root_mean_squared_error", n_repeats=10,
                                            random_state=42, n_jobs=-1)
            fold_importances.append(result.importances_mean)
        for feature, value in zip(FEATURES, np.mean(fold_importances, axis=0)):
            permutation_rows.append({"target": target, "feature": feature, "permutation_importance": value})
    permutation = pd.DataFrame(permutation_rows)

    save_grid("18_svr_oof_actual_vs_predicted.png", "RBF-SVR: Out-of-Fold Actual vs Predicted", lambda axes: [
        (ax.scatter(Y[target], oof[target], alpha=0.7),
         ax.plot([Y[target].min(), Y[target].max()], [Y[target].min(), Y[target].max()], "--"),
         ax.set_title(target), ax.set_xlabel("Actual"), ax.set_ylabel("OOF predicted"))
        for ax, target in zip(axes, TARGETS)])
    save_grid("19_svr_oof_residuals.png", "RBF-SVR: Out-of-Fold Residuals vs Prediction", lambda axes: [
        (ax.scatter(oof[target], Y[target] - oof[target], alpha=0.7), ax.axhline(0, linestyle="--"),
         ax.set_title(target), ax.set_xlabel("OOF prediction"), ax.set_ylabel("Residual"))
        for ax, target in zip(axes, TARGETS)])
    save_grid("20_svr_configuration_mae.png", "RBF-SVR: Out-of-Fold MAE by Configuration", lambda axes: [
        (ax.bar(config_results.configuration, config_results[f"{target}_MAE"]), ax.set_title(target),
         ax.set_xlabel("Configuration"), ax.set_ylabel("MAE")) for ax, target in zip(axes, TARGETS)])
    save_grid("21_svr_permutation_importance.png", "RBF-SVR: Cross-Validated Permutation Importance", lambda axes: [
        (lambda data: (ax.barh(data.feature, data.permutation_importance), ax.set_title(target),
                       ax.set_xlabel("RMSE increase after permutation")))
        (permutation[permutation.target == target].sort_values("permutation_importance"))
        for ax, target in zip(axes, TARGETS)])
    save_grid("22_svr_residual_histograms.png", "RBF-SVR: Out-of-Fold Residual Distributions", lambda axes: [
        (ax.hist(Y[target] - oof[target], bins=25), ax.axvline(0, linestyle="--"), ax.set_title(target),
         ax.set_xlabel("Residual"), ax.set_ylabel("Frequency")) for ax, target in zip(axes, TARGETS)])

    ridge = pd.read_csv(MODEL_ROOT / "ridge_target_specific" / "ridge_f0_7_cv_metrics.csv")
    rf = pd.read_csv(MODEL_ROOT / "random_forest_target_specific" / "random_forest_f0_7_cv_metrics.csv")
    xgb = pd.read_csv(MODEL_ROOT / "xgboost_target_specific" / "xgboost_f0_7_cv_metrics.csv")
    comparison = ridge[["target", "R2", "RMSE"]].rename(columns={"R2": "Ridge_R2", "RMSE": "Ridge_RMSE"})
    for frame, prefix in [(rf, "RF"), (xgb, "XGB"), (metrics, "SVR")]:
        comparison = comparison.merge(frame[["target", "R2", "RMSE"]].rename(columns={"R2": f"{prefix}_R2", "RMSE": f"{prefix}_RMSE"}), on="target")
    comparison["R2_leader"] = comparison[["Ridge_R2", "RF_R2", "XGB_R2", "SVR_R2"]].idxmax(axis=1).str.replace("_R2", "", regex=False)
    comparison["RMSE_leader"] = comparison[["Ridge_RMSE", "RF_RMSE", "XGB_RMSE", "SVR_RMSE"]].idxmin(axis=1).str.replace("_RMSE", "", regex=False)
    residual_summary = (Y - oof).describe().T

    grid = manifest["parameter_grid"]
    report = [
        "# RBF-SVR Target-Specific Modeling Report\n",
        "## 1. Executive Summary\n",
        "This report documents the executed results in `06_RBF_SVR_Target_Specific.ipynb`. Four target-specific RBF-kernel SVR pipelines use seven baseline process inputs and five-fold shuffled out-of-fold validation on 500 development samples. No independent validation set was used.\n",
        "The SVR models provide very strong development-domain accuracy for distillate benzene purity (`R2 = 0.9934`, range-normalized RMSE `2.05%`), bottoms benzene purity (`R2 = 0.8978`, `5.02%`), and condenser duty (`R2 = 0.9942`, `1.63%`). Reboiler duty is the limiting target (`R2 = 0.7611`, `9.05%`).\n",
        "## 2. Dataset and Experimental Design\n",
        f"- Inputs: 7 baseline features: `{', '.join(FEATURES)}`.\n- Targets: `{', '.join(TARGETS)}`.\n- Samples: 500.\n- Validation: five fixed shuffled K-fold splits, random state 42; 400 training and 100 validation rows per fold.\n- Pipeline: `StandardScaler` followed by `SVR(kernel='rbf')`; scaling is fitted within each training fold.\n- Tuning: `GridSearchCV`, RMSE scoring, {prod(len(values) for values in grid.values())} parameter combinations per target and {prod(len(values) for values in grid.values()) * 5 * 4} total CV fits.\n- Independent validation: not used.\n",
        "Interpretation: the pipeline prevents scale differences among temperature, pressure, flow, stage, and ratio inputs from distorting the RBF distance calculation. OOF predictions evaluate rows excluded from their fold-specific fit, but the results remain development-domain estimates.\n",
        "## 3. Tuned Out-of-Fold Performance\n" + table(metrics) + "\n",
        "Interpretation: purity targets are predicted most accurately, with small normalized errors. Condenser duty is also highly predictable. Reboiler duty has much larger native-unit and normalized error, indicating that this feature set and kernel configuration leave more unexplained variation for that target.\n",
        "## 4. Selected Hyperparameters\n" + table(pd.DataFrame([{"target": target, "best_parameters": manifest["best_parameters"][target]} for target in TARGETS])) + "\n",
        "Interpretation: both purity models use `C=1`, `gamma=0.1`, and a narrow epsilon tube (`0.001`), favoring a flexible local response with modest regularization. Condenser duty uses higher `C`, lower `gamma`, and a wider epsilon tube, while reboiler duty uses higher `C` with `gamma='scale'`. These choices are target-specific and were selected by RMSE.\n",
        "## 5. Fold Stability\n### Fold-level results\n" + table(fold_results) + "\n### Persisted stability summary\n" + table(stability) + "\n",
        "Interpretation: the fold standard deviations measure sensitivity to the validation split. Reboiler duty has the largest variability, so its aggregate score should be treated with more caution than the tighter purity and condenser-duty results.\n",
        "## 6. Overfitting Diagnostics\n" + table(overfitting) + "\n",
        "Interpretation: the train-to-OOF R2 gap indicates how much apparent fit is lost on held-out rows. A positive gap is expected for flexible nonlinear models; a large gap calls for additional validation and possible regularization before deployment.\n",
        "## 7. Comparison with Ridge, Random Forest, and XGBoost\n" + table(comparison) + "\n",
        "Interpretation: `R2_leader` and `RMSE_leader` identify the strongest development candidate by each metric. The comparison should be read as a common-domain screening result, not an independent benchmark, because all models use the same development data and CV protocol.\n",
        "## 8. Configuration-Wise OOF Results\n" + table(config_results) + "\n",
        "Interpretation: configuration-specific results expose local weaknesses hidden by pooled metrics. C06 is notably weaker for both purity targets and reboiler duty, while the condenser-duty errors are comparatively consistent across configurations.\n",
        "## 9. Feature Sensitivity Diagnostics\n" + table(permutation.sort_values(["target", "permutation_importance"], ascending=[True, False])) + "\n",
        "Interpretation: permutation importance reports the validation RMSE increase after shuffling one input. Positive values indicate predictive contribution, but correlated inputs can share importance and the result is not a causal sensitivity.\n",
        "## 10. Residual Diagnostics\n" + table(residual_summary) + "\n",
        "Interpretation: residual means and medians indicate average bias, while quartiles and extrema describe spread and difficult cases. Balanced residual clouds around zero support low systematic bias; structure or widening with prediction suggests remaining nonlinearity or heteroscedasticity.\n",
        "## 11. Saved Figures\n",
    ]
    figures = [
        ("18_svr_oof_actual_vs_predicted.png", "OOF actual versus predicted"),
        ("19_svr_oof_residuals.png", "OOF residuals versus prediction"),
        ("20_svr_configuration_mae.png", "OOF MAE by configuration"),
        ("21_svr_permutation_importance.png", "cross-validated permutation importance"),
        ("22_svr_residual_histograms.png", "OOF residual distributions"),
    ]
    for name, description in figures:
        report.append(f"### {description.title()}\n![{description}](../figures/{name})\n\nInterpretation: this figure visually checks the corresponding metrics, configuration errors, feature rankings, or residual statistics reported above.\n\n")
    report.extend([
        "## 12. Final Model Record\n",
        "- Model family: RBF-kernel `SVR`.\n- Feature set: F0_7 baseline inputs.\n- Target strategy: one pipeline per target.\n- Preprocessing: `StandardScaler`.\n- Cross-validation: shuffled five-fold KFold, random state 42, fixed folds.\n- Selection metric: RMSE.\n- Independent validation: false.\n- Artifact status: development candidate, not final.\n",
        "## 13. Conclusions and Use Guidance\n",
        "The RBF-SVR approach is a strong development surrogate for distillate purity, bottoms purity, and condenser duty, with nonlinear scaling handled inside each leakage-safe pipeline. Reboiler duty requires the most caution because its error and fold variability are materially higher. Before deployment, run the independent validation DOE, inspect C06 behavior, check physical plausibility and extrapolation limits, and compare SVR against the other candidates on untouched validation cases.\n",
    ])
    report_path = RESULTS_DIR / "06_RBF_SVR_Target_Specific_Report.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote report: {report_path}")
    print("Wrote figures: " + ", ".join(name for name, _ in figures))


if __name__ == "__main__":
    main()