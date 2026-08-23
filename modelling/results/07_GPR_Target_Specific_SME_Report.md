# Gaussian Process Regression Target-Specific SME Report

## 1. Executive Summary

This report documents the executed results in `07.ipynb`. Four target-specific Gaussian Process Regression (GPR) pipelines use seven baseline process inputs and five-fold shuffled out-of-fold validation on 500 development samples. No independent validation set was used.

GPR is highly accurate for distillate benzene purity and condenser duty, while bottoms purity and especially reboiler duty retain materially larger error. The model also provides predictive standard deviations, making it useful for screening uncertain operating regions.

## 2. Dataset and Experimental Design

- Inputs: 7 baseline features: `input_feed_temperature_C, input_feed_pressure_bar, input_feed_benzene_fraction, input_reflux_ratio, input_bottoms_rate_kmol_h, input_num_stages, input_feed_stage`.
- Targets: `distillate_benzene_purity, bottoms_benzene_purity, condenser_duty_kW, reboiler_duty_kW`.
- Samples: 500.
- Validation: five fixed shuffled K-fold splits, random state 42; 400 training and 100 validation rows per fold.
- Pipeline: `StandardScaler` followed by `GaussianProcessRegressor(normalize_y=True)`.
- Tuning: `GridSearchCV`, RMSE scoring, 9 kernel/alpha combinations per target and 180 total CV fits.
- Independent validation: not used.

Interpretation: scaling is fitted within each training fold, and OOF predictions are generated for rows excluded from their fold-specific fit. Results therefore estimate performance within the development domain, not final production generalization.

## 3. Tuned Out-of-Fold Performance
| target | MAE | RMSE | R2 | NRMSE_range |
| :--- | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.00460397 | 0.00808408 | 0.995011 | 0.0178843 |
| bottoms_benzene_purity | 0.0052416 | 0.00905306 | 0.938197 | 0.039038 |
| condenser_duty_kW | 1.23695 | 2.0675 | 0.999939 | 0.00167374 |
| reboiler_duty_kW | 74.0223 | 115.366 | 0.920321 | 0.0522517 |

Interpretation: distillate purity and condenser duty have the strongest pooled scores. Bottoms purity is weaker but still useful for development screening. Reboiler duty has the highest normalized error and should drive further validation work.

## 4. Selected Kernels and Noise Parameters
| target | best_parameters |
| :--- | :--- |
| distillate_benzene_purity | {'gpr__alpha': 0.0001, 'gpr__kernel': '1**2 * Matern(length_scale=1, nu=2.5)'} |
| bottoms_benzene_purity | {'gpr__alpha': 0.01, 'gpr__kernel': '1**2 * Matern(length_scale=1, nu=2.5)'} |
| condenser_duty_kW | {'gpr__alpha': 1e-06, 'gpr__kernel': '1**2 * Matern(length_scale=1, nu=2.5)'} |
| reboiler_duty_kW | {'gpr__alpha': 0.01, 'gpr__kernel': '1**2 * Matern(length_scale=1, nu=1.5)'} |

Interpretation: the selected kernels are Matern variants, allowing less-smooth response surfaces than an RBF kernel. The `alpha` value acts as a noise/jitter term and differs by target, reflecting different residual structure and numerical requirements.

## 5. Fold Stability
### Fold-level results
| target | fold | MAE | RMSE | R2 |
| :--- | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 1 | 0.00458089 | 0.00793754 | 0.995177 |
| distillate_benzene_purity | 2 | 0.00476899 | 0.00823977 | 0.995208 |
| distillate_benzene_purity | 3 | 0.00455914 | 0.00727584 | 0.995815 |
| distillate_benzene_purity | 4 | 0.00365924 | 0.00540858 | 0.997741 |
| distillate_benzene_purity | 5 | 0.00545158 | 0.0106617 | 0.990875 |
| bottoms_benzene_purity | 1 | 0.00518559 | 0.00905595 | 0.926163 |
| bottoms_benzene_purity | 2 | 0.00532372 | 0.00925067 | 0.933081 |
| bottoms_benzene_purity | 3 | 0.00546497 | 0.00910218 | 0.956172 |
| bottoms_benzene_purity | 4 | 0.00417407 | 0.00583269 | 0.967465 |
| bottoms_benzene_purity | 5 | 0.00605966 | 0.0111953 | 0.90159 |
| condenser_duty_kW | 1 | 1.27273 | 2.29907 | 0.999915 |
| condenser_duty_kW | 2 | 1.22096 | 1.85232 | 0.999955 |
| condenser_duty_kW | 3 | 1.26489 | 2.04306 | 0.999948 |
| condenser_duty_kW | 4 | 0.991223 | 1.45943 | 0.999967 |
| condenser_duty_kW | 5 | 1.43493 | 2.52029 | 0.999905 |
| reboiler_duty_kW | 1 | 77.5377 | 118.469 | 0.905998 |
| reboiler_duty_kW | 2 | 92.3744 | 144.143 | 0.900691 |
| reboiler_duty_kW | 3 | 71.7304 | 113.396 | 0.927452 |
| reboiler_duty_kW | 4 | 58.5981 | 88.8887 | 0.941658 |
| reboiler_duty_kW | 5 | 69.8707 | 104.759 | 0.928868 |
### Persisted stability summary
| target | MAE_mean | MAE_std | RMSE_mean | RMSE_std | R2_mean | R2_std |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| bottoms_benzene_purity | 0.0052416 | 0.000683485 | 0.00888735 | 0.00192769 | 0.936894 | 0.0258953 |
| condenser_duty_kW | 1.23695 | 0.159605 | 2.03484 | 0.409255 | 0.999938 | 2.65915e-05 |
| distillate_benzene_purity | 0.00460397 | 0.000640454 | 0.00790469 | 0.00189346 | 0.994963 | 0.00251314 |
| reboiler_duty_kW | 74.0223 | 12.3446 | 113.931 | 20.2786 | 0.920934 | 0.0170866 |

