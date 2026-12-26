# Conv1 · Actual round 4 · Fixed-length training comparison

[Project overview](../../README.md) · [한국어](../../../docs/revisions/conv1-okng-round5.md) · [Recorded comparison](../../../docs/revision-diffs/conv1-okng-round5-%EC%97%B4%EB%9E%8C.md) · [Additional published comparison](../../../docs/revision-diffs/conv1-okng-round5-vs-round4-%EC%97%B4%EB%9E%8C.md)

[1 Beginner](#user-content-reading-level-1) · [2 Explorer](#user-content-reading-level-2) · [3 Practitioner](#user-content-reading-level-3) · [4 Advanced](#user-content-reading-level-4) · [5 Expert](#user-content-reading-level-5)

<div id="reading-level-1"></div>

## LEVEL 1 · Beginner

Actual round 4 is recorded in public code revision 5. It prepares a comparison of checkpoint policies over a fixed training duration.

[Same level in Korean](../../../docs/revisions/conv1-okng-round5.md#user-content-reading-level-1) · [Previous record](actual-3.md#user-content-reading-level-1) · [Next record](actual-5.md#user-content-reading-level-1)

<div id="reading-level-2"></div>

## LEVEL 2 · Explorer

The design keeps the original data split and initialization and uses 100 epochs at each strength before comparing selected checkpoints.

[Same level in Korean](../../../docs/revisions/conv1-okng-round5.md#user-content-reading-level-2) · [Previous record](actual-3.md#user-content-reading-level-2) · [Next record](actual-5.md#user-content-reading-level-2)

<div id="reading-level-3"></div>

## LEVEL 3 · Practitioner

On the same test data, compare the checkpoint with the lowest validation loss available when early stopping would first have occurred with the checkpoint that minimizes validation loss over all 100 epochs. Use the unrounded ratio and the recorded count of correct predictions.

[Same level in Korean](../../../docs/revisions/conv1-okng-round5.md#user-content-reading-level-3) · [Previous record](actual-3.md#user-content-reading-level-3) · [Next record](actual-5.md#user-content-reading-level-3)

<div id="reading-level-4"></div>

## LEVEL 4 · Advanced

The dashboard displays percentages to one decimal place. A rounded 100.0% does not establish that every example was correct.

[Same level in Korean](../../../docs/revisions/conv1-okng-round5.md#user-content-reading-level-4) · [Previous record](actual-3.md#user-content-reading-level-4) · [Next record](actual-5.md#user-content-reading-level-4)

<div id="reading-level-5"></div>

## LEVEL 5 · Expert

The comparison concerns checkpoint selection under the stated settings. Keep model selection tied to validation evidence and retain the original results as separate evidence.

[Same level in Korean](../../../docs/revisions/conv1-okng-round5.md#user-content-reading-level-5) · [Previous record](actual-3.md#user-content-reading-level-5) · [Next record](actual-5.md#user-content-reading-level-5)
