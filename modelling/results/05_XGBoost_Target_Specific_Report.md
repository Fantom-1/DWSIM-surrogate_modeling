# XGBoost Target-Specific Modeling Report

## 1. Executive Summary

This report documents the executed results in `05_XGBoost_Target_Specific.ipynb`. Four target-specific `XGBRegressor` models use seven baseline process inputs and five-fold shuffled out-of-fold validation on 500 development samples. No independent validation set was used.

XGBoost is the strongest development model for all four targets in the notebook comparison: distillate benzene purity (`R2 = 0.9854`, range-normalized RMSE `3.06%`), bottoms benzene purity (`R2 = 0.8781`, `5.48%`), condenser duty (`R2 = 0.9965`, `1.27%`), and reboiler duty (`R2 = 0.9253`, `5.06%`).

## 2. Dataset and Experimental Design

- Inputs: 7 baseline features: `input_feed_temperature_C, input_feed_pressure_bar, input_feed_benzene_fraction, input_reflux_ratio, input_bottoms_rate_kmol_h, input_num_stages, input_feed_stage`.
- Targets: `distillate_benzene_purity, bottoms_benzene_purity, condenser_duty_kW, reboiler_duty_kW`.
- Samples: 500.
- Validation: five fixed shuffled K-fold splits, random state 42; 400 training and 100 validation rows per fold.
- Model strategy: one boosted-tree model per target; no feature scaling.
- Tuning: `GridSearchCV`, RMSE scoring, 24 combinations per target and 480 total CV fits.
- Independent validation: not used.

Interpretation: OOF predictions are produced for rows excluded from the corresponding fold fit, so the reported metrics and residuals are more informative than in-sample diagnostics. They still estimate performance only within the sampled development domain.

## 3. Tuned Out-of-Fold Performance
| model | feature_set | target_strategy | target | MAE | RMSE | R2 | NRMSE_range |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| XGBoost | F0_7 | target_specific | distillate_benzene_purity | 0.00965676 | 0.0138479 | 0.985361 | 0.0306355 |
| XGBoost | F0_7 | target_specific | bottoms_benzene_purity | 0.0068048 | 0.0127159 | 0.87807 | 0.0548327 |
| XGBoost | F0_7 | target_specific | condenser_duty_kW | 12.4893 | 15.659 | 0.996515 | 0.0126767 |
| XGBoost | F0_7 | target_specific | reboiler_duty_kW | 68.6881 | 111.686 | 0.925323 | 0.0505852 |

Interpretation: condenser duty is the most predictable target by both R2 and range-normalized RMSE. Distillate purity is also highly accurate. Bottoms purity and reboiler duty show the largest remaining errors, although both are modeled strongly relative to the Ridge and Random Forest references.

## 4. Selected Hyperparameters
| target | best_parameters |
| :--- | :--- |
| distillate_benzene_purity | {'colsample_bytree': 0.8, 'learning_rate': 0.1, 'max_depth': 2, 'min_child_weight': 3, 'n_estimators': 400, 'subsample': 0.8} |
| bottoms_benzene_purity | {'colsample_bytree': 0.8, 'learning_rate': 0.1, 'max_depth': 4, 'min_child_weight': 3, 'n_estimators': 400, 'subsample': 0.8} |
| condenser_duty_kW | {'colsample_bytree': 0.8, 'learning_rate': 0.05, 'max_depth': 2, 'min_child_weight': 1, 'n_estimators': 400, 'subsample': 0.8} |
| reboiler_duty_kW | {'colsample_bytree': 0.8, 'learning_rate': 0.1, 'max_depth': 2, 'min_child_weight': 3, 'n_estimators': 400, 'subsample': 0.8} |

Interpretation: all selected models use 400 boosting rounds and 0.8 row/feature subsampling. Shallow depth 2 is selected for distillate purity, condenser duty, and reboiler duty, while depth 4 is selected for bottoms purity, allowing more interaction structure for that target.

