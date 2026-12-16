# Spec

Goal: a converter from gate receipts to an OSCAL assessment-results document with a hash chain over the evidence, and a verifier that exits 1 on tamper.

## Commands

| step | command | what it proves |
|---|---|---|
| oracle | `bash check.sh` | runs every selftest step including the mutation harness; `make test` runs the steps other than the mutation harness |
| tests | `make test` | the steps in the Makefile test target pass; it prints `need: pip install pytest` and exits 1 when pytest is missing |
| mutants | `make mutants` | exit 1 if any mutant survives or if fewer than 3 are defined |
| regen | `make regen` | nothing is generated, a cold clone stays clean |
| check | `make check` | every tracked python file compiles and SPEC.md exists |

Limits: see the README.


Shows, with a runnable check, that gate receipts (gate name, exit code, timestamp, commit sha) become an OSCAL 1.1.x assessment-results document, that a hash chain over the evidence makes any later edit detectable, and that a control with no evidence is reported as a gap and never as a pass. For engineers and reviewers who want to re-derive the result, not trust it.

This is a mapping, not an attestation or audit opinion. It records what gate receipts say and which controls they are mapped to. It does not say a control is implemented, effective or compliant.

## Problem

Evidence for continuous compliance is often collected by hand: a screenshot of a green pipeline, a spreadsheet row, a pasted log. Screenshots rot and nobody can re-derive them. The gates already exist and already return an exit code. What is missing is a small, checkable step between "the gate ran" and "the control has evidence": the receipt, its age, its hash, and a machine-readable statement of which controls it supports and which have nothing.

## Non-goals

- No claim that any control is implemented, effective or compliant.
- No signing or authenticity. The chain is integrity only (see `docs/LIMITS.md`).
- No check that a receipt is true, or that a gate tests the right thing.
- No OSCAL JSON-schema validation. The stdlib validator checks the fields this tool emits.
- No waiver or exception mechanism; not-assessed means "no receipt", not "not applicable".

## Requirements

Each requirement has one ID and names the command whose output decides it. A test covers a requirement with the tag `covers: R<n>` in a comment. Commands run from the repository root with Python 3.

- **R1** Every control in the map gets exactly one finding, derived from receipts only, with status `satisfied`, `not-satisfied` or `not-assessed`. A receipt that no control maps to becomes an observation and adds no finding. Oracle: `python3 tests/selftest_convert.py` prints `selftest convert: 91/91`.
- **R2** A control with no receipt is `not-assessed`. OSCAL has only `satisfied` and `not-satisfied`, so the finding state is `not-satisfied` with reason `other` and the exact value in the `assessment-status` prop; a gap never maps to state `satisfied`. Oracle: `python3 tests/selftest_convert.py` prints `selftest convert: 91/91`.
- **R3** A receipt with rc not 0, a receipt older than the maximum age (default 168 hours, exactly the maximum is still fresh, `--max-age-hours` overrides it), or a receipt dated more than 5 minutes after the assessment time makes the control `not-satisfied` with the reason recorded. A failure outranks a gap, and rc outranks staleness. Oracle: `python3 tests/selftest_convert.py` prints `selftest convert: 91/91`.
- **R4** The newest receipt per gate decides; older receipts stay in the document as observations. A control with several gates is satisfied only when every gate has a fresh passing receipt. Oracle: `python3 tests/selftest_convert.py` prints `selftest convert: 91/91`.
- **R5** Bad input stops the run with exit 2 and no document on stdout: malformed receipts (nine shapes plus binary), an empty receipts directory or one holding only dotfiles ("0 receipts" is never a pass), a missing receipts directory, and a bad control map (unknown framework, malformed id, wrong header, short row, duplicate row, no rows). Oracle: `python3 tests/selftest_convert.py` prints `selftest convert: 91/91`.
- **R6** `--require-all` exits 1 when any control is not satisfied and exits 0 when every control is satisfied; without it a gap still exits 0 with the report written. Oracle: `python3 tests/selftest_convert.py` prints `selftest convert: 91/91`.
- **R7** The output is deterministic: the same receipts, map and `--now` give byte-identical JSON, the checked-in example regenerates byte for byte, and regenerating from the receipts reproduces an honest document exactly. Oracle: `bin/receipts-to-oscal examples/receipts examples/control-map.tsv --now 2026-11-05T00:00:00Z | cmp - examples/out/assessment-results.json && echo identical` prints `identical`.
- **R8** On the bundled example (assessed at `2026-11-05T00:00:00Z`) the tool reports 7 receipts and 8 controls with 5 satisfied, 2 not-satisfied and 1 not-assessed. Oracle: `bin/receipts-to-oscal examples/receipts examples/control-map.tsv --now 2026-11-05T00:00:00Z -o out.json` prints `receipts: 7, controls: 8: satisfied 5, not-satisfied 2, not-assessed 1`.
- **R9** Each observation carries the sha256 of the receipt bytes, the observations form a hash chain, and a head hash covers the findings and metadata. On an untouched document `bin/oscal-verify` exits 0, and with `--receipts` it also rehashes the receipt files. Oracle: `bin/oscal-verify examples/out/assessment-results.json --receipts examples/receipts` prints `chain: 7/7 links verify`, `head: ok` and `oscal-verify: intact`.
- **R10** `bin/oscal-verify` exits 1 and names what broke for any edit to a finding, observation, metadata field, prop or chain value, for reordered, deleted or removed observations, for an appended result, for input that is not a document, and (with `--receipts`) for a receipt edited, emptied or missing after the fact. A missing argument or missing file exits 2. Oracle: `python3 tests/selftest_verify.py` prints `selftest verify: 50/50`.
- **R11** `bin/oscal-validate` accepts the tool's own output with N/N structural checks passing (N above 30) and exits 1 with `structural: FAIL` on a missing required key, a bad or version-1 uuid, a duplicate uuid, a date without a zone or impossible date, an unknown method, a state other than `satisfied` or `not-satisfied`, a dangling observation reference, or input that is not JSON. A missing argument exits 2. Oracle: `bin/oscal-validate examples/out/assessment-results.json` prints `structural: 590/590 checks pass`.
- **R12** The `compliance-trestle` step is optional and is never reported as valid when it did not run. When trestle is not importable `bin/oscal-validate` prints exactly one `trestle:` line, `trestle: SKIPPED (not installed)`. When it is importable the line reads `trestle: PASS` or `trestle: FAIL (...)`, and a FAIL exits 1. The PASS and FAIL paths are exercised only against a stand-in package in `tests/fixtures/fake-trestle`, not a real install. Oracle: `bin/oscal-validate examples/out/assessment-results.json` prints `trestle: SKIPPED (not installed)` when trestle is absent, and `python3 tests/selftest_validate.py` prints `selftest validate: 48/48`.
- **R13** The mutation harness breaks the code 24 ways in a throwaway copy and requires a selftest to fail for each; a mutation whose old text is not found exactly once counts as survived, and an unmutated control copy of each selftest must pass first. Oracle: `python3 tests/mutants.py` prints `mutants 24/24 killed`.
- **R14** Every repository file is plain ASCII with no local path, and a scan of zero files is a failure, not a pass. The scan proves itself on a planted bad tree first. Oracle: `python3 tests/hygiene.py` prints `selftest hygiene: 5/5`.
- **R15** `python3 check.py` (also `./check.sh`) runs every step, prints `CHECK: GREEN (6 steps)` and exits 0 only when every step passed; it exits nonzero on any red step and on an unknown step name. Oracle: `./check.sh` prints `CHECK: GREEN (6 steps)`, and `python3 -m pytest tests/test_check.py` prints `2 passed in` followed by the elapsed time.
- **R16** Every requirement in this file is covered by a test tagged `covers: R<n>`, no tag names a missing requirement, and the full `python3 check.py` run fails with `RED: spec` when either rule breaks. The spec step prints nothing when green, so the printed baseline above does not change. Oracle: `python3 tools/spec_trace.py` prints `spec-trace: GREEN requirements covered 16/16`.

