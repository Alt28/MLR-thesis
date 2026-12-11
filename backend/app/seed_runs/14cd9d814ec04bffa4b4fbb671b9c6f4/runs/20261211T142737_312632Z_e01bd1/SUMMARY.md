# MLR experiment

Enhanced MLR has lower held-out MSE and RMSE in this experiment.

       Model       MSE     RMSE      MAE       R2
Baseline MLR 12.580332 3.546876 2.629301 0.530492
Enhanced MLR 11.088105 3.329881 2.473493 0.586183

## Interpretation

This conclusion applies only to this held-out split. Classification uses reviewed-training numerical thresholds and explicitly approved category mappings; constant factors remain unresolved. These are descriptive decision-support rules, not independently validated station conditions. Both models use identical reviewed training rows.


## Controlled comparisons

Arm                                                            Model  Training Rows  Test Rows       MSE     RMSE      MAE       R2
  A    Traditional MLR (original data, no IQR, no interaction terms)           8000       2000 14.562409 3.816072 2.821974 0.456519
  B                MLR + IQR (Solution 1 only, no interaction terms)           8000       2000 12.580332 3.546876 2.629301 0.530492
  D MLR + Interaction Terms (Solution 2 only, original data, no IQR)           8000       2000 11.990928 3.462792 2.592126 0.552489
  C     Enhanced MLR (Solution 1 IQR + Solution 2 interaction terms)           8000       2000 11.088105 3.329881 2.473493 0.586183

Comparison                                        Question  MSE reduction  RMSE reduction (min)  MAE reduction (min) Outcome for second arm
    A vs B         Effect of IQR control of unusual values       1.982077              0.269196             0.192673            Lower error
    B vs C            Effect of selected interaction terms       1.492227              0.216996             0.155808            Lower error
    A vs C                    Combined workflow comparison       3.474304              0.486192             0.348481            Lower error
    A vs D Effect of interaction terms without IQR control       2.571481              0.353280             0.229848            Lower error

A vs B examines the IQR control of unusual values; B vs C examines interactions; A vs C examines the combined workflow. Positive reductions mean lower error for the second arm. If training records are unchanged, no review benefit is demonstrated.


## Statistical checks

Comparison                 Test      p-value                                                Result
    B vs C Wilcoxon signed-rank 8.610649e-16 Statistically significant at α = 0.05 (C lower error)
    B vs C        Paired t-test 3.282068e-16 Statistically significant at α = 0.05 (C lower error)
    A vs B Wilcoxon signed-rank 8.280620e-20 Statistically significant at α = 0.05 (B lower error)
    A vs B        Paired t-test 5.229287e-13 Statistically significant at α = 0.05 (B lower error)
    A vs C Wilcoxon signed-rank 8.886348e-27 Statistically significant at α = 0.05 (C lower error)
    A vs C        Paired t-test 4.084376e-23 Statistically significant at α = 0.05 (C lower error)
    A vs D Wilcoxon signed-rank 1.829765e-18 Statistically significant at α = 0.05 (D lower error)
    A vs D        Paired t-test 1.275785e-18 Statistically significant at α = 0.05 (D lower error)

Metric Better Direction  Baseline Mean  Baseline SD  Enhanced Mean  Enhanced SD  Mean Difference (Baseline − Enhanced)  Folds Where Enhanced Is Better (%)
   MSE            lower      11.134795     0.440121      10.095428     0.395884                               1.039367                               100.0
  RMSE            lower       3.336246     0.065903       3.176734     0.062203                               0.159513                               100.0
   MAE            lower       2.558308     0.044512       2.437014     0.040436                               0.121294                               100.0
    R2           higher       0.555936     0.014712       0.597374     0.013627                              -0.041438                               100.0

                                              Test  Folds      p-value                                                Result
Corrected resampled t-test (Nadeau & Bengio, 2003)     50 4.639503e-16 Statistically significant at α = 0.05 (C lower error)

These tests describe variability within this dataset; they do not establish real-world validity.


## Data source

Recorded data declared by the researcher. Source authenticity, matching observations, and suitability still require verification.
## Review and limitations

- Enhanced MLR: at least one term has VIF above 10; individual coefficients are imprecise even if predictions are stable.
- Passenger Volume and Vehicle Frequency must be recorded in windows ending no later than the prediction time; full future-hour totals would leak future information.
- NYC subway: Vehicle Frequency is station-complex service, potentially across multiple platforms; it is not necessarily service on the passenger's platform.
- AC Transit APC: counts may cover only counter-equipped buses. They must not be described as complete fleet service frequency.
- SUNT: repeated vehicle-presence counts are not distinct hourly bus arrivals. Identify service events before calculating Vehicle Frequency.
- Random split placed 392 Station / Stop value(s) in both the training and test partitions. Select the grouped split if repeated Station / Stop observations are dependent.
- Held-out evaluation uses one fixed random holdout of 2000 observations. Paired tests and repeated cross-validation describe variability within this dataset only; they do not establish real-world validity.

Raw predictions are retained for evaluation. Negative enhanced predictions are floored at zero for classification only. Error columns mean actual minus predicted. Text beginning with spreadsheet formula prefixes is escaped in CSV/Excel exports.
