# RBF-SVR Target-Specific Modeling Report

## 1. Executive Summary

This report documents the executed results in `06_RBF_SVR_Target_Specific.ipynb`. Four target-specific RBF-kernel SVR pipelines use seven baseline process inputs and five-fold shuffled out-of-fold validation on 500 development samples. No independent validation set was used.

The SVR models provide very strong development-domain accuracy for distillate benzene purity (`R2 = 0.9934`, range-normalized RMSE `2.05%`), bottoms benzene purity (`R2 = 0.8978`, `5.02%`), and condenser duty (`R2 = 0.9942`, `1.63%`). Reboiler duty is the limiting target (`R2 = 0.7611`, `9.05%`).

## 2. Dataset and Experimental Design

- Inputs: 7 baseline features: `input_feed_temperature_C, input_feed_pressure_bar, input_feed_benzene_fraction, input_reflux_ratio, input_bottoms_rate_kmol_h, input_num_stages, input_feed_stage`.
- Targets: `distillate_benzene_purity, bottoms_benzene_purity, condenser_duty_kW, reboiler_duty_kW`.
- Samples: 500.
- Validation: five fixed shuffled K-fold splits, random state 42; 400 training and 100 validation rows per fold.
- Pipeline: `StandardScaler` followed by `SVR(kernel='rbf')`; scaling is fitted within each training fold.
- Tuning: `GridSearchCV`, RMSE scoring, 27 parameter combinations per target and 540 total CV fits.
- Independent validation: not used.

Interpretation: the pipeline prevents scale differences among temperature, pressure, flow, stage, and ratio inputs from distorting the RBF distance calculation. OOF predictions evaluate rows excluded from their fold-specific fit, but the results remain development-domain estimates.

## 3. Tuned Out-of-Fold Performance
| target | MAE | RMSE | R2 | NRMSE_range |
| :--- | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.0056258 | 0.00926896 | 0.993441 | 0.0205056 |
| bottoms_benzene_purity | 0.00625531 | 0.0116433 | 0.897772 | 0.0502076 |
| condenser_duty_kW | 13.0768 | 20.1826 | 0.994211 | 0.0163387 |
| reboiler_duty_kW | 118.028 | 199.766 | 0.761093 | 0.0904782 |

Interpretation: purity targets are predicted most accurately, with small normalized errors. Condenser duty is also highly predictable. Reboiler duty has much larger native-unit and normalized error, indicating that this feature set and kernel configuration leave more unexplained variation for that target.

## 4. Selected Hyperparameters
| target | best_parameters |
| :--- | :--- |
| distillate_benzene_purity | {'svr__C': 1, 'svr__epsilon': 0.001, 'svr__gamma': 0.1} |
| bottoms_benzene_purity | {'svr__C': 1, 'svr__epsilon': 0.001, 'svr__gamma': 0.1} |
| condenser_duty_kW | {'svr__C': 100, 'svr__epsilon': 0.05, 'svr__gamma': 0.01} |
| reboiler_duty_kW | {'svr__C': 100, 'svr__epsilon': 0.001, 'svr__gamma': 'scale'} |

Interpretation: both purity models use `C=1`, `gamma=0.1`, and a narrow epsilon tube (`0.001`), favoring a flexible local response with modest regularization. Condenser duty uses higher `C`, lower `gamma`, and a wider epsilon tube, while reboiler duty uses higher `C` with `gamma='scale'`. These choices are target-specific and were selected by RMSE.

