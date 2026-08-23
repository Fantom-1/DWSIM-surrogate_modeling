# Ridge Target-Specific Modeling Report

## 1. Executive Summary

This report documents every computed result in `03_Ridge_Target_Specific.ipynb`. The model is a separate Ridge regression for each target, using seven baseline process inputs, `StandardScaler`, and five-fold shuffled K-fold cross-validation (random state 42). The development dataset contains 500 rows.

The tuned model is strongest for condenser duty (`R2 = 0.9931`, range-normalized RMSE `1.79%`) and distillate benzene purity (`R2 = 0.9756`, range-normalized RMSE `3.96%`). Reboiler duty is usable but less precise (`R2 = 0.7566`, range-normalized RMSE `9.13%`). Bottoms benzene purity is the limiting target (`R2 = 0.4832`, range-normalized RMSE `11.29%`), indicating substantial nonlinear structure, omitted predictors, or noise relative to this linear feature set.

## 2. Dataset and Experimental Design

- Inputs: 7 baseline features: `input_feed_temperature_C, input_feed_pressure_bar, input_feed_benzene_fraction, input_reflux_ratio, input_bottoms_rate_kmol_h, input_num_stages, input_feed_stage`.
- Outputs: 4 targets: `distillate_benzene_purity, bottoms_benzene_purity, condenser_duty_kW, reboiler_duty_kW`.
- Samples: 500.
- Validation: 5 fixed folds, shuffled, random state 42; each fold has 400 training and 100 validation rows.
- Preprocessing: standardization is inside the pipeline, so scaling is fitted separately within each training fold.
- Initial Ridge penalty: `alpha = 1.0`.
- Tuning candidates: `[0.001, 0.01, 0.1, 1.0, 10.0, 100.0, 1000.0]`; selection metric: cross-validated RMSE.
- Independent validation set: not used.

Interpretation: the fixed folds make target-to-target comparisons consistent, and pipeline-contained scaling avoids validation leakage. Because the same development data drives model selection and evaluation, the reported scores are cross-validation estimates rather than independent generalization results.

## 3. Baseline Five-Fold Results

### Fold-level results
| target                    |   fold |   train_MAE |   validation_MAE |   train_RMSE |   validation_RMSE |   train_R2 |   validation_R2 |
|:--------------------------|-------:|------------:|-----------------:|-------------:|------------------:|-----------:|----------------:|
| distillate_benzene_purity |      1 |   0.0114669 |       0.0111618  |    0.0181597 |         0.0156032 |   0.974809 |        0.981365 |
| distillate_benzene_purity |      2 |   0.0113664 |       0.0107738  |    0.017579  |         0.0181093 |   0.975913 |        0.976854 |
| distillate_benzene_purity |      3 |   0.010759  |       0.0134022  |    0.0169667 |         0.0202664 |   0.978187 |        0.967529 |
| distillate_benzene_purity |      4 |   0.0119965 |       0.00921048 |    0.0188242 |         0.0121502 |   0.972964 |        0.988602 |
| distillate_benzene_purity |      5 |   0.0109427 |       0.0131037  |    0.0165496 |         0.0217139 |   0.979343 |        0.962151 |
| bottoms_benzene_purity    |      1 |   0.017726  |       0.0180973  |    0.026215  |         0.024369  |   0.501913 |        0.465337 |
| bottoms_benzene_purity    |      2 |   0.0179209 |       0.016582   |    0.0259413 |         0.0255204 |   0.496627 |        0.490695 |
| bottoms_benzene_purity    |      3 |   0.0164388 |       0.0195837  |    0.0245966 |         0.0305848 |   0.488362 |        0.505155 |
| bottoms_benzene_purity    |      4 |   0.018144  |       0.0157662  |    0.0270141 |         0.020568  |   0.477065 |        0.595421 |
| bottoms_benzene_purity    |      5 |   0.0176624 |       0.0188814  |    0.0251211 |         0.0286847 |   0.526948 |        0.353946 |
| condenser_duty_kW         |      1 |  16.3107    |      16.2357     |   21.9593    |        20.9244    |   0.993326 |        0.992986 |
| condenser_duty_kW         |      2 |  16.2369    |      16.8759     |   21.549     |        22.6808    |   0.993252 |        0.993275 |
| condenser_duty_kW         |      3 |  15.8268    |      17.7638     |   21.1519    |        24.0177    |   0.993391 |        0.992882 |
| condenser_duty_kW         |      4 |  16.3678    |      16.1287     |   21.8792    |        21.6125    |   0.99333  |        0.992691 |
| condenser_duty_kW         |      5 |  16.3351    |      15.8476     |   21.9273    |        20.9939    |   0.99325  |        0.993409 |
| reboiler_duty_kW          |      1 | 155.93      |     174.346      |  196.229     |       209.593     |   0.775346 |        0.705775 |
| reboiler_duty_kW          |      2 | 152.996     |     168.817      |  194.815     |       216.976     |   0.755178 |        0.774977 |
| reboiler_duty_kW          |      3 | 161.758     |     156.622      |  199.916     |       196.599     |   0.756661 |        0.78193  |
| reboiler_duty_kW          |      4 | 164.556     |     147.477      |  202.516     |       185.379     |   0.763897 |        0.746249 |
| reboiler_duty_kW          |      5 | 159.993     |     160.323      |  199.224     |       198.132     |   0.766816 |        0.745559 |

