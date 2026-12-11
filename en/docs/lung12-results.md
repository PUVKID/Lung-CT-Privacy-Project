<!-- ky-reader:start -->
<p align="center"><a href="../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="../../README.md">한국어 홈</a> &nbsp; · &nbsp; <a href="lung12-results.md">English</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=en#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=en%2Fdocs%2Flung12-results.md"><strong>Open explorer ↗</strong></a></p>
<p align="center"><a href="levels/level1.md"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="levels/level2.md"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="levels/level3.md"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="levels/level4.md"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="levels/level5.md"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

# Round 12 · Saved aggregate results

[CSV: exact stored precision](../../Conv1%20블러%20OK-NG%20실험/12차/results/summary.csv)

**These are image/similarity-lineage evaluations, not independent-patient clinical validation.**

Each method has 20 conditions. The 40 conditions share the study data; they are not 40 independent cohorts.

Grouping uses source hashes and 64×64 similarity(RMSE≤5), not patient identifiers.

| Method | σ | Canonical-source accuracy | Source AUC | Similarity-group accuracy |
| :--- | ---: | ---: | ---: | ---: |
| **split_trainable** | 0 | 100.000000% | 1.00000000 | 100.000000% |
| **split_trainable** | 1 | 100.000000% | 1.00000000 | 100.000000% |
| **split_trainable** | 2 | 98.170732% | 0.99940476 | 98.387097% |
| **split_trainable** | 4 | 100.000000% | 1.00000000 | 100.000000% |
| **split_trainable** | 6 | 100.000000% | 1.00000000 | 100.000000% |
| **split_trainable** | 8 | 98.170732% | 0.97857143 | 98.387097% |
| **split_trainable** | 10 | 98.170732% | 0.98824405 | 98.387097% |
| **split_trainable** | 12 | 98.170732% | 0.99776786 | 98.387097% |
| **split_trainable** | 16 | 98.780488% | 0.99910714 | 98.387097% |
| **split_trainable** | 20 | 100.000000% | 1.00000000 | 100.000000% |
| **split_trainable** | 24 | 98.780488% | 0.98497024 | 98.387097% |
| **split_trainable** | 32 | 95.121951% | 0.98497024 | 95.161290% |
| **split_trainable** | 40 | 98.780488% | 0.99776786 | 98.387097% |
| **split_trainable** | 48 | 96.341463% | 0.99642857 | 95.967742% |
| **split_trainable** | 64 | 98.170732% | 0.99687500 | 97.580645% |
| **split_trainable** | 80 | 98.170732% | 0.98660714 | 97.580645% |
| **split_trainable** | 96 | 96.341463% | 0.98764881 | 95.967742% |
| **split_trainable** | 128 | 95.731707% | 0.99092262 | 95.967742% |
| **split_trainable** | 192 | 76.219512% | 0.84866071 | 75.806452% |
| **split_trainable** | 256 | 66.463415% | 0.74434524 | 65.322581% |
| **full_finetune** | 0 | 100.000000% | 1.00000000 | 100.000000% |
| **full_finetune** | 1 | 100.000000% | 1.00000000 | 100.000000% |
| **full_finetune** | 2 | 98.170732% | 0.99940476 | 98.387097% |
| **full_finetune** | 4 | 100.000000% | 1.00000000 | 100.000000% |
| **full_finetune** | 6 | 100.000000% | 1.00000000 | 100.000000% |
| **full_finetune** | 8 | 98.170732% | 0.97857143 | 98.387097% |
| **full_finetune** | 10 | 98.170732% | 0.98824405 | 98.387097% |
| **full_finetune** | 12 | 98.170732% | 0.99776786 | 98.387097% |
| **full_finetune** | 16 | 98.780488% | 0.99910714 | 98.387097% |
| **full_finetune** | 20 | 100.000000% | 1.00000000 | 100.000000% |
| **full_finetune** | 24 | 98.780488% | 0.98497024 | 98.387097% |
| **full_finetune** | 32 | 95.121951% | 0.98497024 | 95.161290% |
| **full_finetune** | 40 | 98.780488% | 0.99776786 | 98.387097% |
| **full_finetune** | 48 | 96.341463% | 0.99642857 | 95.967742% |
| **full_finetune** | 64 | 98.170732% | 0.99687500 | 97.580645% |
| **full_finetune** | 80 | 98.170732% | 0.98660714 | 97.580645% |
| **full_finetune** | 96 | 98.780488% | 0.99583333 | 98.387097% |
| **full_finetune** | 128 | 95.731707% | 0.99092262 | 95.967742% |
| **full_finetune** | 192 | 76.219512% | 0.84866071 | 75.806452% |
| **full_finetune** | 256 | 66.463415% | 0.74434524 | 65.322581% |

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## Reconstruction-derived indices