## 5. Fold Stability
### Fold-level results
| target | fold | MAE | RMSE | R2 |
| :--- | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 1 | 0.00502357 | 0.00807143 | 0.995013 |
| distillate_benzene_purity | 2 | 0.00609352 | 0.00973971 | 0.993305 |
| distillate_benzene_purity | 3 | 0.00598007 | 0.00863452 | 0.994106 |
| distillate_benzene_purity | 4 | 0.00455497 | 0.00679501 | 0.996435 |
| distillate_benzene_purity | 5 | 0.00647687 | 0.0121996 | 0.988053 |
| bottoms_benzene_purity | 1 | 0.00616159 | 0.0117022 | 0.876707 |
| bottoms_benzene_purity | 2 | 0.00633076 | 0.0109426 | 0.906364 |
| bottoms_benzene_purity | 3 | 0.00668184 | 0.0125646 | 0.916486 |
| bottoms_benzene_purity | 4 | 0.00503739 | 0.00720695 | 0.950327 |
| bottoms_benzene_purity | 5 | 0.00706496 | 0.0145376 | 0.834058 |
| condenser_duty_kW | 1 | 11.8156 | 17.3264 | 0.995191 |
| condenser_duty_kW | 2 | 13.8445 | 21.9263 | 0.993715 |
| condenser_duty_kW | 3 | 13.4079 | 21.3689 | 0.994365 |
| condenser_duty_kW | 4 | 13.9571 | 21.5993 | 0.9927 |
| condenser_duty_kW | 5 | 12.3589 | 18.2359 | 0.995027 |
| reboiler_duty_kW | 1 | 115.759 | 187.71 | 0.764005 |
| reboiler_duty_kW | 2 | 144.402 | 242.908 | 0.717976 |
| reboiler_duty_kW | 3 | 122.568 | 202.194 | 0.769342 |
| reboiler_duty_kW | 4 | 96.1771 | 154.816 | 0.823024 |
| reboiler_duty_kW | 5 | 111.234 | 201.102 | 0.737872 |
### Persisted stability summary
| target | MAE_mean | MAE_std | RMSE_mean | RMSE_std | R2_mean | R2_std |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| bottoms_benzene_purity | 0.00625531 | 0.00076408 | 0.0113908 | 0.00269642 | 0.896788 | 0.0438304 |
| condenser_duty_kW | 13.0768 | 0.946023 | 20.0914 | 2.14247 | 0.9942 | 0.00102191 |
| distillate_benzene_purity | 0.0056258 | 0.000802801 | 0.00908806 | 0.00203739 | 0.993382 | 0.00319824 |
| reboiler_duty_kW | 118.028 | 17.6418 | 197.746 | 31.6795 | 0.762444 | 0.0396897 |

Interpretation: the fold standard deviations measure sensitivity to the validation split. Reboiler duty has the largest variability, so its aggregate score should be treated with more caution than the tighter purity and condenser-duty results.

## 6. Overfitting Diagnostics
| target | train_MAE | train_RMSE | train_R2 | OOF_RMSE | OOF_R2 | R2_gap |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.00176834 | 0.00340626 | 0.999114 | 0.00926896 | 0.993441 | 0.00567294 |
| bottoms_benzene_purity | 0.00223085 | 0.00507409 | 0.980585 | 0.0116433 | 0.897772 | 0.0828133 |
| condenser_duty_kW | 10.2853 | 16.1574 | 0.99629 | 20.1826 | 0.994211 | 0.00207872 |
| reboiler_duty_kW | 95.2657 | 173.364 | 0.820069 | 199.766 | 0.761093 | 0.0589759 |

Interpretation: the train-to-OOF R2 gap indicates how much apparent fit is lost on held-out rows. A positive gap is expected for flexible nonlinear models; a large gap calls for additional validation and possible regularization before deployment.

## 7. Comparison with Ridge, Random Forest, and XGBoost
| target | Ridge_R2 | Ridge_RMSE | RF_R2 | RF_RMSE | XGB_R2 | XGB_RMSE | SVR_R2 | SVR_RMSE | R2_leader | RMSE_leader |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| distillate_benzene_purity | 0.975552 | 0.0178955 | 0.981671 | 0.0154948 | 0.985361 | 0.0138479 | 0.993441 | 0.00926896 | SVR | SVR |
| bottoms_benzene_purity | 0.483155 | 0.0261801 | 0.844047 | 0.014381 | 0.87807 | 0.0127159 | 0.897772 | 0.0116433 | SVR | SVR |
| condenser_duty_kW | 0.993083 | 22.062 | 0.986279 | 31.0728 | 0.996515 | 15.659 | 0.994211 | 20.1826 | XGB | XGB |
| reboiler_duty_kW | 0.756604 | 201.634 | 0.874701 | 144.671 | 0.925323 | 111.686 | 0.761093 | 199.766 | XGB | XGB |