Interpretation: the fold table shows the variability behind each mean. Training and validation scores are close for all targets, so there is no strong classical overfitting signal. The absolute errors differ greatly by physical units, so RMSE and MAE should be read together with range-normalized RMSE.

### Baseline summary
| target                    |    MAE_mean |    MAE_std |   RMSE_mean |    RMSE_std |   R2_mean |      R2_std |   NRMSE_range |   train_R2_mean |      R2_gap |
|:--------------------------|------------:|-----------:|------------:|------------:|----------:|------------:|--------------:|----------------:|------------:|
| distillate_benzene_purity |   0.0115304 | 0.00155365 |   0.0175686 |  0.00340516 |  0.9753   | 0.00948067  |     0.0388668 |        0.976243 | 0.000942985 |
| bottoms_benzene_purity    |   0.0177821 | 0.0014183  |   0.0259454 |  0.00348165 |  0.482111 | 0.0776552   |     0.11188   |        0.498183 | 0.0160722   |
| condenser_duty_kW         |  16.5703    | 0.685119   |  22.0459    |  1.1699     |  0.993049 | 0.000261069 |     0.0178472 |        0.99331  | 0.000261301 |
| reboiler_duty_kW          | 161.517     | 9.38484    | 201.336     | 10.9553     |  0.750898 | 0.0269408   |     0.0911894 |        0.763579 | 0.0126814   |

Interpretation: distillate purity is highly predictable; condenser duty is the most predictable target. Bottoms purity has the lowest baseline R2 and the largest relative error. Reboiler duty has a high absolute RMSE because its physical scale is large, while its relative error is moderate. The small R2 gaps confirm stable fit behavior rather than severe overfitting.

## 4. Baseline Coefficients and Feature Meaning

The coefficients below are for standardized inputs. Their magnitude ranks relative linear influence within a target; their sign indicates the direction of the fitted association while other inputs are held constant. They are associations, not causal sensitivities.

### Baseline fitted coefficients
|   distillate_benzene_purity |   bottoms_benzene_purity |   condenser_duty_kW |   reboiler_duty_kW |
|----------------------------:|-------------------------:|--------------------:|-------------------:|
|                 -0.00389433 |               0.00494655 |            0.621863 |           214.429  |
|                  0.001732   |              -0.00221833 |           -0.494673 |           -80.071  |
|                  0.0818771  |               0.0135229  |          -21.3974   |            61.8941 |
|                  0.00351018 |              -0.00476762 |          157.337    |          -162.841  |
|                  0.0769137  |               0.0179389  |         -209.185    |           208.549  |
|                  0.00326598 |              -0.00484131 |           -0.832604 |             2.3281 |
|                  0.00326598 |              -0.00484131 |           -0.832604 |             2.3281 |

