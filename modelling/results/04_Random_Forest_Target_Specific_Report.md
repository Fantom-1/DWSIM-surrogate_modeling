# Random Forest Target-Specific Modeling Report

## 1. Executive Summary

This report documents the executed results in `04_Random_Forest_Target_Specific.ipynb`. Four separate `RandomForestRegressor` models use seven baseline process inputs and five-fold shuffled cross-validation on 500 development samples. No independent validation set was used.

The tuned models are strongest for distillate benzene purity (`R2 = 0.9817`, range-normalized RMSE `3.43%`) and reboiler duty (`R2 = 0.8747`, `6.55%`). Bottoms purity improves substantially over Ridge (`R2 = 0.8440`, `6.20%`), while condenser duty remains strong but is less accurate than Ridge (`R2 = 0.9863`, `2.52%`).

## 2. Dataset and Experimental Design

- Inputs: 7 baseline features: `input_feed_temperature_C, input_feed_pressure_bar, input_feed_benzene_fraction, input_reflux_ratio, input_bottoms_rate_kmol_h, input_num_stages, input_feed_stage`.
- Targets: `distillate_benzene_purity, bottoms_benzene_purity, condenser_duty_kW, reboiler_duty_kW`.
- Samples: 500.
- Validation: five fixed shuffled K-fold splits, random state 42; 400 training and 100 validation rows per fold.
- Preprocessing: none; tree splits operate on the native feature values.
- Tuning: `GridSearchCV`, RMSE scoring, 72 parameter combinations.
- Independent validation: not used.

Interpretation: OOF predictions are generated only for rows held out from their fold-specific fit, making them the appropriate basis for generalization-oriented diagnostics. The scores remain development-domain estimates because all folds come from the same dataset.

## 3. Baseline Five-Fold Results
### Fold-level results
| target | fold | train_MAE | validation_MAE | train_RMSE | validation_RMSE | train_R2 | validation_R2 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 1 | 0.00434796 | 0.0115699 | 0.00637399 | 0.0156159 | 0.996897 | 0.981335 |
| distillate_benzene_purity | 2 | 0.00428311 | 0.0123669 | 0.0061213 | 0.0170228 | 0.997079 | 0.979548 |
| distillate_benzene_purity | 3 | 0.00425119 | 0.0104184 | 0.00611369 | 0.0160221 | 0.997168 | 0.979706 |
| distillate_benzene_purity | 4 | 0.00427834 | 0.00878724 | 0.0062002 | 0.0113724 | 0.997067 | 0.990015 |
| distillate_benzene_purity | 5 | 0.00408772 | 0.0116772 | 0.00588304 | 0.0172445 | 0.99739 | 0.976129 |
| bottoms_benzene_purity | 1 | 0.00273643 | 0.00622291 | 0.00576263 | 0.0130375 | 0.975932 | 0.846965 |
| bottoms_benzene_purity | 2 | 0.00270227 | 0.00792823 | 0.00590576 | 0.0153902 | 0.973911 | 0.814778 |
| bottoms_benzene_purity | 3 | 0.00287874 | 0.00742432 | 0.00603766 | 0.0153291 | 0.969172 | 0.875694 |
| bottoms_benzene_purity | 4 | 0.00280835 | 0.00512462 | 0.00583935 | 0.0099241 | 0.975566 | 0.905811 |
| bottoms_benzene_purity | 5 | 0.0026971 | 0.00817424 | 0.00546424 | 0.0174125 | 0.977618 | 0.761938 |
| condenser_duty_kW | 1 | 9.07453 | 23.4399 | 11.3181 | 28.8315 | 0.998227 | 0.986683 |
| condenser_duty_kW | 2 | 9.55826 | 27.7572 | 11.8683 | 34.6436 | 0.997953 | 0.984311 |
| condenser_duty_kW | 3 | 9.846 | 23.9663 | 12.3409 | 29.8521 | 0.99775 | 0.989003 |
| condenser_duty_kW | 4 | 9.40753 | 26.8335 | 11.6911 | 35.1256 | 0.998096 | 0.980695 |
| condenser_duty_kW | 5 | 9.32837 | 23.3105 | 11.7082 | 27.7412 | 0.998076 | 0.988492 |
| reboiler_duty_kW | 1 | 32.7814 | 85.6727 | 54.3746 | 144.492 | 0.98275 | 0.860164 |
| reboiler_duty_kW | 2 | 33.1008 | 104.468 | 57.0625 | 166.039 | 0.978996 | 0.868229 |
| reboiler_duty_kW | 3 | 33.1881 | 84.5175 | 55.8395 | 152.758 | 0.981015 | 0.868344 |
| reboiler_duty_kW | 4 | 35.2139 | 81.5188 | 60.3117 | 121.08 | 0.979059 | 0.89175 |
| reboiler_duty_kW | 5 | 32.6039 | 87.6256 | 55.9574 | 142.873 | 0.981604 | 0.867694 |