| Method | σ | Photo P0 | Feature P0 | M7 |
| :--- | ---: | ---: | ---: | ---: |
| **split_trainable** | 0 | 0 | 1.378907421 e-08 | 0 |
| **split_trainable** | 1 | 0.892381845 | 0.520948622 | -0.371433 |
| **split_trainable** | 2 | 1.644708467 | 1.607791101 | -0.036236 |
| **split_trainable** | 4 | 2.445743084 | 2.328336668 | -0.117406 |
| **split_trainable** | 6 | 3.243851609 | 3.059525911 | -0.184326 |
| **split_trainable** | 8 | 4.219250851 | 3.930626468 | -0.283213 |
| **split_trainable** | 10 | 5.404852824 | 4.885525428 | -0.50959 |
| **split_trainable** | 12 | 6.699880154 | 5.7499898 | -0.932363 |
| **split_trainable** | 16 | 10.63514701 | 8.416787456 | -2.191951 |
| **split_trainable** | 20 | 16.99062663 | 13.06407711 | -3.92655 |
| **split_trainable** | 24 | 20.73332 | 16.03774012 | -4.63968 |
| **split_trainable** | 32 | 23.9319492 | 22.13110402 | -1.711875 |
| **split_trainable** | 40 | 30.96675344 | 27.47631987 | -3.448881 |
| **split_trainable** | 48 | 38.17523461 | 33.75456731 | -4.257524 |
| **split_trainable** | 64 | 47.99046763 | 49.21605376 | 1.203336 |
| **split_trainable** | 80 | 57.50269696 | 57.5028303 | 0.000131 |
| **split_trainable** | 96 | 64.49351312 | 64.49348905 | -2.3 e-05 |
| **split_trainable** | 128 | 72.90207883 | 73.94295454 | 0.996267 |
| **split_trainable** | 192 | 82.7626524 | 82.76274064 | undefined |
| **split_trainable** | 256 | 90.52581238 | 90.52576744 | undefined |
| **full_finetune** | 0 | 0 | 1.378907421 e-08 | 0 |
| **full_finetune** | 1 | 0.892381845 | 0.520948622 | -0.371433 |
| **full_finetune** | 2 | 1.644708467 | 1.607791101 | -0.036236 |
| **full_finetune** | 4 | 2.445743084 | 2.328336668 | -0.117406 |
| **full_finetune** | 6 | 3.243851609 | 3.059525911 | -0.184326 |
| **full_finetune** | 8 | 4.219250851 | 3.930626468 | -0.283213 |
| **full_finetune** | 10 | 5.404852824 | 4.885525428 | -0.50959 |
| **full_finetune** | 12 | 6.699880154 | 5.7499898 | -0.932363 |
| **full_finetune** | 16 | 10.63514701 | 8.416787456 | -2.191951 |
| **full_finetune** | 20 | 16.99062663 | 13.06407711 | -3.92655 |
| **full_finetune** | 24 | 20.73332 | 16.03774012 | -4.63968 |
| **full_finetune** | 32 | 23.9319492 | 22.13110402 | -1.711875 |
| **full_finetune** | 40 | 30.96675344 | 27.47631987 | -3.448881 |
| **full_finetune** | 48 | 38.17523461 | 33.75456731 | -4.257524 |
| **full_finetune** | 64 | 47.99046763 | 49.21605376 | 1.203336 |
| **full_finetune** | 80 | 57.50269696 | 57.5028303 | 0.000131 |
| **full_finetune** | 96 | 64.49351312 | 64.49354448 | 3.1 e-05 |
| **full_finetune** | 128 | 72.90207883 | 73.94295454 | 0.996267 |
| **full_finetune** | 192 | 82.7626524 | 82.76274064 | undefined |
| **full_finetune** | 256 | 90.52581238 | 90.52576744 | undefined |

P0 is 100×clipped selected reconstruction MSE / mean-prior MSE.

M7 additionally multiplies the feature-minus-photo MSE ratio by canonical-source balanced accuracy and is undefined when accuracy falls more than 0.05 below the same-methodσ0 reference.

These indices provide no formal privacy guarantee.
