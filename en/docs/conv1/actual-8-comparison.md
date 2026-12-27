# Actual rounds 7 and 8 · Comparison summary

[Round 7](actual-7.md) · [Round 8](actual-8.md) · [한국어](../../../docs/revision-diffs/conv1-okng-round8-reading.md)

| Topic | Actual round 7 | Actual round 8 |
| --- | --- | --- |
| Training | The protocol trains one model for 100 epochs at zero blur. | The protocol trains a new model for 100 epochs at each of ten blur strengths. |
| Evaluation | The model with the lowest validation loss is held fixed and evaluated at all ten strengths. | Each strength has its own validation-loss selection. Classification results and the proposed research privacy score are recorded separately. |
| Recorded status | The new model was training and final test results had yet to be measured. | On November 20, 2026, the zero-blur run was still training. Neither result had been measured. |

The [full comparison in raw form](../../../docs/revision-diffs/conv1-okng-round8.md?raw=1) preserves the line-by-line and per-file changes.
