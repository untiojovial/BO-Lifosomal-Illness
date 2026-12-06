# OSF Preregistration: answers

> **Superseded.** The texts to enter in OSF are in [paquete/osf-fields-en.md](paquete/osf-fields-en.md), which adds the full commit hashes and addenda D6 and D7. This file is kept as it was at the development closure.

Template: *OSF Preregistration*. The authoritative text is `docs/protocolo-v2.md`, in Spanish. Its SHA-256 is in `docs/osf/sello.txt`. Where this summary and the protocol differ, the protocol governs.

## Study information

**Title.** PRISM-BO: certified audits of configuration transfer for ORB-SLAM3 under unknown run coupling.

**Authors.** Eduardo Pérez González.

**Description.** Tuning a visual SLAM system on one route and reusing its configuration on another can harm accuracy. PRISM audits such a transfer by running paired panels of perturbed replays. It certifies that at most *h* of *n* transferred runs can be worse than the local runs by more than ε, under every unknown coupling between the two arms. The adaptive audit rule `cuts` buys only the optional replays that the certificate needs. This study measures, on public benchmarks, how much replay time the audit saves against running the full panel, and how often it authorizes transfers that harm the trajectory.

**Hypotheses.**
- **P2, confirmatory.** For each test unit, *D* is the relative saving in wall-clock seconds of `cuts` against the full panel. H0: E[D] ≤ 0.10; H1: E[D] > 0.10. The test is one-sided at α = 0.05.
- **P1, descriptive.** The joint rate of "authorize and harm the geometry" on test units with reference trajectories, reported with its exact one-sided 95 % Clopper–Pearson upper bound. It is not confirmatory, because the 19 independent development places needed to calibrate the margin at β = 0.15 do not exist in licence-verified public data.

## Design plan

**Study type.** Computational experiment on public datasets. No human participants.

**Blinding.** Reference trajectories are downloaded only after every decision of the phase is committed. The download refuses to run otherwise (`experiments/phase3_study.py references`).

**Study design.** Within each unit:
1. **Search.** A frozen Bayesian optimizer recommends a configuration twice, once from local data only and once with an archive of development units.
2. **Audit.** The two recommendations are audited on a 300-frame window with a panel of *n* = 8 rows per arm and *K* = 3 photometric-perturbation atoms per row. The tolerance is *h* = 2 and the margin is ε = 0.03 per atom.
3. **Evaluation.** Trajectories are evaluated on a disjoint 300-frame window.

If both recommendations coincide, a fixed control pair is audited instead. The full panel of 50 replays is always run, and every audit rule is evaluated on the same observations.

**Randomization.**
- **Units and seed.** The unit is the whole sequence. The partition into development and test is fixed in advance, except:
  - KITTI 11–21 (2 development units);
  - TUM RGB-D (half of the eligible sequences go to development).
  
  These are drawn with a seed taken from the protocol's SHA-256, after an image-only place-overlap check.
- **Within the panel.** Perturbation seeds are fixed. The random-order comparator uses seed 137.

## Sampling plan

**Existing data.** Registration prior to the creation of the test data. The public image sequences already exist. Before registration, only images and software smoke tests have touched test sequences: images were downloaded and an image-only place check was run on them. No ORB-SLAM3 replay of any test window and no test reference trajectory has been run or opened.

**Data collection procedures.**
- **Backend.** ORB-SLAM3 through pyorbslam3 0.1.3, on CPU, with a fresh process per replay.
- **Datasets.**
  - KITTI odometry, stereo: licence CC BY-NC-SA 3.0.
  - TUM RGB-D: licence CC BY 4.0.
  - EuRoC is excluded because its licence could not be verified.
- **Windows** of 300 frames: search [0, 300), audit [300, 600), evaluation [600, 900).

**Sample size.**
- KITTI: 5 test units with reference (02, 05, 06, 09, 10) and 6 without (from 11–21).
- TUM: the test half of the eligible static sequences with at least 900 associated RGB-D pairs.

