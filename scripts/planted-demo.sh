#!/bin/bash
# Planted-failure demo for the README first screen: runs on a scratch copy or a temp file,
# never edits the tree. Expected exit code: 1.
bin/receipts-to-oscal examples/receipts examples/control-map.tsv --now 2026-11-05T00:00:00Z --require-all -o "${TMPDIR:-/tmp}/rto.json"
