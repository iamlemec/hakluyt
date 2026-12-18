# Research historical place names with paid API batches

Use this workflow only when the user requests paid batches. For research
on the Codex plan, use the [gazetteer coordinator](gazetteer_coordinator.md).

Use the [gazetteer CLI](../docs/GAZETTEER.md#research-batches). Keep the
catalogue and input build unchanged throughout the run.

1. Record the selection, model and authorized limits in
   `data/gazetteer/runs/RUN/prompt.md` after preparing a fresh run.
   Preview the first batch offline. For `--refine`, use the
   [refinement prompt](gazetteer_refine.md) and report controls separately.
2. Send only authorized requests. Check the first packet, account evidence,
   citations and [readings](gazetteer_identify.md) directly. Rank local
   records, then check the [selections](gazetteer_select.md). Estimate
   remaining costs from recorded usage, including searches and corrections.
   Check billing before retrying an interrupted request.
3. Work through the remaining batches within budget. Review summaries
   and correct invalid responses before the next stage. Run the
   [audit](gazetteer_audit.md) after all selections so it can compare
   readings across voyages.
4. Run `finish`. Review the evidence and remaining warnings in `calls.csv`.
   Check namesakes, reused IDs, conflicting accounts and whether each
   point represents the historical feature. Keep supported names without
   a point where necessary. Leave unidentified calls open.
5. Stop after review for `--refine`. For an approved whole draft of
   previously unidentified calls, use `accept`. It updates both live
   CSVs. [Refresh the map](../docs/EXTRACTION.md#offline-build) and check
   coverage, unchanged routes and dates, and breaks at unmapped calls.
   Report identifications, points, deferrals, usage and open questions.
