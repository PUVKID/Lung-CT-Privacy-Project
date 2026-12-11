<!-- ky-reader:start -->
<p align="center"><a href="../README.md"><img src="../../assets/ky/mark.svg" alt="Home" width="24"/></a> &nbsp; <a href="../../Conv1%20%EB%B8%94%EB%9F%AC%20OK-NG%20%EC%8B%A4%ED%97%98/13%EC%B0%A8/docs/%EC%B0%A8%EC%88%98%EC%84%A4%EB%AA%85.md">한국어</a> &nbsp; · &nbsp; <a href="lung13.md">English</a> &nbsp; · &nbsp; <a href="https://puvkid.github.io/PUVKID/?lang=en#project=Lung-CT-Privacy-Project&amp;view=doc&amp;file=en%2Fdocs%2Flung13.md"><strong>Open explorer ↗</strong></a></p>
<p align="center"><a href="#reading-level-1"><img src="../../assets/ky/l1.svg" alt="Level 1 · Beginner" width="16%"/></a> <a href="#reading-level-2"><img src="../../assets/ky/l2.svg" alt="Level 2 · Explorer" width="16%"/></a> <a href="#reading-level-3"><img src="../../assets/ky/l3.svg" alt="Level 3 · Practitioner" width="16%"/></a> <a href="#reading-level-4"><img src="../../assets/ky/l4.svg" alt="Level 4 · Advanced" width="16%"/></a> <a href="#reading-level-5"><img src="../../assets/ky/l5.svg" alt="Level 5 · Expert" width="16%"/></a></p>
<p align="center"><img src="../../assets/ky/rule.svg" alt="" width="560"/></p>
<!-- ky-reader:end -->

# 13차 · Read-only auditing of round 12 results

[한국어](../../Conv1%20블러%20OK-NG%20실험/13차/docs/차수설명.md)

<a id="reading-level-1"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 1 - Beginner

[LEVEL 1 · Project guide](levels/level1.md)

This is **audit-tool development**, not another training experiment.

It reads saved results for consistency. Received code is excluded until its separate publication license is established.

| Problem | Change |
| :--- | :--- |
| **Errors printed with success exit** | Propagate failure/incomplete states |
| **Mixed run/sigma/method** | Match result lineage |
| **Missing inputs** | Stop and describe missing scope |


<a id="reading-level-2"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 2 - Explorer

[LEVEL 2 · Project guide](levels/level2.md)

| Input | Checks |
| :--- | :--- |
| **Classification JSON** | Run, strength, method, counts and metrics |
| **Prediction CSV (private)** | Numeric values, IDs, duplicates and lineage |
| **Selected checkpoint (private)** | Within expected run/method/strength boundary |
| **Stored confusion matrix** | Accuracy/correct count consistency |

Individual predictions and checkpoints remain private. Matching logits generate a warning, not a definitive copying accusation.

<a id="reading-level-3"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 3 - Practitioner

[LEVEL 3 · Project guide](levels/level3.md)

| Exit code | Meaning |
| ---: | :--- |
| 0 | Audit complete within checked scope; no detected error |
| 1 | Result/split/metric/path inconsistency |
| 2 | Invalid inputs, unsupported protocol or execution error |
| 3 | Required conditions not yet complete |

The historical 17 complete/23 incomplete/exit 3 observation is time-specific. It does not override the later 40-condition completion of round 12.

<a id="reading-level-4"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 4 - Advanced

[LEVEL 4 · Project guide](levels/level4.md)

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

The existing six regressions plus two lineage regressions are historical eight-pass evidence, not new executions performed during publication.

<a id="reading-level-5"></a>

<img src="../../assets/ky/section.svg" width="46" height="5" alt=""/>

## LEVEL 5 - Expert

[LEVEL 5 · Project guide](levels/level5.md)

| Inference | Boundary |
| :--- | :--- |
| **Audit passes** | Only implemented schema, arithmetic and lineage checks |
| **Identical logits/model declarations** | Not proof of independent learning or copying |
| **Code availability** | Received original/repaired source held for license verification |
| **Published material** | Newly authored method, changes and regression explanation |

No replacement audit implementation or new experiment was invented. Interpret result lineage and the audit scope separately.
