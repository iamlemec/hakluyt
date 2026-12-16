# Coordinate map and timeline extraction

You are the coordinator. Follow [EXTRACTION.md](../docs/EXTRACTION.md).
Work from the local catalogue in read-only mode. Keep the assignment, run
name, API limits and decisions under `data/extraction/RUN/` after prepare.
Resume via `progress`. Keep extraction separate from source ingestion.

1. Run the offline estimate and baseline build. Check the date conflicts,
   common unresolved labels and scope of existing matches. Compare the
   forecast with the user's spending and call limits.
2. Prepare and preview the pilot. For an authorized API run, send only
   that packet to a fresh [map extraction worker](extract_worker.md) session. Compare
   evidence, defaults and the full reply for this pilot. Correct in the
   same session if needed. Accept when coverage and quality check out.
3. Use measured usage, peak output and the [ingestion sizing guidance](../docs/INGESTION.md#size-the-remaining-batches)
   to choose the remaining size. Revise the cost forecast. Interpret every
   voyage in the assignment, including routine records. After the pilot
   review only summaries, use a fresh session per batch and accept once.
   Follow the [retry and concurrency rules](../docs/INGESTION.md#failures-and-costs).
4. Build the complete reviewed run. Check endpoint ranges in `voyages`
   and visit ranges in `calls`. For [place research](../docs/GAZETTEER.md),
   use `unmatched.csv` to find labels and `calls` to check every occurrence.
   Treat worker suggestions as search leads. Cite historical identity and
   location separately. Keep unsupported points null.
5. Rebuild with the reviewed places. Report voyage, date, point and leg
   coverage, unresolved cases, verification results and recorded API usage.
   Keep the local files together. Leave publishing and backups to the user.