## 5. Fold Stability
### Fold-level results
| target | fold | MAE | RMSE | R2 |
| :--- | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 1 | 0.0106214 | 0.0137545 | 0.985519 |
| distillate_benzene_purity | 2 | 0.00909044 | 0.0138793 | 0.986404 |
| distillate_benzene_purity | 3 | 0.0101518 | 0.0148137 | 0.982651 |
| distillate_benzene_purity | 4 | 0.00790631 | 0.0103113 | 0.991791 |
| distillate_benzene_purity | 5 | 0.0105139 | 0.0158501 | 0.979833 |
| bottoms_benzene_purity | 1 | 0.00751454 | 0.0138845 | 0.826433 |
| bottoms_benzene_purity | 2 | 0.00749213 | 0.0129815 | 0.868219 |
| bottoms_benzene_purity | 3 | 0.00664498 | 0.0127313 | 0.914256 |
| bottoms_benzene_purity | 4 | 0.00582008 | 0.00945285 | 0.914544 |
| bottoms_benzene_purity | 5 | 0.00655226 | 0.0139903 | 0.846318 |
| condenser_duty_kW | 1 | 12.0462 | 14.7447 | 0.996517 |
| condenser_duty_kW | 2 | 12.3206 | 15.4055 | 0.996897 |
| condenser_duty_kW | 3 | 12.9558 | 16.0339 | 0.996828 |
| condenser_duty_kW | 4 | 12.4371 | 16.5345 | 0.995722 |
| condenser_duty_kW | 5 | 12.6868 | 15.5179 | 0.996399 |
| reboiler_duty_kW | 1 | 76.7145 | 130.53 | 0.885884 |
| reboiler_duty_kW | 2 | 81.6433 | 128.944 | 0.92053 |
| reboiler_duty_kW | 3 | 57.3839 | 95.5687 | 0.94847 |
| reboiler_duty_kW | 4 | 62.4785 | 100.217 | 0.925841 |
| reboiler_duty_kW | 5 | 65.2206 | 97.611 | 0.938244 |
### Stability summary
| target | MAE_mean | MAE_std | RMSE_mean | RMSE_std | R2_mean | R2_std |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.00965676 | 0.00115055 | 0.0137218 | 0.00208442 | 0.98524 | 0.00448011 |
| bottoms_benzene_purity | 0.0068048 | 0.000713292 | 0.0126081 | 0.00184729 | 0.873954 | 0.0397702 |
| condenser_duty_kW | 12.4893 | 0.347915 | 15.6473 | 0.675755 | 0.996473 | 0.00046821 |
| reboiler_duty_kW | 68.6881 | 10.132 | 110.574 | 17.5795 | 0.923794 | 0.0238207 |

Interpretation: fold standard deviations show how much scores change with the validation split. Small variation supports stable use across the sampled domain; larger variation identifies targets for additional DOE coverage and independent testing.

## 6. Overfitting Diagnostics
| target | train_MAE | train_RMSE | train_R2 | OOF_RMSE | OOF_R2 | R2_gap |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.004389 | 0.00583493 | 0.997401 | 0.0138479 | 0.985361 | 0.0120402 |
| bottoms_benzene_purity | 0.000489332 | 0.000651084 | 0.99968 | 0.0127159 | 0.87807 | 0.12161 |
| condenser_duty_kW | 6.26742 | 8.08996 | 0.99907 | 15.659 | 0.996515 | 0.00255452 |
| reboiler_duty_kW | 28.0996 | 41.1286 | 0.989873 | 111.686 | 0.925323 | 0.0645501 |

Interpretation: the train-to-OOF R2 gap is the main warning signal. A positive gap means the refit model explains more training variation than held-out variation. These gaps should be considered alongside OOF residual plots rather than used as a standalone deployment decision.

## 7. Comparison with Ridge and Random Forest
| target | Ridge_R2 | Ridge_RMSE | RF_R2 | RF_RMSE | XGB_R2 | XGB_RMSE | R2_leader | RMSE_leader |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| distillate_benzene_purity | 0.975552 | 0.0178955 | 0.981671 | 0.0154948 | 0.985361 | 0.0138479 | XGB | XGB |
| bottoms_benzene_purity | 0.483155 | 0.0261801 | 0.844047 | 0.014381 | 0.87807 | 0.0127159 | XGB | XGB |
| condenser_duty_kW | 0.993083 | 22.062 | 0.986279 | 31.0728 | 0.996515 | 15.659 | XGB | XGB |
| reboiler_duty_kW | 0.756604 | 201.634 | 0.874701 | 144.671 | 0.925323 | 111.686 | XGB | XGB |

Interpretation: `R2_leader` and `RMSE_leader` identify the best development model by each metric. XGBoost leads each target in this comparison, indicating that boosted nonlinear interactions capture useful structure beyond the baseline linear and bagged-tree models.

