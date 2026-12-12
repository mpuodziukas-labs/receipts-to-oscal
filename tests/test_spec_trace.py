"""Spec traceability and the example summary line.

Runs under pytest, and as a script (`python3 tests/test_spec_trace.py`), which is how check.py runs it:
silent when green, failures on stderr and exit 1 otherwise.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUMMARY = "receipts: 7, controls: 8: satisfied 5, not-satisfied 2, not-assessed 1"


def test_every_requirement_is_covered():
    # covers: R16
    p = subprocess.run([sys.executable, os.path.join("tools", "spec_trace.py"), "SPEC.md", "tests"],
                       cwd=ROOT, capture_output=True, text=True)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "spec-trace: GREEN requirements covered" in p.stdout, p.stdout


def test_example_summary_line():
    # covers: R8
    ex = os.path.join(ROOT, "examples")
    p = subprocess.run([sys.executable, os.path.join(ROOT, "bin", "receipts-to-oscal"), os.path.join(ex, "receipts"),
                        os.path.join(ex, "control-map.tsv"), "--now", "2026-11-05T00:00:00Z"],
                       cwd=ROOT, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    assert SUMMARY in p.stderr.splitlines(), p.stderr


if __name__ == "__main__":
    bad = 0
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for name, fn in tests:
        try:
            fn()
        except AssertionError as exc:
            bad += 1
            print("FAIL: %s: %s" % (name, exc), file=sys.stderr)
    sys.exit(1 if bad or not tests else 0)
