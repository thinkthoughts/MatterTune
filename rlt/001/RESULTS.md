# RLT-MAT-001A — source-component results 001

**Status: COMPONENT PASS; full integration BLOCKED.** 2026-12-23. Registration commit 827a25c61f05fafd0b4626b49f4c8e7742ea78bf precedes execution. Harness commit ddffa88c2c1c4d2a1529c397104b61bf378c5369; report commit 3885b1921685e0d1218bf8ec39eb7ba9798c52a9.

| Evidence | Outcome |
|---|---|
| Positive/control cases A01–A09 | 9/9 PASS |
| Planted corruption cases N01–N07 | 7/7 rejected (PASS) |
| Full installed integration / real checkpoint | 2 BLOCKED |
| Fresh-copy, same-environment replay | byte-identical JSON, exit 0 |

Source AST of the actual calculator class and selected original property methods ran against explicit synthetic ASE/Torch substitutes. The pair accumulation fixture was compared with a separate centered-coordinate oracle. This exercises original component code but not ASE cache policy, trained backbone, installed package, or physical accuracy. Neither the analytic fixture nor the fake model is material evidence.

The gradient errors (eV/angstrom) at h=0.01,0.001,0.0001 angstrom were 1.62125e-5, 2.12908e-4, 1.90887e-3, all below the pre-registered 2e-3 tolerance. The double-precision path still emitted float32 forces through the property cast; fixture energy 4.397500038146973 vs independent 4.397500000000001. This is an observed source-component conversion, not a claim that upstream promises float64 output.

The wrapper forwarded the planted invalid predictions; the separate oracle rejected them. This is evidence about the independent checker's discrimination, not seven MatterTune defects.

Runtime: Python 3.12.16, NumPy 2.3.5. SHA-256:
- audit.py: 70002fcd9dac9b1d1cb4f67dc915165701401e58bac350f6a05113851f1190f4
- report.json: af2b694d77172c866ff18bfbddeac167af807c9ed034d755fe3e048c7592b84c

## Replay

From a clean checkout of the registered branch, run `python3 rlt/001/audit.py > replay.json` with Python and NumPy installed. The harness checks exact Git blob identities; exit 0 means required component checks passed. On another platform, compare outcomes and tolerances rather than demanding byte identity of floating-point values/environment metadata. Compare against the committed report. A second environment/reviewer has not yet replayed this.

Next: obtain a small installed dependency environment and exercise real ASE Calculator behavior and one permitted CPU checkpoint (do not silently install or fetch large models). Paired offline decision audit: https://github.com/thinkthoughts/LLMatDesign/tree/rlt-mat-001b/rlt/001 .
