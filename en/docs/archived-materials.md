# Archived research materials

[Project](../README.md) · [English revision index](REVISION_INDEX.md) · [Korean revision index](../../docs/REVISION_INDEX.md)

Read by level · [1 Beginner](#user-content-reading-level-1) · [2 Explorer](#user-content-reading-level-2) · [3 Practitioner](#user-content-reading-level-3) · [4 Advanced](#user-content-reading-level-4) · [5 Expert](#user-content-reading-level-5)

<a id="reading-level-1"></a>

## LEVEL 1 · Beginner

Use this guide to identify the experiment or working folder behind a public record. The entries cover notebook preparation, saved result tables, imaging experiments, and manuscript support materials. The revision index lists the later Conv1 experiment series separately.

<a id="reading-level-2"></a>

## LEVEL 2 · Explorer

| Evidence | Question to ask |
| --- | --- |
| Preparation notebook or helper | What input, model, or output structure does it prepare? |
| Saved result table | Which conditions and denominators were used for those values? |
| Experiment or comparison record | What changed in the transform, the split, or the evaluation? |

<a id="reading-level-3"></a>

## LEVEL 3 · Practitioner

<a id="archive-folder-1"></a>

### Materials folder 1 · ResNet50 comparison settings

Start with the saved notebook settings and compare which inputs, model and evaluation path belong to the same run. The folder is a configuration reference.

[Korean record](../../docs/revisions/folder-1.md) · [Comparison record, Korean](../../docs/revision-diffs/folder-1-열람.md)

<a id="archive-folder-2"></a>

### Materials folder 2 · Notebook preparation tools

The Node.js utilities align training and monitoring cells in the blur and block notebooks and prepare a combined notebook. Generated cells describe intended execution.

[Korean record](../../docs/revisions/folder-2.md) · [Comparison record, Korean](../../docs/revision-diffs/folder-2-열람.md)

<a id="archive-folder-3"></a>

### Materials folder 3 · Small privacy-score check

This record illustrates how the SSIM-based score and the separate PSNR reference are calculated for a small set of conditions. Keep the calculation check separate from model evaluation.

[Korean record](../../docs/revisions/folder-3.md) · [Comparison record, Korean](../../docs/revision-diffs/folder-3-열람.md)

<a id="archive-folder-4"></a>

### Materials folder 4 · Manuscript support files

Read the metric and figure code alongside the follow-up manuscript materials. The scripts describe producing or reporting evidence, so consult the associated run record for any reported result.

[Korean record](../../docs/revisions/folder-4.md) · [Comparison record, Korean](../../docs/revision-diffs/folder-4-열람.md)

<a id="archive-experiment-6"></a>

### Input blur · Second experiment

Input images are blurred before the ResNet50 path. Read the image transformation conditions and the saved classifier evidence together.

[Korean record](../../docs/revisions/experiment-6.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-6-열람.md)

<a id="archive-experiment-7"></a>

### Input block rearrangement · Second experiment

Image blocks are repositioned before classification. Keep the rearrangement condition matched to its saved model and evaluation record.

[Korean record](../../docs/revisions/experiment-7.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-7-열람.md)

<a id="archive-experiment-8"></a>

### Input block rearrangement followed by blur

This record applies block rearrangement before blur at the input. Compare the same pair of settings and preserve their order when interpreting saved results.

[Korean record](../../docs/revisions/experiment-8.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-8-열람.md)

<a id="archive-experiment-9"></a>

### Input blur · Split model

The blur is applied to the input before the split model. The notebook describes augmentation before the train/test split and contains an incomplete multiline string that needs checking before execution.

[Korean record](../../docs/revisions/experiment-9.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-9-열람.md)

<a id="archive-experiment-10"></a>

### Input block rearrangement · Split model

The rearrangement happens at the input before the split model. The notebook records post-augmentation splitting, feature images and separate edge/cloud weight paths.

[Korean record](../../docs/revisions/experiment-10.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-10-열람.md)

<a id="archive-experiment-11"></a>

### Combined input transformations · Split model

The notebook applies block rearrangement then blur at the input. It splits the original samples before training augmentation. This differs from applying blur directly to features at the stage boundary.

[Korean record](../../docs/revisions/experiment-11.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-11-열람.md)

<a id="archive-experiment-13"></a>

### Histology interface and training notebook

This separate record includes a prediction interface and model training materials. The five-label interface and three-class training file require evidence of a matching model before their outputs can be compared.

The download badge image in the archived README is unavailable. The [same ZIP link used by the original README](https://raw.githubusercontent.com/SaharStudios/LungCancerClassification/main/lung_colon_image_set/Cancer-Classification-Lung-v1.7.zip) remains available.

[Korean record](../../docs/revisions/experiment-13.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-13.diff)

<a id="archive-experiment-14"></a>

### Additional training, similarity and plot code

Choose the saved script by model, input type and evaluation purpose. The code collection spans different conditions, so each measurement needs the matching configuration and output.

[Korean record](../../docs/revisions/experiment-14.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-14-열람.md)

<a id="archive-experiment-original-blur"></a>

### Input blur · First experiment

The saved JSON records classifier metrics for ten input-blur conditions. Match the condition before comparing accuracy, AUC, recall or confusion matrices.

[Korean record](../../docs/revisions/experiment-original-blur.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-original-blur.diff)

<a id="archive-experiment-original-block"></a>

### Input block rearrangement · First experiment

The saved JSON records classifier metrics for ten block conditions. Compare like-for-like conditions and use the saved denominators when interpreting class-level metrics.

[Korean record](../../docs/revisions/experiment-original-block.md) · [Comparison record, Korean](../../docs/revision-diffs/experiment-original-block.diff)

<a id="reading-level-4"></a>

## LEVEL 4 · Advanced

Check the transformation location, the order of combined transformations, the split and augmentation order, and the matching model weights. Input transforms and transforms inside the model represent different conditions. Compare metrics only after checking the same dataset scope, split and metric definition.

<a id="reading-level-5"></a>

## LEVEL 5 · Expert

Trace numerical claims to the saved result and its own comparison record. Keep code-defined settings, recorded run output and manuscript interpretation separate. A resemblance score depends on its definition and evaluation setup. The archive documents research evidence and does not establish clinical performance or a general privacy guarantee.
