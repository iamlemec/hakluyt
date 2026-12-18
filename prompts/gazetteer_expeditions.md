# Identify missing calls on three expeditions

Completed pilot. For a new assignment use the [research coordinator](gazetteer_coordinator.md).

Research the 68 unidentified calls on these eight vessels. Work through
one expedition at a time. Save a cited proposal or deferral for every call.

| Expedition | Voyage IDs | Calls without IDs |
| --- | --- | ---: |
| Cumberland, 1586–87 | 9, 8664 | 10 |
| Fenner, 1566–67 | 67, 68, 69 | 26 |
| Cavendish (Candish), 1586–88 | 8644, 8645, 8646 | 32 |

Read [the gazetteer guide](../docs/GAZETTEER.md#expedition-research).
From the Hakluyt repository root, start with
`.venv/bin/python -m hakluyt.gazetteer voyage 9`. Use the local commands
and web research. Save decisions with `propose expeditions1`. If the
draft exists, review it and resume the remaining calls.

- Read the route and the cited Hakluyt text. Check dates, bearings,
  soundings and nearby stops. Compare consorts, prizes and detached boats.
  Check that each ship actually made the call before grouping decisions.
- Investigate historical names in local languages, old charts and regional
  histories. Verify earlier proposals. A matching name, a nearby point or
  another ship's record alone does not settle an identification.
- Reuse place IDs when supported. Use a representative point for a
  recognizable bay, estuary, locality or small island. Keep broad regions
  as areas. Accept a supported identity without coordinates if necessary.
  Cite the edition and page or working lines, link external evidence and
  explain uncertainty. For a deferral, say what is missing.
- For Cumberland, check Greene Island against Isla Gorriti, and compare
  the island south of Baya with 11350.1 and 11354.1. Separately review
  the Sierra Leone pilot and the Camamu Bay record. Check every affected
  call before proposing a shared coordinate change. Count refinements
  separately from the 68 unidentified calls.

After each expedition run

```sh
.venv/bin/python -m hakluyt.gazetteer review expeditions1 --voyages 9 8664 67 68 69 8644 8645 8646
```

Finish when `assignment.remaining` is empty. Check the full draft with
`review expeditions1 --details`. Leave it for review. Do not run `apply`,
paid API batches or backups. Leave live CSVs, catalogue, code and build
unchanged. Report the draft path, proposed identifications, deferrals,
projected changes in mapped calls and legs, and the main uncertainties.