Interpretation: `R2_leader` and `RMSE_leader` identify the strongest development candidate by each metric. The comparison should be read as a common-domain screening result, not an independent benchmark, because all models use the same development data and CV protocol.

## 8. Configuration-Wise OOF Results
| configuration | samples | distillate_benzene_purity_MAE | distillate_benzene_purity_RMSE | distillate_benzene_purity_R2 | bottoms_benzene_purity_MAE | bottoms_benzene_purity_RMSE | bottoms_benzene_purity_R2 | condenser_duty_kW_MAE | condenser_duty_kW_RMSE | condenser_duty_kW_R2 | reboiler_duty_kW_MAE | reboiler_duty_kW_RMSE | reboiler_duty_kW_R2 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C01 | 84 | 0.00547495 | 0.00873435 | 0.992797 | 0.00437466 | 0.00767069 | 0.959116 | 14.5463 | 22.9833 | 0.992055 | 134.706 | 224.767 | 0.715605 |
| C02 | 84 | 0.00441245 | 0.00720325 | 0.996119 | 0.00481622 | 0.00952221 | 0.922366 | 12.9865 | 20.5372 | 0.994318 | 105.442 | 181.531 | 0.784755 |
| C03 | 83 | 0.00450348 | 0.00769392 | 0.995418 | 0.00579165 | 0.0100371 | 0.922688 | 11.5822 | 16.9413 | 0.995677 | 110.358 | 184.799 | 0.795612 |
| C04 | 83 | 0.00502942 | 0.00769296 | 0.995873 | 0.00682398 | 0.0118761 | 0.870685 | 11.4306 | 18.5126 | 0.995409 | 104.346 | 166.774 | 0.806214 |
| C05 | 83 | 0.00587593 | 0.0090578 | 0.993816 | 0.00627316 | 0.0104905 | 0.900305 | 12.9219 | 17.7054 | 0.995458 | 105.674 | 185.184 | 0.786969 |
| C06 | 83 | 0.00847501 | 0.0136898 | 0.98651 | 0.00949218 | 0.0177064 | 0.734376 | 14.9767 | 23.4344 | 0.992264 | 147.592 | 244.259 | 0.699833 |

Interpretation: configuration-specific results expose local weaknesses hidden by pooled metrics. C06 is notably weaker for both purity targets and reboiler duty, while the condenser-duty errors are comparatively consistent across configurations.

## 9. Feature Sensitivity Diagnostics
| target | feature | permutation_importance |
| :--- | :--- | ---: |
| bottoms_benzene_purity | input_bottoms_rate_kmol_h | 0.0283628 |
| bottoms_benzene_purity | input_feed_benzene_fraction | 0.0218075 |
| bottoms_benzene_purity | input_feed_temperature_C | 0.00747706 |
| bottoms_benzene_purity | input_num_stages | 0.0044349 |
| bottoms_benzene_purity | input_feed_stage | 0.0044349 |
| bottoms_benzene_purity | input_reflux_ratio | 0.00346826 |
| bottoms_benzene_purity | input_feed_pressure_bar | 0.00164728 |
| condenser_duty_kW | input_bottoms_rate_kmol_h | 268.939 |
| condenser_duty_kW | input_reflux_ratio | 199.023 |
| condenser_duty_kW | input_feed_benzene_fraction | 16.2935 |
| condenser_duty_kW | input_feed_temperature_C | 0.0574752 |
| condenser_duty_kW | input_feed_pressure_bar | -0.0495312 |
| condenser_duty_kW | input_feed_stage | -0.0523403 |
| condenser_duty_kW | input_num_stages | -0.0523403 |
| distillate_benzene_purity | input_feed_benzene_fraction | 0.106438 |
| distillate_benzene_purity | input_bottoms_rate_kmol_h | 0.100354 |
| distillate_benzene_purity | input_feed_stage | 0.00856651 |
| distillate_benzene_purity | input_num_stages | 0.00856651 |
| distillate_benzene_purity | input_feed_temperature_C | 0.00695392 |
| distillate_benzene_purity | input_reflux_ratio | 0.00323131 |
| distillate_benzene_purity | input_feed_pressure_bar | 0.00145129 |
| reboiler_duty_kW | input_feed_temperature_C | 143.387 |
| reboiler_duty_kW | input_bottoms_rate_kmol_h | 139.405 |
| reboiler_duty_kW | input_reflux_ratio | 87.9804 |
| reboiler_duty_kW | input_feed_pressure_bar | 38.5258 |
| reboiler_duty_kW | input_feed_benzene_fraction | 14.455 |
| reboiler_duty_kW | input_feed_stage | 12.8804 |
| reboiler_duty_kW | input_num_stages | 12.8804 |