Interpretation: fold standard deviations show sensitivity to the held-out split. Reboiler duty has the greatest uncertainty in its aggregate score, while condenser duty is comparatively stable.

## 6. Overfitting Diagnostics
| target | train_R2 | OOF_R2 | R2_gap | train_RMSE | OOF_RMSE |
| :--- | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.999995 | 0.995011 | 0.00498379 | 0.000261943 | 0.00808408 |
| bottoms_benzene_purity | 0.99734 | 0.938197 | 0.0591431 | 0.00187805 | 0.00905306 |
| condenser_duty_kW | 1 | 0.999939 | 6.06946e-05 | 0.0601164 | 2.0675 |
| reboiler_duty_kW | 0.997822 | 0.920321 | 0.0775009 | 19.0719 | 115.366 |

Interpretation: the train-to-OOF R2 gap identifies loss of fit on held-out rows. Bottoms purity and reboiler duty have the largest gaps and deserve closer inspection before deployment.

## 7. Comparison Across Five Model Families
| target | Ridge_MAE | Ridge_RMSE | Ridge_R2 | Ridge_NRMSE | RF_MAE | RF_RMSE | RF_R2 | RF_NRMSE | XGB_MAE | XGB_RMSE | XGB_R2 | XGB_NRMSE | SVR_MAE | SVR_RMSE | SVR_R2 | SVR_NRMSE | GPR_MAE | GPR_RMSE | GPR_R2 | GPR_NRMSE | R2_leader | RMSE_leader |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| distillate_benzene_purity | 0.0115304 | 0.0178955 | 0.975552 | 0.0395901 | 0.0109303 | 0.0154948 | 0.981671 | 0.0342791 | 0.00965676 | 0.0138479 | 0.985361 | 0.0306355 | 0.0056258 | 0.00926896 | 0.993441 | 0.0205056 | 0.00460397 | 0.00808408 | 0.995011 | 0.0178843 | GPR | GPR |
| bottoms_benzene_purity | 0.0176421 | 0.0261801 | 0.483155 | 0.112892 | 0.00694351 | 0.014381 | 0.844047 | 0.0620127 | 0.0068048 | 0.0127159 | 0.87807 | 0.0548327 | 0.00625531 | 0.0116433 | 0.897772 | 0.0502076 | 0.0052416 | 0.00905306 | 0.938197 | 0.039038 | GPR | GPR |
| condenser_duty_kW | 16.5554 | 22.062 | 0.993083 | 0.0178602 | 24.8 | 31.0728 | 0.986279 | 0.0251549 | 12.4893 | 15.659 | 0.996515 | 0.0126767 | 13.0768 | 20.1826 | 0.994211 | 0.0163387 | 1.23695 | 2.0675 | 0.999939 | 0.00167374 | GPR | GPR |
| reboiler_duty_kW | 161.517 | 201.634 | 0.756604 | 0.0913243 | 87.4312 | 144.671 | 0.874701 | 0.0655246 | 68.6881 | 111.686 | 0.925323 | 0.0505852 | 118.028 | 199.766 | 0.761093 | 0.0904782 | 74.0223 | 115.366 | 0.920321 | 0.0522517 | XGB | XGB |

Interpretation: the persisted leaders identify the strongest development candidate by R2 and RMSE. This is a common-domain screening comparison, not an independent benchmark.

