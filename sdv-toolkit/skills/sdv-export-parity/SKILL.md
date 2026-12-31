---
name: sdv-export-parity
description: Verify SportsDataverse CSV exports, sdvplot charts, accessible tables and summaries against the same filtered records when reviewing analytics or data tools.
---

# Verify the exported sample

Start from a reproducible local or public sample in sportsdataverse-web/frontend. Use synthetic records for private workflows. Read the calculation, the view selector and the actual export code.

1. Run `npm run test:review -- -g distribution` with SDV_REVIEW_URL set to the approved app. Run the changed module's focused node tests. For ladder calculations use sdv-metric-parity. Check ties, blank markers, zeroes, quoted text, duplicate keys, sparse groups and empty selections.
2. Independently recompute the included and excluded row counts and the displayed statistic from the input. Preserve the cutoff, units and denominator. Check each CSV with a real CSV reader that handles multiline fields. Compare per-group counts and ranks, not just the shape. Verify masked values and spreadsheet formula protection. Recheck downloads after changing filters.
3. Compare the plotted data series, accessible text and exported rows. Check that a square mark represents the intended bin or record. Verify legends, clipping, color contrast and focus at narrow and wide widths. Inspect a real PNG when offered, including glyphs and labels. Never infer a readable chart from file size alone.
4. For an empty selection verify that no stale download is offered. Keep customer values, file names and credentials out of artifacts.

Report the sample definition, independent result, observed result, absolute difference and any deliberately rounded presentation. Identify untested formats. A disagreement in the underlying data needs a reproducer before approval.