### Tuned fitted coefficients
|   distillate_benzene_purity |   bottoms_benzene_purity |   condenser_duty_kW |   reboiler_duty_kW |
|----------------------------:|-------------------------:|--------------------:|-------------------:|
|                 -0.00389433 |               0.00485935 |            0.623324 |           214.429  |
|                  0.001732   |              -0.0021787  |           -0.493454 |           -80.071  |
|                  0.0818771  |               0.0132865  |          -21.4366   |            61.8941 |
|                  0.00351018 |              -0.00468652 |          157.648    |          -162.841  |
|                  0.0769137  |               0.0176249  |         -209.6      |           208.549  |
|                  0.00326598 |              -0.00479856 |           -0.834432 |             2.3281 |
|                  0.00326598 |              -0.00479856 |           -0.834432 |             2.3281 |

### distillate_benzene_purity
|   standardized_coefficient |
|---------------------------:|
|                 0.0818771  |
|                 0.0769137  |
|                -0.00389433 |
|                 0.00351018 |
|                 0.00326598 |
|                 0.00326598 |
|                 0.001732   |

Interpretation: the largest standardized coefficient is `input_feed_benzene_fraction` (0.0818771); this is the dominant linear term for this target in the baseline Ridge fit. The remaining terms are weaker after accounting for correlation and regularization.

### bottoms_benzene_purity
|   standardized_coefficient |
|---------------------------:|
|                 0.0179389  |
|                 0.0135229  |
|                 0.00494655 |
|                -0.00484131 |
|                -0.00484131 |
|                -0.00476762 |
|                -0.00221833 |

Interpretation: the largest standardized coefficient is `input_bottoms_rate_kmol_h` (0.0179389); this is the dominant linear term for this target in the baseline Ridge fit. The remaining terms are weaker after accounting for correlation and regularization.

### condenser_duty_kW
|   standardized_coefficient |
|---------------------------:|
|                -209.185    |
|                 157.337    |
|                 -21.3974   |
|                  -0.832604 |
|                  -0.832604 |
|                   0.621863 |
|                  -0.494673 |

Interpretation: the largest standardized coefficient is `input_bottoms_rate_kmol_h` (-209.185); this is the dominant linear term for this target in the baseline Ridge fit. The remaining terms are weaker after accounting for correlation and regularization.

### reboiler_duty_kW
|   standardized_coefficient |
|---------------------------:|
|                   214.429  |
|                   208.549  |
|                  -162.841  |
|                   -80.071  |
|                    61.8941 |
|                     2.3281 |
|                     2.3281 |

Interpretation: the largest standardized coefficient is `input_feed_temperature_C` (214.429); this is the dominant linear term for this target in the baseline Ridge fit. The remaining terms are weaker after accounting for correlation and regularization.

## 5. Baseline Out-of-Fold Configuration Results

Configurations map stage/feed-stage pairs `(10,5)` through `(20,10)` to C01 through C06. These results use baseline out-of-fold predictions, so each row is evaluated on predictions from a model that did not train on that row.