Interpretation: the fold table exposes target-specific variability. Random forests normally fit the training folds closely; the train-versus-validation gap should therefore be read with the OOF metrics and fold spread, not training fit alone.

### Baseline summary
| target | MAE_mean | MAE_std | RMSE_mean | RMSE_std | R2_mean | R2_std | train_R2_mean | target_range | NRMSE_range | R2_gap |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.0109639 | 0.00140356 | 0.0154555 | 0.00238093 | 0.981346 | 0.00520307 | 0.99712 | 0.452021 | 0.0341921 | 0.0157737 |
| bottoms_benzene_purity | 0.00697487 | 0.0012785 | 0.0142187 | 0.00285678 | 0.841037 | 0.0556286 | 0.97444 | 0.231903 | 0.0613129 | 0.133403 |
| condenser_duty_kW | 25.0615 | 2.07977 | 31.2388 | 3.4151 | 0.985837 | 0.00341186 | 0.99802 | 1235.26 | 0.0252893 | 0.0121836 |
| reboiler_duty_kW | 88.7606 | 9.05539 | 145.448 | 16.4222 | 0.871236 | 0.0119725 | 0.980685 | 2207.89 | 0.0658768 | 0.109449 |

Interpretation: range-normalized RMSE makes native-unit targets comparable. The baseline identifies which outputs are intrinsically harder for the untuned forest and establishes the benefit of the later search.

## 4. Tuned Model Performance
| target | MAE | RMSE | R2 | target_range | NRMSE_range | best_parameters |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| distillate_benzene_purity | 0.0109303 | 0.0154948 | 0.981671 | 0.452021 | 0.0342791 | {'max_depth': 20, 'max_features': 1.0, 'min_samples_leaf': 1, 'min_samples_split': 2, 'n_estimators': 300} |
| bottoms_benzene_purity | 0.00694351 | 0.014381 | 0.844047 | 0.231903 | 0.0620127 | {'max_depth': None, 'max_features': 1.0, 'min_samples_leaf': 1, 'min_samples_split': 2, 'n_estimators': 500} |
| condenser_duty_kW | 24.8 | 31.0728 | 0.986279 | 1235.26 | 0.0251549 | {'max_depth': 10, 'max_features': 1.0, 'min_samples_leaf': 1, 'min_samples_split': 2, 'n_estimators': 500} |
| reboiler_duty_kW | 87.4312 | 144.671 | 0.874701 | 2207.89 | 0.0655246 | {'max_depth': 10, 'max_features': 1.0, 'min_samples_leaf': 2, 'min_samples_split': 2, 'n_estimators': 500} |

Interpretation: distillate purity and condenser duty have the tightest OOF agreement. Bottoms purity is now substantially more predictable than in the Ridge reference, supporting the presence of nonlinear or interaction effects. Reboiler duty also benefits from the forest, although its native-unit error remains large.

