# RLT-MAT-001 — AI-independent materials science

**Status: PROPOSED / not yet executed.** Registered 2026-12-23. Independent research roadmap in the thinkthoughts fork; no upstream endorsement or claimed verification result.

## Objective

Separate AI-assisted proposal generation, written property/physical contracts, executable evaluation, independently checked relationships, and empirical evidence. Independence means an accepted record can be replayed and assessed without access to the originating generative AI service. It does not mean eliminating learned atomistic models, proving their physical accuracy from code, or bypassing provider safeguards.

## Coordinated scope and initial source pins

| Track | Repository | Initial fork main commit |
| --- | --- | --- |
| A: physical and numerical contracts | [MatterTune roadmap](https://github.com/thinkthoughts/MatterTune/blob/rlt-mat-001-roadmap/rlt/ROADMAP.md) | `fea90225656d3c83c3c5eac84b95e6f2d5eece6e` |
| B: independent proposal evaluation | [LLMatDesign roadmap](https://github.com/thinkthoughts/LLMatDesign/blob/rlt-mat-001-roadmap/rlt/ROADMAP.md) | `4532054e6037ea78beed269808b786d981bc1eca` |
| C: reproducible benchmark | [MatDeepLearn roadmap](https://github.com/thinkthoughts/MatDeepLearn/blob/rlt-mat-001-roadmap/rlt/ROADMAP.md) | `214c5cd735f1955ff26560322c43f4f2d0d3cdb6` |

These pins identify the fork baselines, not verified releases. Use separate implementation branches and preserve upstream history. Record changes explicitly. LLMatDesign documents a dependency on Fung-Lab/MatDeepLearn_dev, not the legacy MatDeepLearn repository above; resolve and pin that dependency separately. Do not treat model weights, interfaces, or properties as interchangeable.

## Shared verification protocol

1. Freeze source, dependencies, input structures, model/config/weight hashes (when permitted), random seeds, units, precision, hardware and commands. Capture original license terms separately; do not redistribute restricted model artifacts.
2. Register claim statements, applicability conditions, target property, reference implementation/oracle, finite domain, tolerances and failure/skip criteria before evaluating candidate outputs. A hash establishes identity, not scientific correctness.
3. Use both known-good and deliberately corrupted fixtures. Keep generation, numerical evaluation and independent checking separate. Report PASS, FAIL, UNSUPPORTED, TIMEOUT or BLOCKED for each registered check; never convert a missing result to PASS.
4. For accepted records, preserve raw outputs, checks, logs, manifests and exact provenance. Independent replay must execute checks, not just validate digests. Record reviewer identity and shared dependencies; label shared-implementation comparisons honestly.
5. Formalize small mathematical relationships in Lean/RLT where useful, with explicit assumptions and source correspondence. Distinguish exact theorem, floating-point check, model prediction, reference simulation and experimentally supported observation. No claim of physical truth from kernel acceptance alone.

First scope is offline CPU-sized fixtures, no new foundation-model training, no live LLM or API key required for acceptance, no large downloads unless registered and approved. Use benign ordinary benchmark materials/structures only.

## Track A — MatterTune (primary technical platform)

Paper: https://arxiv.org/abs/2504.10655

### A1 — Calculator contract and independent oracle (first implementation)
- Inspect `src/mattertune/wrappers/ase_calculator.py`, `src/mattertune/finetune/properties.py` and the selected backbone's prediction and normalization path. Register the ASE property names, shape, units and conversion conventions; distinguish energy from energy per atom and stress from pressure.
- Build an offline analytic reference (e.g. a smooth pair-distance quadratic energy on a small nondegenerate cluster). Use a deterministic fake model with the real calculator/property interface; check energy and Cartesian forces against a separately implemented oracle. Avoid mocking the wrapper under test; if imports/build are unavailable, report BLOCKED rather than claim the adapter passed.
- Include translation and rotation checks (positions and cell transformed consistently when applicable), atom permutation/force reindexing, zero net internal force for translation-invariant isolated systems, finite values, shape and property-key validation, and cache invalidation under structure changes. Restrict hypotheses to the selected fixture; do not generalize to every model.
- For a conservative force configuration, compare against minus the central finite-difference energy gradient with a preregistered step-size sweep and dtype-specific absolute/relative tolerances. Nonconservative heads are not required to satisfy this relationship; label those checks UNSUPPORTED unless an applicable contract is provided.
- Positive and negative controls: exact oracle, sign flip, per-atom/total-energy mismatch, atom-order mismatch, stale cache, NaN/Inf, perturbation outside tolerance, wrong property shape, and unit mismatch. Require expected outcomes and no silently skipped controls.
- Source observation (not a finding): the wrapper caches all implemented properties and the property config casts float values to float32; verify actual precision behavior and cache semantics with executable tests.

### A2 — Formal contract
Prove, under explicit real-arithmetic hypotheses, translation invariance and pairwise opposite forces for the analytic pair potential; derive zero total internal force. Audit theorem assumptions and provide a source-to-statement mapping. Distinguish these from numerical checks of the wrapper and model.

### A3 — Licensed real-model pilot
Choose one accessible CPU-capable backbone and freeze its checkpoint and environment. Compare its native calculator with MatterTune under matched preprocessing, units, energy reference and precision; use symmetry/finite-difference controls only for applicable properties. Record common model dependencies. Add a second backbone only if the first is replayable. Agreement is not accuracy; independently sourced reference data are needed for physical accuracy claims.

### Acceptance
A1 requires the actual wrapper and independent oracle with registered positive/negative outcomes, sealed evidence and fresh replay. A2 requires proof and explicit correspondence. A3 is optional for the first report and may be BLOCKED. Publish only the supported scope, not a blanket validation of MatterTune.

## Publication gate

The first shareable report is a bounded, independently replayable A1/B1 result, with unsuccessful or unexecuted checks clearly disclosed. Do not open upstream issues or PRs until concrete findings have been reproduced and reviewed. Share only permitted evidence and keep unrelated research out of scope. The roadmap alone is not a result.