| configuration   |   samples |   distillate_benzene_purity_MAE |   distillate_benzene_purity_RMSE |   distillate_benzene_purity_R2 |   bottoms_benzene_purity_MAE |   bottoms_benzene_purity_RMSE |   bottoms_benzene_purity_R2 |   condenser_duty_kW_MAE |   condenser_duty_kW_RMSE |   condenser_duty_kW_R2 |   reboiler_duty_kW_MAE |   reboiler_duty_kW_RMSE |   reboiler_duty_kW_R2 |
|:----------------|----------:|--------------------------------:|---------------------------------:|-------------------------------:|-----------------------------:|------------------------------:|----------------------------:|------------------------:|-------------------------:|-----------------------:|-----------------------:|------------------------:|----------------------:|
| C01             |        84 |                      0.00947577 |                        0.0167072 |                       0.973644 |                    0.0130531 |                     0.0231939 |                    0.626205 |                 16.6741 |                  22.1854 |               0.992597 |                155.06  |                 193.508 |              0.789209 |
| C02             |        84 |                      0.00914309 |                        0.0130788 |                       0.987204 |                    0.0169336 |                     0.0235059 |                    0.526924 |                 16.3978 |                  21.7676 |               0.993617 |                161.138 |                 204.758 |              0.726149 |
| C03             |        83 |                      0.0110642  |                        0.0175515 |                       0.976157 |                    0.0179311 |                     0.0262877 |                    0.469685 |                 16.7252 |                  22.036  |               0.992685 |                164.171 |                 201.452 |              0.757115 |
| C04             |        83 |                      0.0122133  |                        0.0181172 |                       0.977109 |                    0.0192631 |                     0.0271147 |                    0.32593  |                 15.8151 |                  21.8651 |               0.993596 |                155.762 |                 196.551 |              0.730835 |
| C05             |        83 |                      0.0134403  |                        0.0183362 |                       0.974656 |                    0.0195454 |                     0.0261156 |                    0.38215  |                 17.591  |                  22.3473 |               0.992765 |                160.072 |                 199.724 |              0.752203 |
| C06             |        83 |                      0.0138992  |                        0.0223854 |                       0.96393  |                    0.0200338 |                     0.0302709 |                    0.223656 |                 16.2197 |                  22.2564 |               0.993022 |                172.982 |                 213.269 |              0.771168 |

Interpretation: distillate purity error generally rises from C02 toward C06. Bottoms purity is best for C01 and degrades toward C06, with C06 also having the weakest configuration R2. Condenser-duty MAE remains tightly clustered across configurations, while reboiler-duty error is highest for C06. This indicates configuration-dependent behavior that a single global linear relationship does not fully capture.

## 6. Ridge Alpha Tuning

### Candidate-level search results
| target                    |    alpha |     CV_RMSE |   CV_RMSE_std |   Train_RMSE |
|:--------------------------|---------:|------------:|--------------:|-------------:|
| bottoms_benzene_purity    |    0.001 |   0.0259463 |    0.00347791 |    0.0257776 |
| bottoms_benzene_purity    |    0.01  |   0.0259463 |    0.00347794 |    0.0257776 |
| bottoms_benzene_purity    |    0.1   |   0.0259462 |    0.00347828 |    0.0257776 |
| bottoms_benzene_purity    |    1     |   0.0259454 |    0.00348165 |    0.0257776 |
| bottoms_benzene_purity    |   10     |   0.0259432 |    0.00351388 |    0.0257842 |
| bottoms_benzene_purity    |  100     |   0.0263244 |    0.00372696 |    0.0262278 |
| bottoms_benzene_purity    | 1000     |   0.0312599 |    0.00397035 |    0.0313067 |
| condenser_duty_kW         |    0.001 |  22.0301    |    1.18624    |   21.6835    |
| condenser_duty_kW         |    0.01  |  22.0302    |    1.18606    |   21.6835    |
| condenser_duty_kW         |    0.1   |  22.0308    |    1.18438    |   21.6836    |
| condenser_duty_kW         |    1     |  22.0459    |    1.1699     |   21.6933    |
| condenser_duty_kW         |   10     |  23.0077    |    1.22856    |   22.6074    |
| condenser_duty_kW         |  100     |  57.5309    |    3.41486    |   56.7966    |
| condenser_duty_kW         | 1000     | 190.223     |   10.2817     |  189.47      |
| distillate_benzene_purity |    0.001 |   0.0175702 |    0.00340105 |    0.0176136 |
| distillate_benzene_purity |    0.01  |   0.0175702 |    0.00340109 |    0.0176136 |
| distillate_benzene_purity |    0.1   |   0.0175698 |    0.00340151 |    0.0176136 |
| distillate_benzene_purity |    1     |   0.0175686 |    0.00340516 |    0.0176158 |
| distillate_benzene_purity |   10     |   0.0177609 |    0.00339594 |    0.0178271 |
| distillate_benzene_purity |  100     |   0.0287611 |    0.00229111 |    0.0286095 |
| distillate_benzene_purity | 1000     |   0.0828408 |    0.00207087 |    0.0825125 |
| reboiler_duty_kW          |    0.001 | 201.342     |   10.8351     |  198.538     |
| reboiler_duty_kW          |    0.01  | 201.342     |   10.8362     |  198.538     |
| reboiler_duty_kW          |    0.1   | 201.341     |   10.8471     |  198.538     |
| reboiler_duty_kW          |    1     | 201.336     |   10.9553     |  198.54      |
| reboiler_duty_kW          |   10     | 201.453     |   12.0115     |  198.727     |
| reboiler_duty_kW          |  100     | 213.052     |   19.7149     |  210.883     |
| reboiler_duty_kW          | 1000     | 324.01      |   30.2438     |  322.739     |