## 5. Random Forest Versus Ridge
| target | MAE | RMSE | R2 | NRMSE_range | Ridge_R2 | R2_change_vs_Ridge |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.0109303 | 0.0154948 | 0.981671 | 0.0342791 | 0.975552 | 0.0061194 |
| bottoms_benzene_purity | 0.00694351 | 0.014381 | 0.844047 | 0.0620127 | 0.483155 | 0.360892 |
| condenser_duty_kW | 24.8 | 31.0728 | 0.986279 | 0.0251549 | 0.993083 | -0.00680403 |
| reboiler_duty_kW | 87.4312 | 144.671 | 0.874701 | 0.0655246 | 0.756604 | 0.118097 |

Interpretation: positive `R2_change_vs_Ridge` indicates an improvement over the reported tuned Ridge reference. The largest gain is expected for bottoms purity, while condenser duty is the exception where the linear Ridge model remains better.

## 6. Fold Stability and Overfitting
### Tuned fold stability
| target | MAE_mean | MAE_std | RMSE_mean | RMSE_std | R2_mean | R2_std |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.0109303 | 0.00129847 | 0.0153623 | 0.0022609 | 0.981599 | 0.00487601 |
| bottoms_benzene_purity | 0.00694351 | 0.00118239 | 0.0141674 | 0.00276063 | 0.842343 | 0.0535566 |
| condenser_duty_kW | 24.8 | 2.21913 | 30.912 | 3.5291 | 0.986121 | 0.00344683 |
| reboiler_duty_kW | 87.4312 | 8.95211 | 144.033 | 15.1763 | 0.873595 | 0.0114667 |
### Train versus OOF performance
| model | feature_set | target_strategy | target | MAE | RMSE | R2 | NRMSE_range | best_parameters | target_range | train_MAE | train_RMSE | train_R2 | R2_gap |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| Random Forest | F0_7 | target_specific | distillate_benzene_purity | 0.0109303 | 0.0154948 | 0.981671 | 0.0342791 | {'max_depth': 20, 'max_features': 1.0, 'min_samples_leaf': 1, 'min_samples_split': 2, 'n_estimators': 300} | 0.452021 | 0.00387029 | 0.00559797 | 0.997608 | 0.0159363 |
| Random Forest | F0_7 | target_specific | bottoms_benzene_purity | 0.00694351 | 0.014381 | 0.844047 | 0.0620127 | {'max_depth': None, 'max_features': 1.0, 'min_samples_leaf': 1, 'min_samples_split': 2, 'n_estimators': 500} | 0.231903 | 0.00259236 | 0.00558752 | 0.976457 | 0.13241 |
| Random Forest | F0_7 | target_specific | condenser_duty_kW | 24.8 | 31.0728 | 0.986279 | 0.0251549 | {'max_depth': 10, 'max_features': 1.0, 'min_samples_leaf': 1, 'min_samples_split': 2, 'n_estimators': 500} | 1235.26 | 8.58892 | 10.7192 | 0.998367 | 0.0120882 |
| Random Forest | F0_7 | target_specific | reboiler_duty_kW | 87.4312 | 144.671 | 0.874701 | 0.0655246 | {'max_depth': 10, 'max_features': 1.0, 'min_samples_leaf': 2, 'min_samples_split': 2, 'n_estimators': 500} | 2207.89 | 37.9942 | 65.987 | 0.973932 | 0.0992317 |

Interpretation: fold standard deviations indicate how sensitive each target is to the particular validation split. The train-to-OOF `R2_gap` is a direct overfitting warning: larger positive gaps mean the forest explains training variation that does not carry through to held-out rows.