The target is at least 20 units for P2, which gives a power of 0.87 at E[D] = 0.145 and SD = 0.069.

**Sample size rationale.** Statistician's simulation with about 2,500 panels per design: n = 8 lowers the probability of authorizing at a population harm of 0.75 from 34 % (n = 4) to 10 %.

**Stopping rule.** The sample is fixed. There are no interim analyses, and no units are added after results are seen.

## Variables

**Manipulated variables.** Configuration source (transferred vs local recommendation). Photometric perturbation seed. Audit rule (`cuts`, `balance`, `rounds`, `cheapest`, random order, full panel).

**Measured variables.**
- Per replay:
  - estimated poses and tracking states;
  - wall-clock seconds;
  - the proxy loss $0.7\min(1,\mathrm{RMSE}/d_0)+0.3(1-\text{coverage})$ against the nominal replay of the same configuration, in thousandths, with $d_0$ = 0.5 m for KITTI and 0.05 m for TUM.
- On the evaluation window: ATE of each arm on common support, with rigid alignment and no scale.

**Indices.**
- **D**, per unit: (full-panel seconds − `cuts` seconds) / full-panel seconds.
- **Harm**, per unit: ΔATE > η or a coverage drop greater than 5 points. η is 0.20 m for KITTI and 0.005 m for TUM. It is doubled before test if, in development, the 90th percentile of the repeat |ΔATE| exceeds η/2.

## Analysis plan

**Statistical models.**
- **P2:** mean of D over units, with a BCa bootstrap over units (10,000 resamples, seed 20261206).
- **P1:** count over units with the Clopper–Pearson bound.

**Inference criteria.** Reject H0 for P2 if the one-sided 95 % BCa lower bound of mean D exceeds 0.10.

**Data exclusion.** None after registration. Eligibility rules are fixed in advance: KITTI sequences with at least 900 frames; TUM static sequences with at least 900 RGB-D pairs and a public reference.

**Missing data.** A failing replay is rerun at most twice; after that its loss is 1000. If the geometry is undefined (fewer than 6 common frames and no coverage drop), the unit stays in the P1 denominator (units with a reference, as in the protocol), and the bound over units with defined geometry is reported alongside, together with the relative criterion ΔATE/ATE_local > 10 % of protocol section 5.

**Exploratory and sensitivity analyses.**
- Aggregation by place group.
- D in replay counts.
- Leave one dataset out.
- h ∈ {1, 3} and n = 4.
- ε ∈ {0.01, 0.02, 0.05, 0.10}.
- η × 0.5 and × 1.5.
- Spearman correlation between the proxy difference and ΔATE.
- Each rule's cost relative to the hindsight optimum.
- Decisions under physical, independent and free coupling, and γ*.
- An exploratory second backend (Open3D RGB-D odometry) on TUM.

## Other

- Repository: `untiojovial/bo-lifosomal-illness` (to be renamed PRISM-BO).
- Commit that seals the protocol: `e467e46`.
- Protocol SHA-256: see `docs/osf/sello.txt`.
- Development closure commit: see `docs/osf/cierre-desarrollo.txt`.
- Development report: `docs/resultados-fase3.md`. Development fixed η for test at 0.20 m (KITTI, unchanged) and 0.010 m (TUM, doubled by the noise rule: 90th percentile of repeat |ΔATE| = 6.0 mm > 2.5 mm); see `results/fase3/eta.json`.
- Recorded deviations (all before any test data; none changes a hypothesis, endpoint, margin or decision rule): (1) the place check counted an uninitialized OpenCV mask as inliers, fixed before the lottery; (2) a descriptive panel field (breaking γ) could not be serialized when fractional, and two development decisions were recomputed from their stored replays with no new run; (D5) the relative criterion of protocol section 5 and the P1 bound over units with defined geometry are reported alongside P1. Details in `docs/decisiones.md`.
- Code: `experiments/phase3.py`, `experiments/phase3_study.py`, `experiments/phase3_analysis.py`.
- Formal proofs: `formal/` (Lean 4.19.0).
