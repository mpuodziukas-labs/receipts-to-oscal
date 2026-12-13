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
