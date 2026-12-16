# Controls

This is a control template, not an operating control. Each row names a NIST control this repo supports and the command that shows it. "Supports" means the repo is evidence toward the control. It does not mean that any system has put the control in place or that the control works there.

<!-- controls:begin sha=191c6d66 -->
| framework | control | control title | what this repo does | proving command |
|---|---|---|---|---|
| NIST SP 800-53 Rev 5 | CA-2 | Control Assessments | Marks a control with no receipt not-assessed and a failing one not-satisfied, never satisfied. | `python3 tests/selftest_convert.py` |
| NIST SP 800-53 Rev 5 | SI-7 | Software, Firmware, and Information Integrity | Fails verification when one status is flipped in a copy of the output. | `python3 tests/selftest_verify.py` |
| NIST SP 800-53 Rev 5 | SA-11 | Developer Testing and Evaluation | Runs the converter and verifier self-tests. | `make test` |
| NIST SSDF (SP 800-218) | PW.8 | Test Executable Code to Identify Vulnerabilities | Plants single-line bugs in the converter and requires each to fail a test. | `make mutants` |
<!-- controls:end -->

The OSCAL file [controls/assessment-results.json](controls/assessment-results.json) also holds the 3 SP 800-53 and AI RMF rows. The receipts-to-oscal tool wrote it in OSCAL 1.1.x from one run of each command. It leaves out the CSF 2.0, SSDF and AI 600-1 rows, because the tool reads only SP 800-53 and AI RMF ids. A script writes this page. To change it, edit the row source and rebuild.