### Selected penalties
| target                    |   best_alpha |
|:--------------------------|-------------:|
| distillate_benzene_purity |        1     |
| bottoms_benzene_purity    |       10     |
| condenser_duty_kW         |        0.001 |
| reboiler_duty_kW          |        1     |

Interpretation: the selected penalties are target-specific: `distillate_benzene_purity` uses alpha `1`, `bottoms_benzene_purity` uses alpha `10`, `condenser_duty_kW` uses alpha `0.001`, `reboiler_duty_kW` uses alpha `1`. A small alpha means little shrinkage was beneficial; alpha 10 for bottoms purity indicates stronger regularization helped that target’s cross-validated RMSE.

## 7. Tuned Out-of-Fold Performance

| target                    |         MAE |        RMSE |       R2 |   target_range |   NRMSE_range |   best_alpha |
|:--------------------------|------------:|------------:|---------:|---------------:|--------------:|-------------:|
| distillate_benzene_purity |   0.0115304 |   0.0178955 | 0.975552 |       0.452021 |     0.0395901 |        1     |
| bottoms_benzene_purity    |   0.0176421 |   0.0261801 | 0.483155 |       0.231903 |     0.112892  |       10     |
| condenser_duty_kW         |  16.5554    |  22.062     | 0.993083 |    1235.26     |     0.0178602 |        0.001 |
| reboiler_duty_kW          | 161.517     | 201.634     | 0.756604 |    2207.89     |     0.0913243 |        1     |

Interpretation: the tuned scores confirm the target ranking from the baseline. Condenser duty is highly reliable, distillate purity is strong, reboiler duty is moderate, and bottoms purity is the least reliable. Range-normalized RMSE is especially useful here because purity and duty targets have different units and scales.

### Baseline-to-tuned comparison
| target                    |   Initial_RMSE |   Initial_R2 |        RMSE |       R2 |   RMSE_improvement |   R2_improvement |
|:--------------------------|---------------:|-------------:|------------:|---------:|-------------------:|-----------------:|
| distillate_benzene_purity |      0.0175686 |     0.9753   |   0.0178955 | 0.975552 |       -0.000326954 |      0.000251609 |
| bottoms_benzene_purity    |      0.0259454 |     0.482111 |   0.0261801 | 0.483155 |       -0.00023473  |      0.00104432  |
| condenser_duty_kW         |     22.0459    |     0.993049 |  22.062     | 0.993083 |       -0.0161458   |      3.4375e-05  |
| reboiler_duty_kW          |    201.336     |     0.750898 | 201.634     | 0.756604 |       -0.297838    |      0.00570621  |

Interpretation: tuning produces only marginal changes. R2 improves slightly for all targets, but RMSE increases slightly because alpha 1.0 was already near the useful region and fold-level selection can trade RMSE against aggregate stability. Tuning does not change the substantive conclusion about target difficulty.

## 8. Tuned Configuration Results and Worst Cases

