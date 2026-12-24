# RLT-MAT-001A — preregistered component audit

Status: REGISTERED; no execution results at registration. Baseline: fea90225656d3c83c3c5eac84b95e6f2d5eece6e. Source blobs: calculator 2f050546ab9749cc247bf22183ed1023f7b28c91; properties 245d9b9ae0f90d079a6df93d46a82f5c2618193e.

Scope: execute the unmodified AST of MatterTuneCalculator and selected original property methods in a controlled seam with NumPy, fake Atoms, fake Calculator base, fake prediction model. This is source-component execution, not installed ASE/Torch integration. Full integration and real checkpoint are BLOCKED until dependencies exist; no GPU/training/model downloads. The analytic fixture is dimensioned in eV and angstrom, not physical material data.

For positions r_i, E = sum_{i<j} ||r_i-r_j||²/2 and F_i = -sum_{j!=i}(r_i-r_j). Fixture model uses pairwise accumulation; independent oracle uses centered-coordinate identity E = n/2 * sum ||r_i-mean(r)||², F_i = -n(r_i-mean(r)). Require float32 outputs within absolute 2e-5 eV or eV/angstrom and zero relative tolerance. Use deterministic three-atom fixture and shift, rotation (90°), permutation, perturbation. Finite-difference sweep h in {1e-2, 1e-3, 1e-4}; require at least two pass within 2e-3 eV/angstrom. Test total net force, source-config property names and output shapes, changed positions on explicit calculate, and source double-output cast (report observation; do not infer guarantee about downstream model).

Registered cases:
- A01 baseline oracle; A02 translation; A03 rotation; A04 permutation; A05 zero net force; A06 finite differences; A07 explicit recalculation; A08 property names/scalar/vector shape; A09 double output dtype/cast observation (assert source's float32 cast, not a correctness claim).
- N01 sign-flipped forces; N02 energy divided by atom count; N03 reindexed forces; N04 stale predictions on changed structure; N05 NaN; N06 force wrong shape; N07 energy scale/units. Independent checker must reject each injected corruption. The source wrapper is not required to reject corrupt synthetic inputs itself; this is auditor-effectiveness evidence, not a claim of upstream bugs.
- I01 installed package integration; I02 real checkpoint/native comparison: BLOCKED until actually executed; fake ASE cannot establish real cache behavior.

Report each case PASS/FAIL/BLOCKED separately; record actual expected/raw values, Python/NumPy versions, source blobs and harness SHA-256; no source rewrite. Exit nonzero for unsuccessful required component checks. Component acceptance is not whole-roadmap acceptance.