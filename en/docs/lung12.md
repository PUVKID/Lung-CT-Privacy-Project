<!-- ky-reader:start -->
<p><a href="../README.md">Overview</a> &nbsp;·&nbsp; <a href="../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/12%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md">한국어</a> &nbsp;·&nbsp; <a href="lung12.md">English</a> &nbsp;·&nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=en#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=en%2Fdocs%2Flung12.md">Open explorer ↗</a></p>
<p><a href="#user-content-reading-level-1">Level 1 · Beginner</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-2">Level 2 · Explorer</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-3">Level 3 · Practitioner</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-4">Level 4 · Advanced</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-5">Level 5 · Expert</a></p>
<!-- ky-reader:end -->

# Round 12 · Input blur, split learning and reconstruction

<div id="12차--input-blur-split-learning-and-reconstruction"></div>

[한국어](../../Conv1%20블러%20OK-NG%20실험/12차/docs/차수설명.md)

<div id="reading-level-1"></div>

## LEVEL 1 - Beginner

[LEVEL 1 · Project guide](levels/level1.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/12%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-1)

Compare classification and reconstruction after blurring an image. **Correct classification and resistance to reconstruction answer different questions.**

| Input | Processing | Observation |
| :--- | :--- | :--- |
| **Lung CT source** | 20 independent input-blur strengths | Each transform starts from the source |
| **ResNet50** | Conv1 split versus connected training | 2 methods × 20 blur strengths = 40 conditions |
| **Exposed image/features** | Compare original-reconstruction attacks | Read accuracy alongside reconstruction error |

**The saved run reports 40 completed conditions.** There are 40 reports in each category: classification, selection, and reconstruction. Documentation does not rerun training. Repeated/generated images are not new patients.

<div id="reading-level-2"></div>

## LEVEL 2 - Explorer

[LEVEL 2 · Project guide](levels/level2.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/12%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-2)

| Split | Size | Meaning |
| :--- | :--- | :--- |
| **Originals** | 1,097 images | OK: 536 images (120 benign + 416 normal); NG: 561 images |
| **Similarity lineages** | 820 groups | Exact hashes/64×64 RMSE≤5; no patient IDs |
| **Train** | 7,006 generated images · 769 source images · 573 groups | Generated OK 3,503·NG 3,503 |
| **Validation** | 1,497 generated images · 164 source images · 123 groups | Generated OK 748·NG 749 |
| **Test** | 1,497 generated images · 164 source images · 124 groups | Generated OK 749·NG 748 |
| **Split overlap** | 0 source IDs /0 source groups | Lineage overlap only; does not prove patient independence |

| Comparison | Setting |
| :--- | :--- |
| **σ** | 0, 1, 2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128, 192, 256 |
| **split_trainable** | Conv1→detached transmission tensor→server; return gradient to original Conv1 output |
| **full_finetune** | Connected graph; matched initialization, split and precision boundary |
| **Input** | 512×512 grayscale→3 channels→independent DCT Gaussian blur→normalization |
| **Targets** | OK=benign+normal; NG=malignant |

**The 40 conditions reuse the study split.** For each condition, source-image results use 164 test images as the denominator, and similarity-group results use 124 groups.

<div id="reading-level-3"></div>

## LEVEL 3 - Practitioner

[LEVEL 3 · Project guide](levels/level3.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/12%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-3)

| File | Role | Requirements |
| :--- | :--- | :--- |
| **source/config.json** | Actual hyperparameters | Set a private dataset root; preserve protocol/seed/splits |
| **source/run_training.py** | prepare/check/train CLI | Default command is train; --help displays usage |
| **source/src/fixed_data.py** | Source-lineage grouping and physical PNG plan | Own authorized originals; no originals included |
| **source/src/training.py** | Classification optimization | Existing local weights and matching recorded environment |
| **source/src/reconstruction.py** | Validation-selected reconstruction attacks | Individual reconstruction records remain local |
| **results/summary.csv** | 40 aggregate comparison rows | Read-only; does not run a model |

```text
python run_training.py --help
```

The command displays usage. **Training was not restarted.** Actual execution requires private originals, weights, sealed splits and the recorded environment.

Aggregate reports are not training inputs.

<div id="reading-level-4"></div>

## LEVEL 4 - Advanced

[LEVEL 4 · Project guide](levels/level4.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/12%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-4)

| Contract | Recorded setting |
| :---: | :--- |
| **Seed** | 42 |
| **Epoch limit** | 200; minimum 30; validation-loss patience 25; min_delta 0.0001 |
| **Batch** | 2; gradient accumulation 4; effective nominal 8 |
| **Optimizer** | AdamW lr 0.0001, weight_decay 0.0001; label smoothing 0.02 |
| **Scheduler** | plateau patience 8, factor 0.5, minimum lr 0.000001 |
| **Precision** | FP32 front/exposed features; BF16 training; FP32 evaluation/FP64 loss |
| **BN** | Running statistics frozen |
| **Selection** | Validation loss only; no test-selected checkpoint |
| **Decoder** | Maximum 80 epochs; minimum 20; patience 12; seed 20261122 |

Initialization, data and precision boundaries are matched. Identical outputs alone do not establish failed independence or copied results.

Tensor size is not measured physical-network latency. Intermediate failures/resumes remain distinct from final 40-condition completion.

<div id="reading-level-5"></div>

## LEVEL 5 - Expert

[LEVEL 5 · Project guide](levels/level5.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/12%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-5)

| Index | Definition | Limit |
| :---: | :--- | :--- |
| **P0** | 100×clip(MSEselected/MSEprior,0,1) | Empirical reconstruction ratio, not anonymity |
| **M1** | 100×(MSEfeature−MSEphoto)/MSEprior | Signed; negative values retained |
| **M2 / M3** | 100×sqrt(Pphoto×Pfeature); M3 multiplies canonical BA | P are fractions, not already-percent values |
| **M4** | 100×min(OKacc,NGacc)×sqrt(Pfeature,OK×Pfeature,NG) | Class-aware empirical score |
| **M5** | 100×clip(1−SSIM,0,1) | Structure only |
| **M6** | 100×minimum observed attack/exposure MSE ratio | Post-hoc summary; not used for model/attack selection |
| **M7** | 100×((MSEfeature−MSEphoto)/MSEprior)×BAσ | Only if BAσ≥BAσ0−0.05; otherwise undefined |
| **M8 / M9** | 100×min(Pphoto,Pfeature);100×min(Pfeature,OK,Pfeature,NG) | Single-exposure or class minimum; not a joint-observation guarantee |
| **M10** | 100×harmonic_mean(BA,min(Pphoto,Pfeature)) | Exploratory utility/privacy trade-off |

Exact/near-source lineages do not overlap across splits, but patient IDs were not used. Read canonical-source, similarity-group and generated-image evaluations separately.

Results are conditional on tested attacks, budgets and validation selection; they do not establish clinical diagnostic performance or protection against unknown attacks.

Report-lineage/arithmetic checks are distinct from checkpoint-byte verification or independent external reproduction.

## All 40 conditions

[Aggregate results](lung12-results.md)
