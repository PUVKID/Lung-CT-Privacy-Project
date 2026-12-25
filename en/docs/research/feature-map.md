# Follow-up · Blur in the feature map

[Project overview](../../README.md) · [한국어](../../../docs/revisions/experiment-12.md) · [Publication status](../../../docs/논문상태.md) · [Feature-map entry point](../../../docs/versions/stage-3.md)

[1 Beginner](#user-content-reading-level-1) · [2 Explorer](#user-content-reading-level-2) · [3 Practitioner](#user-content-reading-level-3) · [4 Advanced](#user-content-reading-level-4) · [5 Expert](#user-content-reading-level-5)

<a id="reading-level-1"></a>

## LEVEL 1 · Beginner

This follow-up places blur within the model’s feature-processing stage. Earlier studies applied transformations to input images.

[Same level in Korean](../../../docs/revisions/experiment-12.md#user-content-reading-level-1) · [Previous research stage](study-2.md#user-content-reading-level-1)

<a id="reading-level-2"></a>

## LEVEL 2 · Explorer

The public notebook divides ResNet50 into two connected modules and inserts the feature transformation at the pool1_pool boundary. The modules run in the same process.

[Same level in Korean](../../../docs/revisions/experiment-12.md#user-content-reading-level-2) · [Previous research stage](study-2.md#user-content-reading-level-2)

<a id="reading-level-3"></a>

## LEVEL 3 · Practitioner

Read configuration, recorded metrics and their provenance separately. The publication provides a distinction between classification records, similarity calculations and optional decoder output.

[Same level in Korean](../../../docs/revisions/experiment-12.md#user-content-reading-level-3) · [Previous research stage](study-2.md#user-content-reading-level-3)

<a id="reading-level-4"></a>

## LEVEL 4 · Advanced

Large σ settings share a global-mean path; a reuse option can share results across those conditions. Record which observations were computed separately before comparing the display.

[Same level in Korean](../../../docs/revisions/experiment-12.md#user-content-reading-level-4) · [Previous research stage](study-2.md#user-content-reading-level-4)

<a id="reading-level-5"></a>

## LEVEL 5 · Expert

The follow-up documents a test-prediction pseudo-label branch, so its post-adaptation metrics must be treated separately from untouched held-out testing. Optional decoder dependencies and fallback/example branches also limit what can be concluded from a notebook output.

[Same level in Korean](../../../docs/revisions/experiment-12.md#user-content-reading-level-5) · [Previous research stage](study-2.md#user-content-reading-level-5)
