# Large repositories and monorepos

- Inventory first; never read every file. Use directory listings, manifests, search and bounded file reads.
- Treat each independently deployable app, service or package as a subsystem. Build a top-level system map first.
- Prioritise by risk and change: money, auth, data writes, most-changed folders (git history if available), user-facing critical journeys.
- Sample strategically: one representative file per pattern (controller, service, repository, test), then deepen where risk is high.
- Skip generated, vendored, build output, minified and binary files; list them as excluded.
- Track coverage in the pack: analysed, sampled, excluded (and why), inaccessible.
- Never assume an uninspected module behaves like an inspected one.
- For very large repos, agree a staged plan with the user (e.g. stage 1: system map + CI + test landscape; stage 2: top 3 risky services).