## 8. Configuration-Wise OOF Results
| configuration | samples | distillate_benzene_purity_MAE | distillate_benzene_purity_RMSE | distillate_benzene_purity_R2 | bottoms_benzene_purity_MAE | bottoms_benzene_purity_RMSE | bottoms_benzene_purity_R2 | condenser_duty_kW_MAE | condenser_duty_kW_RMSE | condenser_duty_kW_R2 | reboiler_duty_kW_MAE | reboiler_duty_kW_RMSE | reboiler_duty_kW_R2 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C01 | 84 | 0.00361251 | 0.00696765 | 0.995416 | 0.00458458 | 0.00861407 | 0.948441 | 1.06249 | 1.8299 | 0.99995 | 81.1118 | 127.151 | 0.908989 |
| C02 | 84 | 0.00373793 | 0.00742398 | 0.995877 | 0.00390219 | 0.00805269 | 0.944479 | 1.02271 | 2.13409 | 0.999939 | 62.0248 | 98.9524 | 0.936043 |
| C03 | 83 | 0.00404078 | 0.00659615 | 0.996632 | 0.00442357 | 0.00709919 | 0.961324 | 1.04057 | 1.58233 | 0.999962 | 73.1832 | 104.424 | 0.934739 |
| C04 | 83 | 0.00438368 | 0.00695022 | 0.996631 | 0.0050154 | 0.00830267 | 0.936798 | 1.19227 | 1.90448 | 0.999951 | 67.4539 | 95.4103 | 0.936575 |
| C05 | 83 | 0.00462449 | 0.00761967 | 0.995624 | 0.00531332 | 0.00866666 | 0.931956 | 1.2979 | 2.12504 | 0.999935 | 67.6072 | 100.591 | 0.937143 |
| C06 | 83 | 0.0072468 | 0.0117857 | 0.990002 | 0.0082346 | 0.0125919 | 0.865667 | 1.81042 | 2.66563 | 0.9999 | 92.8118 | 154.203 | 0.880368 |

Interpretation: configuration-level results expose local weaknesses hidden by pooled metrics. C06 is expected to be reviewed closely because it represents the largest stage/feed-stage setting and can show different response behavior.

## 9. Predictive Uncertainty
### Uncertainty summary
| target | mean_prediction_std | median_prediction_std | min_prediction_std | max_prediction_std | std_of_prediction_std |
| :--- | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 0.00701752 | 0.00627651 | 0.00237199 | 0.0174614 | 0.00269269 |
| bottoms_benzene_purity | 0.00738155 | 0.00657778 | 0.0030334 | 0.0189344 | 0.00282104 |
| condenser_duty_kW | 1.7993 | 1.56589 | 0.55233 | 5.29201 | 0.797433 |
| reboiler_duty_kW | 94.6853 | 89.7104 | 52.0621 | 182.976 | 23.3535 |
### Error-to-uncertainty calibration
| target | abs_error_mean | prediction_std_mean | error_uncertainty_correlation |
| :--- | ---: | ---: | ---: |
| distillate_benzene_purity | 0.00460397 | 0.00701752 | 0.224286 |
| bottoms_benzene_purity | 0.0052416 | 0.00738155 | 0.218068 |
| condenser_duty_kW | 1.23695 | 1.7993 | 0.222358 |
| reboiler_duty_kW | 74.0223 | 94.6853 | 0.116406 |

Interpretation: prediction standard deviation is an epistemic uncertainty signal from the fitted GPR. Its correlation with absolute OOF error is a useful calibration check, but it is not a guarantee of safe extrapolation.

## 10. Residual Diagnostics
| target | count | mean | std | min | 25% | 50% | 75% | max |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| distillate_benzene_purity | 500 | -0.000382884 | 0.00808309 | -0.0595055 | -0.0025997 | -0.000143602 | 0.00201185 | 0.0315246 |
| bottoms_benzene_purity | 500 | 0.000303834 | 0.00905702 | -0.0400407 | -0.00212798 | 0.000166555 | 0.00290272 | 0.0529208 |
| condenser_duty_kW | 500 | 0.0804333 | 2.068 | -10.0862 | -0.644694 | 0.0257264 | 0.810153 | 12.3604 |
| reboiler_duty_kW | 500 | -1.71689 | 115.469 | -632.426 | -36.9579 | 1.31449 | 43.6388 | 458.168 |

Interpretation: residual means and medians indicate average bias, while spread and extremes identify difficult cases. Residual structure, configuration bands, or widening spread should be investigated before using the surrogate for optimization.

## 11. Saved Figures

### Oof Actual Versus Predicted
![OOF actual versus predicted](../figures/23_gpr_oof_actual_vs_predicted.png)


### Oof Residuals Versus Prediction
![OOF residuals versus prediction](../figures/24_gpr_oof_residuals.png)


### Oof Mae By Configuration
![OOF MAE by configuration](../figures/25_gpr_configuration_mae.png)


### Oof Predictive Uncertainty
![OOF predictive uncertainty](../figures/26_gpr_predictive_uncertainty.png)


### Oof Residual Distributions
![OOF residual distributions](../figures/27_gpr_residual_histograms.png)


## 12. Final Model Record

- Model family: `GaussianProcessRegressor`.
- Feature set: F0_7 baseline inputs.
- Target strategy: one pipeline per target.
- Preprocessing: `StandardScaler`.
- Cross-validation: shuffled five-fold KFold, random state 42, fixed folds.
- Selection metric: RMSE.
- Independent validation: false.
- Convergence audit: warning observed; verified optimizer results should be reviewed.
- Artifact status: development candidate, not final.

## 13. Conclusions and Use Guidance

Use GPR as a development surrogate with uncertainty-aware screening, especially for distillate purity and condenser duty. Treat reboiler duty and the weakest configurations cautiously. Before deployment, run the untouched validation DOE, audit convergence warnings, verify physical plausibility, and define an uncertainty or extrapolation rejection rule.
