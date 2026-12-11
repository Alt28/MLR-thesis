# MLR experiment

Enhanced MLR has lower held-out MSE and RMSE in this experiment.

       Model      MSE     RMSE      MAE       R2
Baseline MLR 3.938056 1.984454 1.356676 0.591945
Enhanced MLR 3.526350 1.877858 1.234089 0.634606

## Interpretation

This conclusion applies only to this held-out split. Classification uses reviewed-training numerical thresholds and explicitly approved category mappings; constant factors remain unresolved. These are descriptive decision-support rules, not independently validated station conditions. Both models use identical reviewed training rows.


## Controlled comparisons

Arm                                                            Model  Training Rows  Test Rows      MSE     RMSE      MAE       R2
  A    Traditional MLR (original data, no IQR, no interaction terms)           8000       2000 4.884443 2.210078 1.522512 0.493882
  B                MLR + IQR (Solution 1 only, no interaction terms)           8000       2000 3.938056 1.984454 1.356676 0.591945
  D MLR + Interaction Terms (Solution 2 only, original data, no IQR)           8000       2000 4.365484 2.089374 1.375120 0.547656
  C     Enhanced MLR (Solution 1 IQR + Solution 2 interaction terms)           8000       2000 3.526350 1.877858 1.234089 0.634606

Comparison                                        Question  MSE reduction  RMSE reduction (min)  MAE reduction (min) Outcome for second arm
    A vs B         Effect of IQR control of unusual values       0.946387              0.225624             0.165836            Lower error
    B vs C            Effect of selected interaction terms       0.411706              0.106596             0.122588            Lower error
    A vs C                    Combined workflow comparison       1.358093              0.332220             0.288423            Lower error
    A vs D Effect of interaction terms without IQR control       0.518959              0.120703             0.147393            Lower error

A vs B examines the IQR control of unusual values; B vs C examines interactions; A vs C examines the combined workflow. Positive reductions mean lower error for the second arm. If training records are unchanged, no review benefit is demonstrated.


## Statistical checks

Comparison                 Test      p-value                                                Result
    B vs C Wilcoxon signed-rank 5.957183e-26 Statistically significant at α = 0.05 (C lower error)
    B vs C        Paired t-test 7.942883e-10 Statistically significant at α = 0.05 (C lower error)
    A vs B Wilcoxon signed-rank 3.189525e-20 Statistically significant at α = 0.05 (B lower error)
    A vs B        Paired t-test 2.104176e-19 Statistically significant at α = 0.05 (B lower error)
    A vs C Wilcoxon signed-rank 4.139117e-45 Statistically significant at α = 0.05 (C lower error)
    A vs C        Paired t-test 1.618761e-26 Statistically significant at α = 0.05 (C lower error)
    A vs D Wilcoxon signed-rank 3.409149e-28 Statistically significant at α = 0.05 (D lower error)
    A vs D        Paired t-test 3.420450e-04 Statistically significant at α = 0.05 (D lower error)

Metric Better Direction  Baseline Mean  Baseline SD  Enhanced Mean  Enhanced SD  Mean Difference (Baseline − Enhanced)  Folds Where Enhanced Is Better (%)
   MSE            lower       3.565416     0.208676       3.052472     0.205170                               0.512944                               100.0
  RMSE            lower       1.887450     0.054842       1.746172     0.058504                               0.141278                               100.0
   MAE            lower       1.380618     0.030321       1.227175     0.030858                               0.153443                               100.0
    R2           higher       0.612661     0.016087       0.668450     0.016350                              -0.055789                               100.0

                                              Test  Folds      p-value                                                Result
Corrected resampled t-test (Nadeau & Bengio, 2003)     50 4.135917e-21 Statistically significant at α = 0.05 (C lower error)

These tests describe variability within this dataset; they do not establish real-world validity.


## Data source

Recorded data declared by the researcher. Source authenticity, matching observations, and suitability still require verification.
## Review and limitations

- Enhanced MLR: at least one term has VIF above 10; individual coefficients are imprecise even if predictions are stable.
- Enhanced MLR: rank-deficient design; coefficients are not uniquely identifiable.
- Passenger Volume and Vehicle Frequency must be recorded in windows ending no later than the prediction time; full future-hour totals would leak future information.
- NYC subway: Vehicle Frequency is station-complex service, potentially across multiple platforms; it is not necessarily service on the passenger's platform.
- AC Transit APC: counts may cover only counter-equipped buses. They must not be described as complete fleet service frequency.
- SUNT: repeated vehicle-presence counts are not distinct hourly bus arrivals. Identify service events before calculating Vehicle Frequency.
- 3 test rows have negative predictions. Metrics use raw predictions; classification floors the enhanced wait at zero.
- Random split placed 419 Station / Stop value(s) in both the training and test partitions. Select the grouped split if repeated Station / Stop observations are dependent.
- Held-out evaluation uses one fixed random holdout of 2000 observations. Paired tests and repeated cross-validation describe variability within this dataset only; they do not establish real-world validity.

Raw predictions are retained for evaluation. Negative enhanced predictions are floored at zero for classification only. Error columns mean actual minus predicted. Text beginning with spreadsheet formula prefixes is escaped in CSV/Excel exports.