## 8. Configuration-Wise OOF Results
| configuration | samples | distillate_benzene_purity_MAE | distillate_benzene_purity_RMSE | distillate_benzene_purity_R2 | bottoms_benzene_purity_MAE | bottoms_benzene_purity_RMSE | bottoms_benzene_purity_R2 | condenser_duty_kW_MAE | condenser_duty_kW_RMSE | condenser_duty_kW_R2 | reboiler_duty_kW_MAE | reboiler_duty_kW_RMSE | reboiler_duty_kW_R2 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C01 | 84 | 0.00903753 | 0.0127583 | 0.984631 | 0.0080126 | 0.0128148 | 0.885893 | 12.1963 | 14.92 | 0.996652 | 75.9043 | 117.892 | 0.921761 |
| C02 | 84 | 0.00796627 | 0.0109914 | 0.990963 | 0.00731006 | 0.013018 | 0.8549 | 12.498 | 14.889 | 0.997014 | 58.9858 | 95.9515 | 0.939864 |
| C03 | 83 | 0.00905796 | 0.01339 | 0.986123 | 0.00603625 | 0.0124783 | 0.880508 | 12.2024 | 15.6237 | 0.996323 | 74.5478 | 123.282 | 0.909039 |
| C04 | 83 | 0.00939723 | 0.0122368 | 0.989557 | 0.00532687 | 0.00877205 | 0.92945 | 13.7695 | 18.1089 | 0.995607 | 66.4664 | 104.525 | 0.923879 |
| C05 | 83 | 0.0105697 | 0.0155652 | 0.981738 | 0.00622219 | 0.0123321 | 0.862229 | 11.6927 | 14.1995 | 0.997079 | 58.7453 | 93.6288 | 0.945543 |
| C06 | 83 | 0.0119398 | 0.0172306 | 0.978629 | 0.00790019 | 0.0158623 | 0.786824 | 12.5802 | 15.9321 | 0.996424 | 77.5092 | 129.884 | 0.915127 |

Interpretation: configuration-specific rows reveal whether accuracy changes across C01-C06. For example, C06 has the weakest distillate and bottoms purity R2, while C05 has the strongest reboiler and condenser results. These local differences matter when a surrogate will be used across all column configurations.

## 9. Feature Importance
### Gain-based importance
| feature | distillate_benzene_purity | bottoms_benzene_purity | condenser_duty_kW | reboiler_duty_kW |
| :--- | ---: | ---: | ---: | ---: |
| input_feed_temperature_C | 0.00938689 | 0.0911241 | 0.000386621 | 0.291233 |
| input_feed_pressure_bar | 0.00373501 | 0.0218594 | 0.00040292 | 0.10419 |
| input_feed_benzene_fraction | 0.563415 | 0.311645 | 0.0129838 | 0.0521013 |
| input_reflux_ratio | 0.0052232 | 0.0456011 | 0.33918 | 0.220838 |
| input_bottoms_rate_kmol_h | 0.378 | 0.276666 | 0.64617 | 0.315787 |
| input_num_stages | 0.0232974 | 0.164148 | 0.000588579 | 0.00827701 |
| input_feed_stage | 0.0169418 | 0.088956 | 0.000288483 | 0.00757412 |
### Cross-validated permutation importance
| target | feature | permutation_importance |
| :--- | :--- | ---: |
| bottoms_benzene_purity | input_bottoms_rate_kmol_h | 0.027015 |
| bottoms_benzene_purity | input_feed_benzene_fraction | 0.0207645 |
| bottoms_benzene_purity | input_num_stages | 0.00567828 |
| bottoms_benzene_purity | input_feed_temperature_C | 0.00514907 |
| bottoms_benzene_purity | input_reflux_ratio | 0.00257597 |
| bottoms_benzene_purity | input_feed_pressure_bar | 0.000701511 |
| bottoms_benzene_purity | input_feed_stage | 0.000519124 |
| condenser_duty_kW | input_bottoms_rate_kmol_h | 279.599 |
| condenser_duty_kW | input_reflux_ratio | 206.322 |
| condenser_duty_kW | input_feed_benzene_fraction | 17.8224 |
| condenser_duty_kW | input_feed_temperature_C | 0.0853673 |
| condenser_duty_kW | input_num_stages | 0.00773493 |
| condenser_duty_kW | input_feed_stage | -0.000599231 |
| condenser_duty_kW | input_feed_pressure_bar | -0.0793633 |
| distillate_benzene_purity | input_feed_benzene_fraction | 0.102653 |
| distillate_benzene_purity | input_bottoms_rate_kmol_h | 0.0955702 |
| distillate_benzene_purity | input_feed_temperature_C | 0.00289777 |
| distillate_benzene_purity | input_num_stages | 0.00250566 |
| distillate_benzene_purity | input_reflux_ratio | 0.00141818 |
| distillate_benzene_purity | input_feed_stage | 0.000310629 |
| distillate_benzene_purity | input_feed_pressure_bar | 0.000271589 |
| reboiler_duty_kW | input_feed_temperature_C | 289.38 |
| reboiler_duty_kW | input_bottoms_rate_kmol_h | 204.501 |
| reboiler_duty_kW | input_reflux_ratio | 141.255 |
| reboiler_duty_kW | input_feed_pressure_bar | 103.896 |
| reboiler_duty_kW | input_feed_benzene_fraction | 38.7573 |
| reboiler_duty_kW | input_feed_stage | -0.282105 |
| reboiler_duty_kW | input_num_stages | -0.472305 |