## 7. Configuration-Wise OOF Results
| configuration | samples | distillate_benzene_purity_MAE | distillate_benzene_purity_RMSE | distillate_benzene_purity_R2 | bottoms_benzene_purity_MAE | bottoms_benzene_purity_RMSE | bottoms_benzene_purity_R2 | condenser_duty_kW_MAE | condenser_duty_kW_RMSE | condenser_duty_kW_R2 | reboiler_duty_kW_MAE | reboiler_duty_kW_RMSE | reboiler_duty_kW_R2 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C01 | 84 | 0.0129411 | 0.0169026 | 0.973024 | 0.00963133 | 0.0165708 | 0.809203 | 27.4128 | 33.1079 | 0.983513 | 105.641 | 162.212 | 0.851877 |
| C02 | 84 | 0.00813827 | 0.0116187 | 0.989901 | 0.00687275 | 0.012756 | 0.860683 | 24.0592 | 29.3528 | 0.988393 | 70.9933 | 111.908 | 0.918199 |
| C03 | 83 | 0.0102708 | 0.0145996 | 0.983502 | 0.0069917 | 0.0140007 | 0.849572 | 23.7703 | 30.4533 | 0.98603 | 86.3745 | 153.68 | 0.858652 |
| C04 | 83 | 0.0105361 | 0.0144842 | 0.985369 | 0.00454093 | 0.00940827 | 0.918845 | 27.7932 | 34.9062 | 0.983678 | 87.3837 | 141.423 | 0.86065 |
| C05 | 83 | 0.0114487 | 0.0164535 | 0.979594 | 0.00599659 | 0.0152247 | 0.790017 | 23.399 | 30.1674 | 0.986815 | 83.4107 | 134.581 | 0.887486 |
| C06 | 83 | 0.0122563 | 0.0180806 | 0.976469 | 0.0075962 | 0.0169397 | 0.756884 | 22.3428 | 27.9131 | 0.989024 | 90.7623 | 158.265 | 0.873982 |

Interpretation: these rows use OOF predictions and therefore show whether accuracy changes across the six stage/feed-stage configurations. A configuration with high MAE or low R2 is a localized weakness that pooled metrics can hide; it should receive extra validation before deployment.

## 8. Feature Importance
### Impurity-based importance
| distillate_benzene_purity | bottoms_benzene_purity | condenser_duty_kW | reboiler_duty_kW |
| ---: | ---: | ---: | ---: |
| 0.00545308 | 0.0721118 | 0.00187218 | 0.410585 |
| 0.00241533 | 0.0163296 | 0.00234507 | 0.12412 |
| 0.530679 | 0.395127 | 0.00279629 | 0.0286346 |
| 0.00347273 | 0.031464 | 0.345155 | 0.154477 |
| 0.453422 | 0.390558 | 0.645991 | 0.277279 |
| 0.00228912 | 0.0474577 | 0.000908066 | 0.00235164 |
| 0.00226896 | 0.0469521 | 0.00093266 | 0.00255251 |
### Cross-validated permutation importance
| target | feature | permutation_importance |
| :--- | :--- | ---: |
| bottoms_benzene_purity | input_bottoms_rate_kmol_h | 0.0257645 |
| bottoms_benzene_purity | input_feed_benzene_fraction | 0.0191719 |
| bottoms_benzene_purity | input_feed_temperature_C | 0.00305847 |
| bottoms_benzene_purity | input_num_stages | 0.00216726 |
| bottoms_benzene_purity | input_feed_stage | 0.00210118 |
| bottoms_benzene_purity | input_reflux_ratio | 0.000850419 |
| bottoms_benzene_purity | input_feed_pressure_bar | 0.000103712 |
| condenser_duty_kW | input_bottoms_rate_kmol_h | 263.56 |
| condenser_duty_kW | input_reflux_ratio | 190.676 |
| condenser_duty_kW | input_feed_benzene_fraction | 3.1142 |
| condenser_duty_kW | input_feed_pressure_bar | -0.238563 |
| condenser_duty_kW | input_num_stages | -0.286825 |
| condenser_duty_kW | input_feed_stage | -0.298335 |
| condenser_duty_kW | input_feed_temperature_C | -0.314874 |
| distillate_benzene_purity | input_feed_benzene_fraction | 0.100571 |
| distillate_benzene_purity | input_bottoms_rate_kmol_h | 0.0931299 |
| distillate_benzene_purity | input_feed_temperature_C | 0.00148094 |
| distillate_benzene_purity | input_reflux_ratio | 0.000697006 |
| distillate_benzene_purity | input_num_stages | 0.000572366 |
| distillate_benzene_purity | input_feed_stage | 0.000555609 |
| distillate_benzene_purity | input_feed_pressure_bar | -0.000116872 |
| reboiler_duty_kW | input_feed_temperature_C | 247.128 |
| reboiler_duty_kW | input_bottoms_rate_kmol_h | 173.209 |
| reboiler_duty_kW | input_reflux_ratio | 110.712 |
| reboiler_duty_kW | input_feed_pressure_bar | 74.4096 |
| reboiler_duty_kW | input_feed_benzene_fraction | 14.4941 |
| reboiler_duty_kW | input_num_stages | -0.189047 |
| reboiler_duty_kW | input_feed_stage | -0.294287 |