| configuration   |   samples |   distillate_benzene_purity_MAE |   distillate_benzene_purity_RMSE |   distillate_benzene_purity_R2 |   bottoms_benzene_purity_MAE |   bottoms_benzene_purity_RMSE |   bottoms_benzene_purity_R2 |   condenser_duty_kW_MAE |   condenser_duty_kW_RMSE |   condenser_duty_kW_R2 |   reboiler_duty_kW_MAE |   reboiler_duty_kW_RMSE |   reboiler_duty_kW_R2 |
|:----------------|----------:|--------------------------------:|---------------------------------:|-------------------------------:|-----------------------------:|------------------------------:|----------------------------:|------------------------:|-------------------------:|-----------------------:|-----------------------:|------------------------:|----------------------:|
| C01             |        84 |                      0.00947577 |                        0.0167072 |                       0.973644 |                    0.0130535 |                     0.0234293 |                    0.61858  |                 16.6871 |                  22.262  |               0.992546 |                155.06  |                 193.508 |              0.789209 |
| C02             |        84 |                      0.00914309 |                        0.0130788 |                       0.987204 |                    0.0168064 |                     0.0235299 |                    0.525955 |                 16.3989 |                  21.6935 |               0.99366  |                161.138 |                 204.758 |              0.726149 |
| C03             |        83 |                      0.0110642  |                        0.0175515 |                       0.976157 |                    0.0178125 |                     0.0263288 |                    0.468026 |                 16.6922 |                  22.0406 |               0.992682 |                164.171 |                 201.452 |              0.757115 |
| C04             |        83 |                      0.0122133  |                        0.0181172 |                       0.977109 |                    0.0190738 |                     0.0270491 |                    0.329187 |                 15.7652 |                  21.7638 |               0.993655 |                155.762 |                 196.551 |              0.730835 |
| C05             |        83 |                      0.0134403  |                        0.0183362 |                       0.974656 |                    0.0193469 |                     0.0260612 |                    0.384717 |                 17.586  |                  22.3456 |               0.992766 |                160.072 |                 199.724 |              0.752203 |
| C06             |        83 |                      0.0138992  |                        0.0223854 |                       0.96393  |                    0.0198251 |                     0.0301493 |                    0.229876 |                 16.2031 |                  22.2598 |               0.99302  |                172.982 |                 213.269 |              0.771168 |

Worst configuration by MAE: `distillate_benzene_purity`: C06 (MAE 0.0138992); `bottoms_benzene_purity`: C06 (MAE 0.0198251); `condenser_duty_kW`: C05 (MAE 17.586); `reboiler_duty_kW`: C06 (MAE 172.982).


Interpretation: configuration effects are target-specific. The C06 configuration is the weakest for distillate purity, bottoms purity, and reboiler duty; condenser duty is worst at C05 but the differences are small. This supports reporting configuration-wise diagnostics rather than relying only on one pooled score.

## 9. Tuned Residual Diagnostics

|   count |         mean |         std |          min |           25% |           50% |          75% |         max |
|--------:|-------------:|------------:|-------------:|--------------:|--------------:|-------------:|------------:|
|     500 | -7.25151e-05 |   0.0179133 |   -0.134356  |   -0.00681311 |   0.000514647 |   0.00861128 |   0.0456957 |
|     500 |  3.0584e-05  |   0.0262063 |   -0.0373887 |   -0.0162592  |  -0.00534116  |   0.00854252 |   0.170158  |
|     500 |  0.142343    |  22.0837    |  -68.353     |  -12.2066     |  -0.714111    |  12.2217     |  87.5243    |
|     500 |  0.0806054   | 201.836     | -337.486     | -150.159      | -30.594       | 111.299      | 528.47      |

Interpretation: residual mean and median indicate systematic bias, while standard deviation and the quartiles show spread. The actual-vs-predicted and residual plots should be read together: curvature, funnels, or clusters would signal violations of a simple linear error structure. Because these are out-of-fold residuals, they are more informative for generalization than residuals from models refit on all rows.

## 10. Saved Figures

Each figure is embedded below and linked to its full-resolution PNG file.

### Figure 1. Baseline actual versus fitted values

![Baseline Ridge actual versus fitted values](../figures/01_baseline_actual_vs_fitted.png)

[Open the full-resolution figure](../figures/01_baseline_actual_vs_fitted.png)

Interpretation: points close to the dashed identity line indicate accurate fitted values. The tightest alignment is expected for condenser duty and distillate purity, while the wider spread for bottoms purity and reboiler duty reflects their larger modeling errors and weaker linear fit.

### Figure 2. Baseline residuals versus fitted values

![Baseline Ridge residuals versus fitted values](../figures/02_baseline_residuals.png)