## Edge cases

| command | case | expected | requirement |
|---|---|---|---|
| `python3 tests/selftest_convert.py` | no receipt for a mapped control | not-assessed, state not-satisfied, never satisfied | R2 |
| `python3 tests/selftest_convert.py` | receipt exactly 168 hours old | still fresh | R3 |
| `python3 tests/selftest_convert.py` | receipt dated in the future | not-satisfied | R3 |
| `python3 tests/selftest_convert.py` | one gate failing, another missing | not-satisfied (failure outranks gap) | R3 |
| `python3 tests/selftest_convert.py` | empty receipts directory | exit 2, no document | R5 |
| `python3 tests/selftest_convert.py` | every control satisfied under `--require-all` | exit 0 | R6 |
| `python3 tests/selftest_verify.py` | one flipped `not-satisfied` in a copy | `oscal-verify` exit 1 | R10 |
| `python3 tests/selftest_validate.py` | trestle not installed | `trestle: SKIPPED (not installed)` | R12 |

## Failure modes (pre-mortem)

Assume the repo was found misleading six months from now. The likely causes, and the check that prevents each:

| command | cause | check |
|---|---|---|
| `python3 tests/mutants.py` | a gap counted as a pass | mutant `gap-counts-as-satisfied` is killed (R13); missing-receipt test (R2) |
| `python3 tests/mutants.py` | a stale or failing receipt left looking current | mutants `stale-ignored` and `rc-ignored` are killed (R13) |
| `python3 tests/mutants.py` | an edited document still verifies | tamper tests plus mutants `head-ignores-findings` and `link-hash-unchecked` (R10, R13) |
| `python3 tests/mutants.py` | the optional validator reported as run when it was skipped | mutant `skipped-trestle-says-valid` is killed (R12, R13) |
| `python3 tests/golden.py` | the example output drifts from the code | regeneration is compared byte for byte (R7) |
| `python3 tools/spec_trace.py` | a requirement loses its test | the spec step of `check.py` goes red (R16) |

## Traceability

`python3 tools/spec_trace.py --table` prints the requirement-to-test map. `python3 check.py` runs the same check as a silent step and fails on any uncovered requirement or unknown tag.

## Limits

What this repo does not prove is in `docs/LIMITS.md`; the gate-to-control rationale and its "does not show" column are in `docs/CONTROL-MAPPING.md`. Neither is repeated here. In short:

- The example receipts and the control map are synthetic and labelled so in `docs/CONTROL-MAPPING.md`. The gate-to-control assignment is the author's judgment for an assessor to accept or change.
- Integrity is not authenticity: the chain detects edits to an honestly produced document, and a forger who recomputes every hash produces a document that verifies.
- A receipt is a claim by whatever wrote it; shape, age and exit code are checked, truth is not.
- The structural validator is not the OSCAL JSON schema. The trestle call path is exercised only against a stand-in package.
- Timing is not a requirement. The `check wall: ... ms` line varies by machine (about 14 s in the one run measured while writing this spec) and no latency budget is claimed.
- Tests were run with Python 3.11; older versions were not run.
