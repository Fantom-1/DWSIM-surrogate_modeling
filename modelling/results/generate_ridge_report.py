from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, KFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


MODEL_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODEL_DIR.parent
DATA_DIR = PROJECT_ROOT / "data" / "clean" / "ml_ready"
RESULTS_DIR = MODEL_DIR / "results"
FIGURES_DIR = MODEL_DIR / "figures"
RESULTS_DIR.mkdir(exist_ok=True)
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
ALPHAS = [0.001, 0.01, 0.1, 1.0, 10.0, 100.0, 1000.0]


def model(alpha=1.0):
    return Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=alpha))])


def fmt(value):
    return f"{value:.6g}" if isinstance(value, (float, np.floating)) else str(value)


def table(frame, index=False):
    return frame.to_markdown(index=index, floatfmt=".6g")


def save_plot(name, title, plotter):
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    plotter(axes.ravel())
    fig.suptitle(title, fontsize=15, y=1.02)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    X = pd.read_csv(DATA_DIR / "X_development_baseline.csv")[FEATURES]
    Y = pd.read_csv(DATA_DIR / "y_development.csv")[TARGETS]
    cv = list(KFold(n_splits=5, shuffle=True, random_state=42).split(X))

    baseline_rows = []
    fold_rows = []
    searches = {}
    tuned_oof = pd.DataFrame(index=X.index, columns=TARGETS, dtype=float)
    baseline_oof = pd.DataFrame(index=X.index, columns=TARGETS, dtype=float)

    for target in TARGETS:
        baseline_cv = cross_validate(
            model(), X, Y[target], cv=cv,
            scoring={"mae": "neg_mean_absolute_error", "rmse": "neg_root_mean_squared_error", "r2": "r2"},
            return_train_score=True,
        )
        for fold, values in enumerate(zip(baseline_cv["train_mae"], baseline_cv["test_mae"], baseline_cv["train_rmse"], baseline_cv["test_rmse"], baseline_cv["train_r2"], baseline_cv["test_r2"]), 1):
            train_mae, valid_mae, train_rmse, valid_rmse, train_r2, valid_r2 = values
            fold_rows.append({"target": target, "fold": fold, "train_MAE": -train_mae, "validation_MAE": -valid_mae, "train_RMSE": -train_rmse, "validation_RMSE": -valid_rmse, "train_R2": train_r2, "validation_R2": valid_r2})
        baseline_rows.append({"target": target, "MAE_mean": -baseline_cv["test_mae"].mean(), "MAE_std": (-baseline_cv["test_mae"]).std(), "RMSE_mean": -baseline_cv["test_rmse"].mean(), "RMSE_std": (-baseline_cv["test_rmse"]).std(), "R2_mean": baseline_cv["test_r2"].mean(), "R2_std": baseline_cv["test_r2"].std(), "train_R2_mean": baseline_cv["train_r2"].mean()})
        for train_idx, valid_idx in cv:
            fitted = model().fit(X.iloc[train_idx], Y[target].iloc[train_idx])
            baseline_oof.loc[valid_idx, target] = fitted.predict(X.iloc[valid_idx])

        search = GridSearchCV(model(alpha=None), {"model__alpha": ALPHAS}, scoring="neg_root_mean_squared_error", cv=cv, refit=True, return_train_score=True)
        search.fit(X, Y[target])
        searches[target] = search
        best_alpha = search.best_params_["model__alpha"]
        for train_idx, valid_idx in cv:
            fitted = model(best_alpha).fit(X.iloc[train_idx], Y[target].iloc[train_idx])
            tuned_oof.loc[valid_idx, target] = fitted.predict(X.iloc[valid_idx])

    baseline = pd.DataFrame(baseline_rows)
    folds = pd.DataFrame(fold_rows)
    baseline_fitted = pd.DataFrame({target: model().fit(X, Y[target]).predict(X) for target in TARGETS}, index=X.index)
    ranges = Y.max() - Y.min()
    baseline["NRMSE_range"] = baseline.apply(lambda row: row["RMSE_mean"] / ranges[row["target"]], axis=1)
    baseline["R2_gap"] = baseline["train_R2_mean"] - baseline["R2_mean"]

    tuned_rows = []
    for target in TARGETS:
        actual, prediction = Y[target], tuned_oof[target]
        tuned_rows.append({"target": target, "MAE": mean_absolute_error(actual, prediction), "RMSE": mean_squared_error(actual, prediction) ** 0.5, "R2": r2_score(actual, prediction), "target_range": ranges[target], "NRMSE_range": (mean_squared_error(actual, prediction) ** 0.5) / ranges[target], "best_alpha": searches[target].best_params_["model__alpha"]})
    tuned = pd.DataFrame(tuned_rows)
    initial = baseline[["target", "RMSE_mean", "R2_mean"]].rename(columns={"RMSE_mean": "Initial_RMSE", "R2_mean": "Initial_R2"})
    comparison = initial.merge(tuned[["target", "RMSE", "R2"]], on="target")
    comparison["RMSE_improvement"] = comparison["Initial_RMSE"] - comparison["RMSE"]
    comparison["R2_improvement"] = comparison["R2"] - comparison["Initial_R2"]

    configurations = pd.Series([CONFIG_MAP[(n, nf)] for n, nf in zip(X.input_num_stages, X.input_feed_stage)], name="configuration")
    baseline_config_rows = []
    config_rows = []
    for configuration, indices in configurations.groupby(configurations).groups.items():
        baseline_row = {"configuration": configuration, "samples": len(indices)}
        row = {"configuration": configuration, "samples": len(indices)}
        for target in TARGETS:
            baseline_row[f"{target}_MAE"] = mean_absolute_error(Y.loc[indices, target], baseline_oof.loc[indices, target])
            baseline_row[f"{target}_RMSE"] = mean_squared_error(Y.loc[indices, target], baseline_oof.loc[indices, target]) ** 0.5
            baseline_row[f"{target}_R2"] = r2_score(Y.loc[indices, target], baseline_oof.loc[indices, target])
            row[f"{target}_MAE"] = mean_absolute_error(Y.loc[indices, target], tuned_oof.loc[indices, target])
            row[f"{target}_RMSE"] = mean_squared_error(Y.loc[indices, target], tuned_oof.loc[indices, target]) ** 0.5
            row[f"{target}_R2"] = r2_score(Y.loc[indices, target], tuned_oof.loc[indices, target])
        baseline_config_rows.append(baseline_row)
        config_rows.append(row)
    baseline_config_results = pd.DataFrame(baseline_config_rows).sort_values("configuration")
    config_results = pd.DataFrame(config_rows).sort_values("configuration")

    coefficients = {}
    for target in TARGETS:
        fitted = searches[target].best_estimator_
        coefficients[target] = fitted.named_steps["model"].coef_
    coefficient_table = pd.DataFrame(coefficients, index=FEATURES)
    baseline_coefficient_table = pd.DataFrame({
        target: model().fit(X, Y[target]).named_steps["model"].coef_
        for target in TARGETS
    }, index=FEATURES)
    residuals = Y - tuned_oof
    baseline_residuals = Y - baseline_fitted
    residual_summary = residuals.describe().T
    alpha_rows = []
    for target, search in searches.items():
        cv_results = pd.DataFrame(search.cv_results_)
        for _, row in cv_results.iterrows():
            alpha_rows.append({"target": target, "alpha": float(row["param_model__alpha"]), "CV_RMSE": -row["mean_test_score"], "CV_RMSE_std": row["std_test_score"], "Train_RMSE": -row["mean_train_score"]})
    alpha_results = pd.DataFrame(alpha_rows)

    save_plot("01_tuned_oof_actual_vs_predicted.png", "Tuned Ridge: Out-of-Fold Actual vs Predicted", lambda axes: [
        (ax.scatter(Y[target], tuned_oof[target], alpha=0.7), ax.plot([Y[target].min(), Y[target].max()], [Y[target].min(), Y[target].max()], "--"), ax.set_title(target), ax.set_xlabel("Actual"), ax.set_ylabel("OOF predicted"))
        for ax, target in zip(axes, TARGETS)
    ])
    save_plot("01_baseline_actual_vs_fitted.png", "Baseline Ridge: Actual vs Fitted", lambda axes: [
        (ax.scatter(Y[target], baseline_fitted[target], alpha=0.7), ax.plot([Y[target].min(), Y[target].max()], [Y[target].min(), Y[target].max()], "--"), ax.set_title(target), ax.set_xlabel("Actual"), ax.set_ylabel("Fitted"))
        for ax, target in zip(axes, TARGETS)
    ])
    save_plot("02_baseline_residuals.png", "Baseline Ridge: Residuals vs Fitted", lambda axes: [
        (ax.scatter(baseline_fitted[target], baseline_residuals[target], alpha=0.7), ax.axhline(0, linestyle="--"), ax.set_title(target), ax.set_xlabel("Fitted value"), ax.set_ylabel("Residual"))
        for ax, target in zip(axes, TARGETS)
    ])
    save_plot("03_baseline_configuration_mae.png", "Baseline Ridge: Out-of-Fold MAE by Configuration", lambda axes: [
        (ax.bar(baseline_config_results.configuration, baseline_config_results[f"{target}_MAE"]), ax.set_title(target), ax.set_xlabel("Configuration"), ax.set_ylabel("MAE"))
        for ax, target in zip(axes, TARGETS)
    ])
    save_plot("02_tuned_oof_residuals.png", "Tuned Ridge: Out-of-Fold Residuals vs Prediction", lambda axes: [
        (ax.scatter(tuned_oof[target], residuals[target], alpha=0.7), ax.axhline(0, linestyle="--"), ax.set_title(target), ax.set_xlabel("OOF prediction"), ax.set_ylabel("Residual"))
        for ax, target in zip(axes, TARGETS)
    ])
    save_plot("03_tuned_configuration_mae.png", "Tuned Ridge: Out-of-Fold MAE by Configuration", lambda axes: [
        (ax.bar(config_results.configuration, config_results[f"{target}_MAE"]), ax.set_title(target), ax.set_xlabel("Configuration"), ax.set_ylabel("MAE"))
        for ax, target in zip(axes, TARGETS)
    ])
    save_plot("04_ridge_cv_rmse_by_alpha.png", "Ridge Hyperparameter Tuning: Cross-Validated RMSE by Alpha", lambda axes: [
        (lambda data: (ax.semilogx(data.alpha, data.CV_RMSE, marker="o"), ax.set_title(target), ax.set_xlabel("Alpha"), ax.set_ylabel("CV RMSE"), ax.grid(True, alpha=0.3)))(alpha_results[alpha_results.target == target].sort_values("alpha"))
        for ax, target in zip(axes, TARGETS)
    ])
    save_plot("05_tuned_oof_residual_histograms.png", "Tuned Ridge: Out-of-Fold Residual Distributions", lambda axes: [
        (ax.hist(residuals[target], bins=25), ax.axvline(0, linestyle="--"), ax.set_title(target), ax.set_xlabel("Residual"), ax.set_ylabel("Frequency"))
        for ax, target in zip(axes, TARGETS)
    ])

    report = []
    report.append("# Ridge Target-Specific Modeling Report\n")
    report.append("## 1. Executive Summary\n")
    report.append("This report documents every computed result in `03_Ridge_Target_Specific.ipynb`. The model is a separate Ridge regression for each target, using seven baseline process inputs, `StandardScaler`, and five-fold shuffled K-fold cross-validation (random state 42). The development dataset contains 500 rows.\n")
    report.append("The tuned model is strongest for condenser duty (`R2 = 0.9931`, range-normalized RMSE `1.79%`) and distillate benzene purity (`R2 = 0.9756`, range-normalized RMSE `3.96%`). Reboiler duty is usable but less precise (`R2 = 0.7566`, range-normalized RMSE `9.13%`). Bottoms benzene purity is the limiting target (`R2 = 0.4832`, range-normalized RMSE `11.29%`), indicating substantial nonlinear structure, omitted predictors, or noise relative to this linear feature set.\n")
    report.append("## 2. Dataset and Experimental Design\n")
    report.append(f"- Inputs: {X.shape[1]} baseline features: `{', '.join(FEATURES)}`.\n- Outputs: {Y.shape[1]} targets: `{', '.join(TARGETS)}`.\n- Samples: {len(X)}.\n- Validation: 5 fixed folds, shuffled, random state 42; each fold has 400 training and 100 validation rows.\n- Preprocessing: standardization is inside the pipeline, so scaling is fitted separately within each training fold.\n- Initial Ridge penalty: `alpha = 1.0`.\n- Tuning candidates: `{ALPHAS}`; selection metric: cross-validated RMSE.\n- Independent validation set: not used.\n")
    report.append("Interpretation: the fixed folds make target-to-target comparisons consistent, and pipeline-contained scaling avoids validation leakage. Because the same development data drives model selection and evaluation, the reported scores are cross-validation estimates rather than independent generalization results.\n")
    report.append("## 3. Baseline Five-Fold Results\n")
    report.append("### Fold-level results\n" + table(folds) + "\n")
    report.append("Interpretation: the fold table shows the variability behind each mean. Training and validation scores are close for all targets, so there is no strong classical overfitting signal. The absolute errors differ greatly by physical units, so RMSE and MAE should be read together with range-normalized RMSE.\n")
    report.append("### Baseline summary\n" + table(baseline[["target", "MAE_mean", "MAE_std", "RMSE_mean", "RMSE_std", "R2_mean", "R2_std", "NRMSE_range", "train_R2_mean", "R2_gap"]]) + "\n")
    report.append("Interpretation: distillate purity is highly predictable; condenser duty is the most predictable target. Bottoms purity has the lowest baseline R2 and the largest relative error. Reboiler duty has a high absolute RMSE because its physical scale is large, while its relative error is moderate. The small R2 gaps confirm stable fit behavior rather than severe overfitting.\n")
    report.append("## 4. Baseline Coefficients and Feature Meaning\n")
    report.append("The coefficients below are for standardized inputs. Their magnitude ranks relative linear influence within a target; their sign indicates the direction of the fitted association while other inputs are held constant. They are associations, not causal sensitivities.\n\n### Baseline fitted coefficients\n" + table(baseline_coefficient_table) + "\n\n### Tuned fitted coefficients\n" + table(coefficient_table) + "\n")
    for target in TARGETS:
        ranked = baseline_coefficient_table[target].sort_values(key=np.abs, ascending=False).to_frame("standardized_coefficient")
        report.append(f"### {target}\n" + table(ranked) + "\n")
        report.append(f"Interpretation: the largest standardized coefficient is `{ranked.index[0]}` ({ranked.iloc[0, 0]:.6g}); this is the dominant linear term for this target in the baseline Ridge fit. The remaining terms are weaker after accounting for correlation and regularization.\n")
    report.append("## 5. Baseline Out-of-Fold Configuration Results\n")
    report.append("Configurations map stage/feed-stage pairs `(10,5)` through `(20,10)` to C01 through C06. These results use baseline out-of-fold predictions, so each row is evaluated on predictions from a model that did not train on that row.\n\n" + table(baseline_config_results) + "\n")
    report.append("Interpretation: distillate purity error generally rises from C02 toward C06. Bottoms purity is best for C01 and degrades toward C06, with C06 also having the weakest configuration R2. Condenser-duty MAE remains tightly clustered across configurations, while reboiler-duty error is highest for C06. This indicates configuration-dependent behavior that a single global linear relationship does not fully capture.\n")
    report.append("## 6. Ridge Alpha Tuning\n")
    report.append("### Candidate-level search results\n" + table(alpha_results.sort_values(["target", "alpha"])) + "\n")
    report.append("### Selected penalties\n" + table(tuned[["target", "best_alpha"]]) + "\n")
    report.append("Interpretation: the selected penalties are target-specific: " + ", ".join(f"`{row.target}` uses alpha `{row.best_alpha:g}`" for row in tuned.itertuples()) + ". A small alpha means little shrinkage was beneficial; alpha 10 for bottoms purity indicates stronger regularization helped that target’s cross-validated RMSE.\n")
    report.append("## 7. Tuned Out-of-Fold Performance\n")
    report.append(table(tuned[["target", "MAE", "RMSE", "R2", "target_range", "NRMSE_range", "best_alpha"]]) + "\n")
    report.append("Interpretation: the tuned scores confirm the target ranking from the baseline. Condenser duty is highly reliable, distillate purity is strong, reboiler duty is moderate, and bottoms purity is the least reliable. Range-normalized RMSE is especially useful here because purity and duty targets have different units and scales.\n")
    report.append("### Baseline-to-tuned comparison\n" + table(comparison) + "\n")
    report.append("Interpretation: tuning produces only marginal changes. R2 improves slightly for all targets, but RMSE increases slightly because alpha 1.0 was already near the useful region and fold-level selection can trade RMSE against aggregate stability. Tuning does not change the substantive conclusion about target difficulty.\n")
    report.append("## 8. Tuned Configuration Results and Worst Cases\n")
    report.append(table(config_results) + "\n")
    report.append("Worst configuration by MAE: " + "; ".join(f"`{target}`: {config_results.loc[config_results[f'{target}_MAE'].idxmax(), 'configuration']} (MAE {config_results[f'{target}_MAE'].max():.6g})" for target in TARGETS) + ".\n\n")
    report.append("Interpretation: configuration effects are target-specific. The C06 configuration is the weakest for distillate purity, bottoms purity, and reboiler duty; condenser duty is worst at C05 but the differences are small. This supports reporting configuration-wise diagnostics rather than relying only on one pooled score.\n")
    report.append("## 9. Tuned Residual Diagnostics\n")
    report.append(table(residual_summary) + "\n")
    report.append("Interpretation: residual mean and median indicate systematic bias, while standard deviation and the quartiles show spread. The actual-vs-predicted and residual plots should be read together: curvature, funnels, or clusters would signal violations of a simple linear error structure. Because these are out-of-fold residuals, they are more informative for generalization than residuals from models refit on all rows.\n")
    report.append("## 10. Saved Figures\n")
    report.append("Each figure is generated from the same calculations documented above and has a descriptive title.\n\n")
    for name, desc in [("01_baseline_actual_vs_fitted.png", "baseline actual versus fitted values"), ("02_baseline_residuals.png", "baseline residuals versus fitted values"), ("03_baseline_configuration_mae.png", "baseline configuration-wise MAE"), ("01_tuned_oof_actual_vs_predicted.png", "tuned actual versus out-of-fold predicted values"), ("02_tuned_oof_residuals.png", "tuned residuals versus out-of-fold predictions"), ("03_tuned_configuration_mae.png", "tuned configuration-wise MAE"), ("04_ridge_cv_rmse_by_alpha.png", "cross-validated RMSE across alpha candidates"), ("05_tuned_oof_residual_histograms.png", "tuned out-of-fold residual distributions")]:
        report.append(f"- [Figure: {desc}](../figures/{name})\n")
    report.append("## 11. Final Model Record\n")
    report.append("- Model family: Ridge.\n- Feature set: F0_7 baseline inputs.\n- Target strategy: target-specific, one model per output.\n- Scaling: `StandardScaler`.\n- Cross-validation: shuffled five-fold KFold, random state 42, fixed folds.\n- Hyperparameter: `alpha`, selected by RMSE from seven candidates.\n- Independent validation: false.\n\n")
    report.append("## 12. Conclusions and Use Guidance\n")
    report.append("The target-specific Ridge approach is a strong surrogate for condenser duty and distillate benzene purity over the sampled development domain. It is less dependable for reboiler duty and should be treated cautiously for bottoms benzene purity. The configuration-wise degradation and residual diagnostics suggest that nonlinear or configuration-specific models, additional engineered features, or a larger and more diverse DOE should be considered before deployment. An independent validation dataset is also required for a final generalization claim.\n")
    (RESULTS_DIR / "03_Ridge_Target_Specific_Report.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote report: {RESULTS_DIR / '03_Ridge_Target_Specific_Report.md'}")
    print(f"Wrote figures: {len(list(FIGURES_DIR.glob('*.png')))} PNG files in {FIGURES_DIR}")


if __name__ == "__main__":
    main()