[Open the full-resolution figure](../figures/02_baseline_residuals.png)

Interpretation: residuals centered around zero indicate limited average bias. Any widening, curvature, or visible grouping indicates that error changes with the fitted value and that a linear Ridge relationship may be missing nonlinear or configuration-specific behavior.

### Figure 3. Baseline configuration-wise MAE

![Baseline Ridge configuration-wise MAE](../figures/03_baseline_configuration_mae.png)

[Open the full-resolution figure](../figures/03_baseline_configuration_mae.png)

Interpretation: the bars compare error across C01-C06. Purity errors generally increase for the higher-numbered configurations, while condenser-duty error remains comparatively stable. Reboiler-duty error varies by configuration, showing that pooled metrics can conceal configuration-specific weaknesses.

### Figure 4. Tuned out-of-fold actual versus predicted values

![Tuned Ridge out-of-fold actual versus predicted values](../figures/01_tuned_oof_actual_vs_predicted.png)

[Open the full-resolution figure](../figures/01_tuned_oof_actual_vs_predicted.png)

Interpretation: these are predictions for rows held out from the fold-specific training model, so the plot is a generalization-oriented check. The strong alignment for condenser duty and distillate purity agrees with their high R2 values; the greater dispersion for bottoms purity and reboiler duty agrees with their lower predictive reliability.

### Figure 5. Tuned out-of-fold residuals versus prediction

![Tuned Ridge out-of-fold residuals versus prediction](../figures/02_tuned_oof_residuals.png)

[Open the full-resolution figure](../figures/02_tuned_oof_residuals.png)

Interpretation: the zero line is the ideal residual reference. A roughly balanced cloud around zero supports low systematic bias. Large vertical spread, isolated points, or structured bands identify cases where the tuned model remains uncertain and should be investigated by target and configuration.

### Figure 6. Tuned configuration-wise MAE

![Tuned Ridge configuration-wise MAE](../figures/03_tuned_configuration_mae.png)

[Open the full-resolution figure](../figures/03_tuned_configuration_mae.png)

Interpretation: tuning does not remove the configuration pattern. C06 is the worst configuration by MAE for distillate purity, bottoms purity, and reboiler duty, while condenser-duty MAE stays tightly grouped and is worst at C05 by a small margin.

### Figure 7. Cross-validated RMSE across alpha candidates

![Ridge cross-validated RMSE by alpha](../figures/04_ridge_cv_rmse_by_alpha.png)

[Open the full-resolution figure](../figures/04_ridge_cv_rmse_by_alpha.png)

Interpretation: the minimum of each target’s curve determines its selected penalty. Bottoms purity benefits slightly from stronger regularization at alpha 10, whereas condenser duty prefers almost no regularization at alpha 0.001. The relatively flat minima explain why tuning changes the final scores only marginally.

### Figure 8. Tuned out-of-fold residual distributions

![Tuned Ridge out-of-fold residual distributions](../figures/05_tuned_oof_residual_histograms.png)

[Open the full-resolution figure](../figures/05_tuned_oof_residual_histograms.png)

Interpretation: a compact distribution centered near zero indicates low typical error. Wider distributions correspond to larger uncertainty, especially for the duty targets in their native units. Skew or long tails would indicate systematic underprediction/overprediction or a small number of difficult process cases.

## 11. Final Model Record

- Model family: Ridge.
- Feature set: F0_7 baseline inputs.
- Target strategy: target-specific, one model per output.
- Scaling: `StandardScaler`.
- Cross-validation: shuffled five-fold KFold, random state 42, fixed folds.
- Hyperparameter: `alpha`, selected by RMSE from seven candidates.
- Independent validation: false.


## 12. Conclusions and Use Guidance

The target-specific Ridge approach is a strong surrogate for condenser duty and distillate benzene purity over the sampled development domain. It is less dependable for reboiler duty and should be treated cautiously for bottoms benzene purity. The configuration-wise degradation and residual diagnostics suggest that nonlinear or configuration-specific models, additional engineered features, or a larger and more diverse DOE should be considered before deployment. An independent validation dataset is also required for a final generalization claim.
