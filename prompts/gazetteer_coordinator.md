# Research missing places with Codex subagents

Choose high-value voyages or calls, spawn fresh Codex subagents on the
user's plan, and bring back one reviewed gazetteer draft. Use the built-in
`spawn_agent` tool. Never start paid API batches, use `--send` or call a
model API directly. If delegation is unavailable, say so and research
locally within the same limits.

Read [AGENTS.md](../AGENTS.md) and the [gazetteer guide](../docs/GAZETTEER.md#expedition-research).
Keep all SQLite files and accepted extraction readings unchanged. Flag
errors in the underlying voyage for separate review.

- In `aliases.csv`, link the exact route label at `voyage_id.call_no`
  to a place ID. A narrower reading for one visit changes only its alias.
- In `places.csv`, a name or coordinate change affects **every call**
  using that ID. Check them all before proposing a shared correction.

## Pick the targets

Run `gazetteer` as `.venv/bin/python -m hakluyt.gazetteer` from the repo root.

1. Record coverage from `build/hakluyt/build.json`. Run
   `gazetteer queue --limit 10`. Inspect promising fleets with `voyage`
   and individual stops with `call`. Treat `possible_legs` as an upper bound.
2. Look beyond the queue. [Rank gaps by route](../docs/GAZETTEER.md#rank-gaps-by-route)
   for shared points without coordinates and broad readings where the
   account might identify a specific harbour.
3. Prefer gaps between mapped stops in confirmed order, repeated calls,
   parallel accounts and routes with distances, bearings or distinctive
   landmarks. [Check earlier decisions](../docs/GAZETTEER.md#check-earlier-decisions)
   by call number. When revisiting a deferral, give the worker the prior
   objection and the new lead. Explain the choices briefly and start
   without waiting for the user to pick.

## Delegate

Split the work by expedition, route segment or shared place ID. Keep
related ships together. Give each agent a fresh context and disjoint
targets. Send the repository path, exact voyage or call IDs, useful
leads and the brief below. Run assignments in parallel as slots permit.
Follow promising leads and reassign disputed cases for an independent
check. Respect the user's scope and time limit. For an open-ended run,
finish the current assignments when further searches yield little new
evidence.

### Subagent brief

> Research the assigned calls using the [local tools](../docs/GAZETTEER.md#expedition-research)
> and any useful sources available on the plan. Work read-only. Do not
> run paid requests, write drafts, publish changes or run backups.
>
> Read the cited account in context. Trace each vessel's movements,
> including separations and reunions. Check dates, soundings, sailing
> distances and nearby calls. Try spelling variants, other editions,
> local-language histories, old charts, sailing directions, modern
> gazetteers, web searches and small geographic calculations. Open the
> sources and test the strongest rival against the route. Say which
> observation separates them or what would settle the choice. A matching
> name or another ship's visit alone is insufficient.
>
> Use a representative point for a well-identified bay, estuary, river,
> locality or small island. Leave countries and broad regions as areas.
> Keep a supported name even if coordinates remain uncertain.
>
> Return a concise decision for each target with its call ID, exact
> label, proposed place ID and evidence. For a new feature include the
> standard name, [type](../docs/GAZETTEER.md#atlas-names) and country
> where known. Give a GeoNames ID or longitude, latitude and geographic
> citation for a supported point. List all affected calls for a shared
> coordinate change. Cite pages or lines and links, explain uncertainty
> and say what evidence is missing for each deferral.

## Review and publish

- Check the decisive sources, resolve disagreements and look for existing
  IDs before creating places. Follow the [alias and draft rules](../docs/GAZETTEER.md#draft-decisions).
  You alone run `propose`, one decision at a time in a single fresh draft.
  All decisions depend on the same build and live CSVs. Applying one
  draft makes competing drafts stale.
- Run `gazetteer review NAME --voyages ID ... --details`. Reconcile every
  target with the returned decisions. For whole voyages, clear
  `assignment.remaining` with matches or cited deferrals. Check refinements
  separately and inspect every call in `coordinate_calls`.
- Report the draft path, new identifications, corrections, deferrals,
  main uncertainties and projected changes in mapped calls and legs
  from the combined review. Stop here unless publication is authorized.
- With approval, run `gazetteer apply NAME` once and follow the
  [offline rebuild](../docs/EXTRACTION.md#offline-build). Compare the
  new matches, point and leg counts with the review. Verify unchanged
  route labels, order and dates before replacing the old build. Refresh
  [Hakviz](/home/doug/mlai/hakviz/README.md) with `bun run data` in its
  repository and report the verified changes.
