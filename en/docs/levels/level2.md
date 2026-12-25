<!-- portfolio-doc-nav:start -->

[Project overview](../../README.md) · [한국어](../../../docs/%EC%9D%BD%EA%B8%B0%EC%95%88%EB%82%B4/%EB%A0%88%EB%B2%A82.md) · [View portfolio ↗](https://puvkid.github.io/PUVKID/?lang=en#project=Lung-CT-Privacy-Project&view=level&level=2)

**Reading levels** · [1 Beginner](level1.md) · **2 Explorer** · [3 Practitioner](level3.md) · [4 Advanced](level4.md) · [5 Expert](level5.md)

<!-- portfolio-doc-nav:end -->

# LEVEL 2 - Explorer

## Identify where the blur is applied

| Comparison | What changes |
| --- | --- |
| Input transformations | Study 1 and Study 2 transform the image before it enters the classifier. |
| Fixed Conv1 model | The selected weights stay fixed while evaluation changes the feature-map blur strength. |
| Separate training at each strength | Each strength has its own training run, which can adapt to that representation. |

Use the record’s date and status to tell a measured outcome from a planned comparison.

## Research studies and follow-up

| Research material | Same-level guide |
| --- | --- |
| Study 1 · EfficientNetV2-S and input transformations | [English](../research/study-1.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/study-1.md#user-content-reading-level-2) |
| Study 2 · ResNet50 and the accuracy–similarity trade-off | [English](../research/study-2.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/study-2.md#user-content-reading-level-2) |
| Follow-up · Blur in the feature map | [English](../research/feature-map.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/experiment-12.md#user-content-reading-level-2) |

## Conv1 experiment and development records

| Public record | Same-level guide |
| --- | --- |
| Actual round 1 · Preliminary Conv1 classifier | [English](../conv1/actual-1.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-okng-round1.md#user-content-reading-level-2) |
| Actual round 2 · Similarity grouping and evaluation checks | [English](../conv1/actual-2.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-okng-round2.md#user-content-reading-level-2) |
| Public code revision 3 · Visualizing round 2 | [English](../conv1/code-3.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-okng-round3.md#user-content-reading-level-2) |
| Actual round 3 · Round 2 dashboard repair | [English](../conv1/actual-3.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-okng-round4.md#user-content-reading-level-2) |
| Actual round 4 · Fixed-length training comparison | [English](../conv1/actual-4.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-okng-round5.md#user-content-reading-level-2) |
| Actual round 5 · Training-record recovery | [English](../conv1/actual-5.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-actual-round5-recovery.md#user-content-reading-level-2) |
| Actual round 6 · Why evaluation results differ | [English](../conv1/actual-6.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-okng-round6.md#user-content-reading-level-2) |
| Actual round 7 · One fixed model at ten strengths | [English](../conv1/actual-7.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-okng-round7.md#user-content-reading-level-2) |
| Actual round 8 · Training separately for each strength | [English](../conv1/actual-8.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-okng-round8.md#user-content-reading-level-2) |
| Actual round 17 · Patient-split research preparation | [English](../conv1/actual-17.md#user-content-reading-level-2) · [한국어](../../../docs/revisions/conv1-okng-round17.md#user-content-reading-level-2) |

### Later published rounds with separate evidence

| Round | Same-level explanation |
| :---: | :---: |
| **Round 12** | [Read](../lung12.md#user-content-reading-level-2) |
| **Round 13** | [Read](../lung13.md#user-content-reading-level-2) |
| **Round 16** | [Read](../lung16.md#user-content-reading-level-2) |

[한국어](../../../docs/읽기안내/레벨2.md) · [Project home](../../README.md)
