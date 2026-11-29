# Validation status

- Ten IC3 tests pass, including the complete calculation/graph/report workflow
  on an explicitly synthetic fixture. All seven PNG and SVG graph outputs were
  created in a temporary test directory; none are published as real findings.
- Sixteen existing EDGAR tests also pass.
- The two-feature clustering test recovers three intentionally separated synthetic
  groups and selects the highest tested mean silhouette. This is a software test,
  not a finding about IC3 crimes.
- Tests verify missing/invalid data handling, source-page/line extraction, count
  units, zero growth bases, missing-year boundaries, and dollar-change decomposition.
- A real run was attempted. The cloud proxy denied the first official IC3 report
  before data collection. The program exited with failure and wrote a status file,
  not a completed analysis or graphs.
- IC3/FBI domains are saved in the environment draft, but runtime status still
  shows only the prior domain grants. Source extraction remains unverified on the
  live five-year report set. This is the next external prerequisite.

Do not present a ranking, crime trend, or selected k until the actual source
tables have loaded and been checked against the exported provenance rows.