Interpretation: gain-based importance summarizes how much each feature contributes to tree splits. Permutation importance instead measures the increase in validation RMSE when a feature is shuffled. Agreement between the two methods is stronger evidence of predictive relevance; neither is a causal sensitivity analysis, especially when inputs are correlated.

## 10. Residual Diagnostics
| count | mean | std | min | 25% | 50% | 75% | max |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | 9.13719e-05 | 0.0138614 | -0.091477 | -0.00721462 | -0.00066853 | 0.00756591 | 0.0399368 |
| 500 | 0.000152672 | 0.0127277 | -0.0352203 | -0.0040828 | -0.000308606 | 0.00169171 | 0.100635 |
| 500 | -0.417382 | 15.6691 | -44.4182 | -11.9266 | -1.4222 | 9.33712 | 55.9999 |
| 500 | 3.25118 | 111.751 | -344.856 | -39.6062 | -5.6106 | 34.4172 | 449.437 |

Interpretation: residual means and medians indicate average bias, while spread and extreme values show uncertainty and difficult cases. A balanced cloud around zero in the residual plot supports low systematic bias; curvature, funnels, or configuration bands indicate remaining structure.

## 11. Saved Figures

### Oof Actual Versus Predicted
![OOF actual versus predicted](../figures/12_xgb_oof_actual_vs_predicted.png)

Interpretation: this figure provides a visual check of the corresponding metrics or rankings reported above.


### Oof Residuals Versus Prediction
![OOF residuals versus prediction](../figures/13_xgb_oof_residuals.png)

Interpretation: this figure provides a visual check of the corresponding metrics or rankings reported above.


### Oof Mae By Configuration
![OOF MAE by configuration](../figures/14_xgb_configuration_mae.png)

Interpretation: this figure provides a visual check of the corresponding metrics or rankings reported above.


### Gain-Based Feature Importance
![gain-based feature importance](../figures/15_xgb_feature_importance.png)

Interpretation: this figure provides a visual check of the corresponding metrics or rankings reported above.


### Cross-Validated Permutation Importance
![cross-validated permutation importance](../figures/16_xgb_permutation_importance.png)

Interpretation: this figure provides a visual check of the corresponding metrics or rankings reported above.


### Oof Residual Distributions
![OOF residual distributions](../figures/17_xgb_residual_histograms.png)

Interpretation: this figure provides a visual check of the corresponding metrics or rankings reported above.


## 12. Final Model Record

- Model family: `XGBRegressor`.
- Feature set: F0_7 baseline inputs.
- Target strategy: one model per target.
- Scaling: none.
- Cross-validation: shuffled five-fold KFold, random state 42, fixed folds.
- Selection metric: RMSE.
- Independent validation: false.
- Artifact status: development candidate, not final.

## 13. Conclusions and Use Guidance

The XGBoost target-specific models are the strongest of the three compared development surrogates for all four outputs. They are especially effective for condenser duty and distillate purity, while bottoms purity and reboiler duty still warrant configuration-level review. Before deployment, run the untouched validation DOE, check physical plausibility and extrapolation behavior, and reassess feature-importance stability on new samples.
