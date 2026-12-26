# Conv1 · Actual round 1 · Preliminary Conv1 classifier

[Project overview](../../README.md) · [한국어](../../../docs/revisions/conv1-okng-round1.md) · [Recorded comparison](../../../docs/revision-diffs/conv1-okng-round1-%EC%97%B4%EB%9E%8C.md)

[1 Beginner](#user-content-reading-level-1) · [2 Explorer](#user-content-reading-level-2) · [3 Practitioner](#user-content-reading-level-3) · [4 Advanced](#user-content-reading-level-4) · [5 Expert](#user-content-reading-level-5)

<div id="reading-level-1"></div>

## LEVEL 1 · Beginner

The first local trial combines benign and normal into OK and uses malignant for NG. It studies blur after the first fixed convolution.

[Same level in Korean](../../../docs/revisions/conv1-okng-round1.md#user-content-reading-level-1) · [Next record](actual-2.md#user-content-reading-level-1)

<div id="reading-level-2"></div>

## LEVEL 2 · Explorer

The documented preliminary plan caps training at 35 epochs. Its train-time augmentation builds repeated samples after splitting the originals.

[Same level in Korean](../../../docs/revisions/conv1-okng-round1.md#user-content-reading-level-2) · [Next record](actual-2.md#user-content-reading-level-2)

<div id="reading-level-3"></div>

## LEVEL 3 · Practitioner

The 5,000 samples per class per epoch are online training draws. For evaluation, use the recorded original-image denominator.

[Same level in Korean](../../../docs/revisions/conv1-okng-round1.md#user-content-reading-level-3) · [Next record](actual-2.md#user-content-reading-level-3)

<div id="reading-level-4"></div>

## LEVEL 4 · Advanced

The record reports 33 unit and integration checks and 500 read/write replacements without partially read JSON. Those checks evaluate implementation behavior.

[Same level in Korean](../../../docs/revisions/conv1-okng-round1.md#user-content-reading-level-4) · [Next record](actual-2.md#user-content-reading-level-4)

<div id="reading-level-5"></div>

## LEVEL 5 · Expert

The reported 512-pixel BF16 checks cover batches and validation connectivity in the stated environment. Full training across all ten conditions and patient-level performance were beyond that evidence.

[Same level in Korean](../../../docs/revisions/conv1-okng-round1.md#user-content-reading-level-5) · [Next record](actual-2.md#user-content-reading-level-5)