Interpretation: permutation importance reports the validation RMSE increase after shuffling one input. Positive values indicate predictive contribution, but correlated inputs can share importance and the result is not a causal sensitivity.

## 10. Residual Diagnostics
| count | mean | std | min | 25% | 50% | 75% | max |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | -0.000475227 | 0.00926604 | -0.0747239 | -0.00368783 | -0.000135125 | 0.00284677 | 0.040213 |
| 500 | 0.00072694 | 0.0116322 | -0.0371259 | -0.00302399 | 0.000112091 | 0.00353267 | 0.10205 |
| 500 | 3.9803 | 19.806 | -37.9048 | -6.51814 | -0.042949 | 8.32055 | 99.9361 |
| 500 | 42.2074 | 195.451 | -448.285 | -48.6675 | 2.52965 | 52.5203 | 929.293 |

Interpretation: residual means and medians indicate average bias, while quartiles and extrema describe spread and difficult cases. Balanced residual clouds around zero support low systematic bias; structure or widening with prediction suggests remaining nonlinearity or heteroscedasticity.

## 11. Saved Figures

### Oof Actual Versus Predicted
![OOF actual versus predicted](../figures/18_svr_oof_actual_vs_predicted.png)

Interpretation: this figure visually checks the corresponding metrics, configuration errors, feature rankings, or residual statistics reported above.


### Oof Residuals Versus Prediction
![OOF residuals versus prediction](../figures/19_svr_oof_residuals.png)

Interpretation: this figure visually checks the corresponding metrics, configuration errors, feature rankings, or residual statistics reported above.


### Oof Mae By Configuration
![OOF MAE by configuration](../figures/20_svr_configuration_mae.png)

Interpretation: this figure visually checks the corresponding metrics, configuration errors, feature rankings, or residual statistics reported above.


### Cross-Validated Permutation Importance
![cross-validated permutation importance](../figures/21_svr_permutation_importance.png)

Interpretation: this figure visually checks the corresponding metrics, configuration errors, feature rankings, or residual statistics reported above.


### Oof Residual Distributions
![OOF residual distributions](../figures/22_svr_residual_histograms.png)

Interpretation: this figure visually checks the corresponding metrics, configuration errors, feature rankings, or residual statistics reported above.


## 12. Final Model Record

- Model family: RBF-kernel `SVR`.
- Feature set: F0_7 baseline inputs.
- Target strategy: one pipeline per target.
- Preprocessing: `StandardScaler`.
- Cross-validation: shuffled five-fold KFold, random state 42, fixed folds.
- Selection metric: RMSE.
- Independent validation: false.
- Artifact status: development candidate, not final.

## 13. Conclusions and Use Guidance

The RBF-SVR approach is a strong development surrogate for distillate purity, bottoms purity, and condenser duty, with nonlinear scaling handled inside each leakage-safe pipeline. Reboiler duty requires the most caution because its error and fold variability are materially higher. Before deployment, run the independent validation DOE, inspect C06 behavior, check physical plausibility and extrapolation limits, and compare SVR against the other candidates on untouched validation cases.
