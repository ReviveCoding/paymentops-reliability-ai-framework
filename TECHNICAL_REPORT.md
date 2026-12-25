# Comparing risk scores across payment and complaint sources

Technical report · paymentops-reliability-ai-framework

A score of 0.2 from a complaint model need not mean the same thing as 0.2 from a transaction model. Ordering the two sources in a common queue makes that discrepancy consequential. The alignment study tests source-specific calibration under a 35% review budget.

## Selection

The combined panel contains 323,927 IBM AML-style rows and 200,000 CFPB rows. The temporal split assigns 314,356 to training, 78,589 to validation and 130,982 to test. The test set contains 3,449 positives under the project's proxy definitions.

The experiment compares scaling, percentile, sigmoid and isotonic transformations and evaluates blends with a combined text logistic model. Validation selected a baseline weight of zero and a source-isotonic weight of one. The selected threshold was 0.0786. The final system therefore uses the source router alone.

## Future test

| Metric | Combined text | Aligned router |
| --- | ---: | ---: |
| PR-AUC | 0.1828 | 0.2103 |
| F2 | 0.4371 | 0.4526 |
| Brier loss | 0.0972 | 0.0224 |
| High-risk capture | 92.23% | 94.17% |
| False auto-clear | 7.77% | 5.83% |

The two queue rates are complements in this evaluation. Their changes describe one redistribution of high-risk cases. Using unrounded capture rates, the queue includes 3,248 positives versus 3,181, a difference of 67. Threshold recall for the router was 0.7924, which uses a different decision rule.

## Reproduction

Use the recorded score-alignment command with the same source limits and capacity. Check the selected weight and threshold on validation before reading final metrics. A monotone map within each source can reorder observations across sources, so pooled ranking can improve even without finer ordering inside either source. The proxy labels do not establish confirmed misconduct.

## Source record

- [Project documentation at df9d57996](https://github.com/ReviveCoding/paymentops-reliability-ai-framework/blob/df9d579967a40acfd8419e47ea26f01bd90c4bd8/README.md)
- [reports/28_score_alignment_blend_experiment.md](https://github.com/ReviveCoding/paymentops-reliability-ai-framework/blob/df9d579967a40acfd8419e47ea26f01bd90c4bd8/reports/28_score_alignment_blend_experiment.md)
- [reports/score_alignment_blend_metrics.json](https://github.com/ReviveCoding/paymentops-reliability-ai-framework/blob/df9d579967a40acfd8419e47ea26f01bd90c4bd8/reports/score_alignment_blend_metrics.json)
- [docs/CLAIM_BOUNDARY.md](https://github.com/ReviveCoding/paymentops-reliability-ai-framework/blob/df9d579967a40acfd8419e47ea26f01bd90c4bd8/docs/CLAIM_BOUNDARY.md)