Interpretation: impurity importance measures split usage inside the refit forest, whereas permutation importance measures the validation RMSE increase when a feature is shuffled. Features that rank highly by both methods are the most consistent predictors. Neither measure is causal, and correlated inputs can share or mask importance.

## 9. Residual Diagnostics
| count | mean | std | min | 25% | 50% | 75% | max |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | -0.00010804 | 0.01551 | -0.0920031 | -0.00777424 | 0.000676994 | 0.00799508 | 0.0466832 |
| 500 | 0.000127921 | 0.0143948 | -0.0455321 | -0.00388715 | -0.00131132 | -1.97862e-05 | 0.108236 |
| 500 | 1.30164 | 31.0766 | -87.2617 | -21.2009 | -1.24701 | 21.3136 | 122.71 |
| 500 | 1.74455 | 144.805 | -540.373 | -50.0055 | -11.9934 | 35.0423 | 684.625 |

Interpretation: residual means and medians indicate average bias; standard deviation and quartiles describe typical spread; extrema identify difficult cases. In the residual plots, balanced scatter around zero supports low bias, while curvature, funnels, or configuration bands suggest remaining structure.

## 10. Saved Figures

The figures below are regenerated from the persisted models and OOF predictions. Titles, axis labels, and filenames identify the statistic and validation basis.

### Oof Actual Versus Predicted
![OOF actual versus predicted](../figures/06_rf_oof_actual_vs_predicted.png)

Interpretation: see the corresponding diagnostic section above; this view is a visual check of the reported table values.


### Oof Residuals Versus Prediction
![OOF residuals versus prediction](../figures/07_rf_oof_residuals.png)

Interpretation: see the corresponding diagnostic section above; this view is a visual check of the reported table values.


### Oof Mae By Configuration
![OOF MAE by configuration](../figures/08_rf_configuration_mae.png)

Interpretation: see the corresponding diagnostic section above; this view is a visual check of the reported table values.


### Impurity-Based Feature Importance
![impurity-based feature importance](../figures/09_rf_impurity_feature_importance.png)

Interpretation: see the corresponding diagnostic section above; this view is a visual check of the reported table values.


### Cross-Validated Permutation Importance
![cross-validated permutation importance](../figures/10_rf_permutation_importance.png)

Interpretation: see the corresponding diagnostic section above; this view is a visual check of the reported table values.


### Oof Residual Distributions
![OOF residual distributions](../figures/11_rf_residual_histograms.png)

Interpretation: see the corresponding diagnostic section above; this view is a visual check of the reported table values.


## 11. Final Model Record

- Model family: `RandomForestRegressor`.
- Feature set: F0_7 baseline inputs.
- Target strategy: one model per target.
- Scaling: none.
- Cross-validation: shuffled five-fold KFold, random state 42.
- Selection metric: RMSE.
- Artifact status: development candidate, not final.
- Independent validation: false.

## 12. Conclusions and Use Guidance

The target-specific Random Forest is a strong development surrogate for distillate purity, bottoms purity, and reboiler duty over the sampled domain. Condenser duty is also accurate, but the Ridge reference performs better for that target. Before deployment, inspect the configuration-specific errors, confirm importance stability, run an independent validation DOE, and verify that predictions remain physically plausible outside the sampled ranges.
