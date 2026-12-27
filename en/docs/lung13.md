<!-- ky-reader:start -->
<p><a href="../README.md">Overview</a> &nbsp;·&nbsp; <a href="../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/13%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md">한국어</a> &nbsp;·&nbsp; <a href="lung13.md">English</a> &nbsp;·&nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=en#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=en%2Fdocs%2Flung13.md">Open explorer ↗</a></p>
<p><a href="#user-content-reading-level-1">Level 1 · Beginner</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-2">Level 2 · Explorer</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-3">Level 3 · Practitioner</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-4">Level 4 · Advanced</a> &nbsp;·&nbsp; <a href="#user-content-reading-level-5">Level 5 · Expert</a></p>
<!-- ky-reader:end -->

# Round 13 · Read-only auditing of round 12 results

<div id="13차--read-only-auditing-of-round-12-results"></div>

[한국어](../../Conv1%20블러%20OK-NG%20실험/13차/docs/차수설명.md)

<div id="reading-level-1"></div>

## LEVEL 1 - Beginner

[LEVEL 1 · Project guide](levels/level1.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/13%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-1)

This is **audit-tool development**, not another training experiment.

It reads saved results for consistency. Received code is excluded until its separate publication license is established.

| Problem | Change |
| :--- | :--- |
| **Errors printed with success exit** | Propagate failure/incomplete states |
| **Mixed run/sigma/method** | Match result lineage |
| **Missing inputs** | Stop and describe missing scope |

<div id="reading-level-2"></div>

## LEVEL 2 - Explorer

[LEVEL 2 · Project guide](levels/level2.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/13%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-2)

| Input | Checks |
| :--- | :--- |
| **Classification JSON** | Run, strength, method, counts and metrics |
| **Prediction CSV (private)** | Numeric values, IDs, duplicates and lineage |
| **Selected checkpoint (private)** | Within expected run/method/strength boundary |
| **Stored confusion matrix** | Accuracy/correct count consistency |

Individual predictions and checkpoints remain private. Matching logits generate a warning, not a definitive copying accusation.

<div id="reading-level-3"></div>

## LEVEL 3 - Practitioner

[LEVEL 3 · Project guide](levels/level3.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/13%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-3)

| Exit code | Meaning |
| ---: | :--- |
| 0 | Audit complete within checked scope; no detected error |
| 1 | Result/split/metric/path inconsistency |
| 2 | Invalid inputs, unsupported protocol or execution error |
| 3 | Required conditions not yet complete |

The earlier run recorded 17 completed conditions, 23 incomplete conditions, and exit code 3. Round 12 later recorded completion of all 40 conditions.

<div id="reading-level-4"></div>

## LEVEL 4 - Advanced

[LEVEL 4 · Project guide](levels/level4.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/13%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-4)

| Regression area | Purpose |
| :--- | :--- |
| **Exit-code forwarding** | Errors must affect process exit |
| **NaN/Inf and range** | Reject invalid metric inputs |
| **ID/CSV structure** | Detect duplicates and missing columns |
| **Result binding** | Match run/sigma/method |
| **Selected path boundary** | Reject external checkpoint paths |
| **Confusion matrix** | Recalculate count consistency |
| **Lineage case 1** | Separate original/generated scope |
| **Lineage case 2** | Preserve method/source identity |

The earlier record shows that six regression checks and two lineage regression checks passed. Preparing this document did not rerun the original code.

<div id="reading-level-5"></div>

## LEVEL 5 - Expert

[LEVEL 5 · Project guide](levels/level5.md) · [Same level in Korean](../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/13%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md#user-content-reading-level-5)

| Inference | Boundary |
| :--- | :--- |
| **Audit passes** | Only implemented schema, arithmetic and lineage checks |
| **Identical logits/model declarations** | Not proof of independent learning or copying |
| **Code availability** | Received original/repaired source held for license verification |
| **Published material** | Newly authored method, changes and regression explanation |

No replacement audit implementation or new experiment was invented. Interpret result lineage and the audit scope separately.
