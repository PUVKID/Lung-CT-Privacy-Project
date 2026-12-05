# 13차 · Read-only auditing of round 12 results

[한국어](../../Conv1%20블러%20OK-NG%20실험/13차/docs/차수설명.md)

<a id="reading-level-1"></a>

## LEVEL 1 - Beginner

[LEVEL 1 · Project guide](levels/level1.md)

This is **audit-tool development**, not another training experiment. It reads saved results for consistency. Received code is excluded until its separate publication license is established.

| Problem | Change |
|---|---|
| Errors printed with success exit | Propagate failure/incomplete states |
| Mixed run/sigma/method | Match result lineage |
| Missing inputs | Stop and describe missing scope |


<a id="reading-level-2"></a>

## LEVEL 2 - Explorer

[LEVEL 2 · Project guide](levels/level2.md)

| Input | Checks |
|---|---|
| Classification JSON | Run, strength, method, counts and metrics |
| Prediction CSV (private) | Numeric values, IDs, duplicates and lineage |
| Selected checkpoint (private) | Within expected run/method/strength boundary |
| Stored confusion matrix | Accuracy/correct count consistency |

Individual predictions and checkpoints remain private. Matching logits generate a warning, not a definitive copying accusation.

<a id="reading-level-3"></a>

## LEVEL 3 - Practitioner

[LEVEL 3 · Project guide](levels/level3.md)

| Exit code | Meaning |
|---|---|
| 0 | Audit complete within checked scope; no detected error |
| 1 | Result/split/metric/path inconsistency |
| 2 | Invalid inputs, unsupported protocol or execution error |
| 3 | Required conditions not yet complete |

The historical 17 complete/23 incomplete/exit 3 observation is time-specific. It does not override the later 40-condition completion of round 12.

<a id="reading-level-4"></a>

## LEVEL 4 - Advanced

[LEVEL 4 · Project guide](levels/level4.md)

| Regression area | Purpose |
|---|---|
| Exit-code forwarding | Errors must affect process exit |
| NaN/Inf and range | Reject invalid metric inputs |
| ID/CSV structure | Detect duplicates and missing columns |
| Result binding | Match run/sigma/method |
| Selected path boundary | Reject external checkpoint paths |
| Confusion matrix | Recalculate count consistency |
| Lineage case 1 | Separate original/generated scope |
| Lineage case 2 | Preserve method/source identity |

The existing six regressions plus two lineage regressions are historical eight-pass evidence, not new executions performed during publication.

<a id="reading-level-5"></a>

## LEVEL 5 - Expert

[LEVEL 5 · Project guide](levels/level5.md)

| Inference | Boundary |
|---|---|
| Audit passes | Only implemented schema, arithmetic and lineage checks |
| Identical logits/model declarations | Not proof of independent learning or copying |
| Code availability | Received original/repaired source held for license verification |
| Published material | Newly authored method, changes and regression explanation |

No replacement audit implementation or new experiment was invented. Interpret result lineage and the audit scope separately.
