# PRISM-BO · Protocol v2 · Registration summary

This summary of the registered study is prepared for OSF. It reproduces the decisions of the sealed protocol (`docs/protocolo-v2.md`, in Spanish) and of the code at the registered commit. Where this summary and the sealed protocol differ, the protocol governs. Addenda D6 and D7 were recorded after the registered commit but before any test data existed. They are identified below by their own commits.

## 0. Identification

| Item | Value |
|---|---|
| Title | PRISM-BO: certified audits of configuration transfer for ORB-SLAM3 under unknown run coupling |
| Author | Eduardo Pérez González |
| Repository | https://github.com/untiojovial/BO-Lifosomal-Illness (public; GPL-3.0-or-later) |
| **Registered commit** (development closure, protocol step 3.4) | `c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8` (2026-12-06T05:45:18Z) |
| Protocol sealing commit | `e467e468b0e665e1969258dea51a6ae19c2c23bf` (2026-12-06T00:34:43Z) |
| Protocol file and SHA-256 | `docs/protocolo-v2.md`, `1ffd95f3c65841bca0bfb2e23c9186350749215067702f715d1939d74cf1058f` (identical at the sealing and the registered commit) |
| Place check and lottery commit | `d18185bd3629296ad3bb08840fad160b90c82396` |
| Addendum D6, venue rule | `7d76ac7eb372c350c82f76c69d75b3a0bc81ea07` (2026-12-06T05:58:49Z) |
| Registration gate (code refuses test runs before registration) | `b1ec92c3d78f7217ca5a9fce66d4c94ffa36a20d` |
| Addendum D7, pre-registration clarifications | `73a2e5e695d914fac12cd14294e1d9026faabb05` (2026-12-06T12:04:29Z) |
| Snapshot of the registered commit | https://github.com/untiojovial/BO-Lifosomal-Illness/archive/c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8.zip (a `git archive` copy is also uploaded) |

## 1. Research question

When a configuration of ORB-SLAM3 tuned on one route is transferred to another route, how much replay time does a certified audit save compared with running the full panel? And how often does it authorize a transfer that harms the trajectory?

The audit (PRISM) compares paired panels of perturbed replays of the transferred and the local configuration. It certifies that at most *h* of *n* transferred rows can be worse than the local rows by more than ε, under every admissible coupling of the two arms. The coupling between runs of the two arms is unknown. The rule `cuts` buys only the optional replays the certificate needs.

## 2. Hypotheses

**P2, confirmatory, directional.** For each test unit,

D = (cost of the full panel − cost of `cuts`) / cost of the full panel,

where each cost is the sum of the cold wall-clock seconds, as measured, of the replays the procedure uses.

- H0: E[D] ≤ 0.10.
- H1: E[D] > 0.10.
- One-sided test at α = 0.05.
- Predicted effect, from data available before sealing: E[D] ≈ 0.145, SD 0.069.

**P1, descriptive.** The joint rate of "authorizes and harms the geometry" over the test units with a reference trajectory, with its exact one-sided 95% Clopper–Pearson upper bound. There is no confirmatory claim and no success threshold. A confirmatory version would need at least 19 independent development places (β = 0.15, α = 0.05), and licence-verified public data do not provide them.

**Secondary, all descriptive:**
- the authorization rate;
- the harm rate given authorization;
- the rate of good transfers rejected;
- the Spearman correlation between the proxy difference and ΔATE;
- the cost of `balance`, `rounds`, `cheapest` and a fixed random order relative to the hindsight optimum;
- decisions under physical, independent and free coupling, and the breaking coupling γ*;
- wall-clock time.

## 3. Units and data split

**Unit.** The unit is the whole sequence. Its three 300-frame windows are never split across partitions, and no window is an independent unit.

**Datasets:**
- KITTI odometry (stereo; CC BY-NC-SA 3.0);
- TUM RGB-D (static sequences; CC BY 4.0).

EuRoC MAV is excluded because its licence could not be verified.

**Split.** The split is fixed in `results/fase3/units.json` at the registered commit. It is the output of the image-only place check and of the lottery, both committed in `d18185b`. The lottery seed is the first 16 hex digits of the protocol's SHA-256.

- **KITTI with a reference:**
  - archive source: 00;
  - development: 01, 07, 08;
  - test: 02, 05, 06, 09, 10.
- **KITTI without a public reference:**
  - development: 12, 19 (lottery);
  - test: 11, 13, 15, 16, 18, 21 (P2 only).
- **TUM RGB-D.** 21 of 29 candidates are eligible (at least 900 associated RGB-D pairs).
  - Development: freiburg1_floor, freiburg1_plant, freiburg1_room, freiburg2_large_no_loop, freiburg2_pioneer_slam, freiburg2_pioneer_slam2, freiburg3_nostructure_texture_near_withloop, freiburg3_structure_notexture_near, freiburg3_structure_texture_near, freiburg3_teddy.
  - Test: freiburg1_teddy, freiburg2_360_hemisphere, freiburg2_desk, freiburg2_large_with_loop, freiburg2_pioneer_slam3, freiburg2_rpy, freiburg2_xyz, freiburg3_cabinet, freiburg3_large_cabinet, freiburg3_long_office_household, freiburg3_structure_texture_far.

The test totals are 22 units for P2 (11 KITTI and 11 TUM) and 16 units with a reference for P1 (5 KITTI and 11 TUM).

**Place check.** The largest inlier count among the 130 KITTI pairs was 57, below the threshold of 150, so no sequence was moved and every KITTI sequence is its own place group.

**Place groups for sensitivity.** In KITTI each sequence is its own group. In TUM the groups are fr1, fr2_pioneer, the rest of fr2, and fr3.

## 4. Procedure per unit

1. **Windows.** Search [0,300), audit [300,600), evaluation [600,900), counted from the start of the sequence. TUM frames are the first 900 RGB-depth pairs associated within 20 ms.
2. **Configurations.** 900/1500/2100 ORB features × initial FAST threshold 12/28 (minimum 7).
3. **Search.** A frozen Bayesian optimizer (AdaptiveTransfer, AxisForge3D at commit 80013bcb) starts at (1500, 12) and makes two expected-improvement queries without repetition. Archives are built with seed 73.
   - The local arm uses an empty archive.
   - The transferred arm uses the development archives of the same dataset, plus KITTI 00, never including the unit itself.
   - If the two recommendations coincide, the fixed control pair (900, 28) against (2100, 12) is audited instead. The unit still counts for P2.
4. **Audit panel.**
   - Size: n = 8 rows per arm, K = 3 photometric-perturbation atoms per row, h = 2 (δ = 0.25), ε = 0.03 per atom (90 in summed thousandths).
   - Seeds: 5000 + 10i + k, shared by both arms.
   - Pending atoms lie in the interval [0, 1000].
   - Replays: 34 mandatory and 16 optional. The full panel of 50 is always run, and every rule is evaluated on the same observations.
5. **Rules.** `cuts` (primary), `balance`, `rounds`, `cheapest`, a fixed random order (seed 137), and the full panel.
   - The price of revealing a row is the mean seconds of the mandatory replays of its configuration in the same panel.
   - What a rule pays is the measured seconds of the replays it buys.
6. **Replays.**
   - Each replay is a fresh process and a fresh map, with a timeout of 900 s.
   - A failed replay is rerun at most twice. If all attempts fail, its loss is 1000 and its seconds are the sum of the failed attempts. If a retry succeeds, only that attempt's seconds count.
7. **Evaluation**, on units with a reference only.
   - Runs: the nominal run and one repetition of each audited configuration, on the evaluation window.
   - Alignment: each arm is aligned with the reference separately by a rigid transform without scale, on frames valid in both arms. In TUM, the reference is associated by timestamp within 20 ms.

## 5. Metrics

- **Loss of a replay.** 0.7·min(1, RMSE/d0) + 0.3·(1 − coverage), in thousandths, against the nominal replay of the same configuration.
  - d0 is 0.5 m for KITTI and 0.05 m for TUM.
  - Poses are rounded to 10⁻⁶ m.
  - With fewer than 6 common frames the loss is 1000.
- **D.** As defined in section 2, in cold wall-clock seconds.
- **Harm.** ΔATE (transferred minus local, nominal runs, evaluation window) > η, or a coverage drop greater than 5 points.
  - η for test, fixed in development by the sealed noise rule (`results/fase3/eta.json`): 0.20 m for KITTI (not doubled; development P90 of repeat |ΔATE| = 0.047 m) and 0.010 m for TUM (doubled from 0.005 m; P90 = 6.0 mm > η/2).
  - Undefined geometry (fewer than 6 common frames) counts as harm if coverage drops by more than 5 points; otherwise the unit's harm is undefined.
  - The relative criterion ΔATE/ATE_local > 10% is reported alongside.

## 6. Statistical methods

**P2.**
- Mean of D over the 22 test units.
- Bootstrap BCa over units: `scipy.stats.bootstrap`, method BCa, 10,000 resamples, `numpy.random.default_rng(20261206)`, scipy 1.17.0.
- Reported: the one-sided 95% lower bound, the two-sided 95% BCa interval, and the standardized effect (mean D − 0.10)/s_D.

**P1.**
- The count k of units that are authorized and harmful, over the m test units with a reference.
- Proportion k/m and the exact one-sided 95% Clopper–Pearson upper bound (1 if k = m).
- Reported alongside: the same bound over units with defined geometry, and the relative criterion.

**Sensitivity analyses** (preregistered, descriptive):
- **P2:**
  - aggregation by place group (mean D per group, then the same bootstrap);
  - D in numbers of replays;
  - leaving out one dataset at a time;
  - h ∈ {1, 3};
  - n = 4 (first four rows per arm, h = 1);
  - ε ∈ {0.01, 0.02, 0.05, 0.10}.
- **P1:** η × 0.5 and η × 1.5.

**Other reported analyses:**
- the Spearman correlation (units with defined geometry, at least 3);
- each rule's mean fraction of the full-panel seconds, and its mean and maximum ratio to the hindsight optimum in visible prices;
- decisions under free, physical and independent coupling, and γ*;
- wall-clock totals.

**Implementation.** `experiments/phase3_analysis.py` at the registered commit. It recomputes every panel from the stored atoms and aborts if a stored decision or saving does not reproduce.

**Multiplicity.** There is a single confirmatory test, P2. Everything else is descriptive or a sensitivity analysis and is not corrected.

## 7. Success criteria

- **P2 is supported** if, and only if, the one-sided 95% BCa lower bound of mean D over the 22 test units exceeds 0.10.
- **H0 is not rejected** otherwise, including when the bound cannot be computed (D7.1).
- **No other result is a success criterion.**
  - P1 has no threshold: it is reported with its bound whatever its value.
  - The development result (mean D 13.1%, lower bound 11.0%, 15 units) is not evidence for P2.
- All results are published, including negative ones.

## 8. Order of operations and blinding

Steps completed before registration:
1. Seal the protocol (`e467e46`).
2. Place check and lottery (`d18185b`).
3. Development: decisions committed, then development references downloaded, then η fixed and the closure commit made (`c81b963`).

Steps after registration, in this order:
1. **OSF registration** by the author, recorded in `docs/osf/registro.txt` and committed.
2. **Test search and panels**, with the decisions of all rules sealed in one commit, followed by nominal evaluation.
3. **Test references downloaded.** The download is checked against that commit, and the code refuses to run if any decision is uncommitted or modified.
4. **Analysis.**

No ORB-SLAM3 or Open3D replay of any test unit has been run, and no reference trajectory of a test unit has been extracted, written to disk or read. Two technical points are disclosed:
- KITTI ships the poses of 00–10 in one zip. To obtain the development references, that zip was fetched into memory and only the development members were extracted.
- Each TUM tgz also contains `groundtruth.txt`. The image loader streams the archive and skips that member without writing or parsing it.

## 9. Addendum D6 · Venue choice rule

Recorded in `7d76ac7`, before any test data. It concerns only where the paper is submitted and does not change any hypothesis, metric or criterion.

| P2 result in test | Primary venue | Alternative |
|---|---|---|
| H0 rejected | IEEE Transactions on Robotics (regular paper) | Autonomous Robots |
| H0 not rejected | Journal of Artificial Intelligence Research | Machine Learning (Springer) |

RA-L is excluded because of its page limit, and so are pure algorithms journals.

## 10. Addendum D7 · Pre-registration clarifications

Recorded in `73a2e5e`, before any test data. These clarifications do not change hypotheses, metrics, margins or success criteria. They state how the code at `c81b963` is run and read in cases the sealed text does not address.

1. **Undefined bound.** If the BCa lower bound cannot be computed (fewer than 3 units, all D equal, or a NaN from scipy), H0 is not rejected.
2. **Exclusions and failures.**
   - All 22 test units enter P2, including those that audit the control pair.
   - A unit is excluded from P2 only if its input data cannot be obtained or no longer meet the eligibility checked at the lottery. Any exclusion is reported with its cause, and no replacement units are added.
   - Failed replays are not exclusions: they follow the failure rule.
   - A unit whose test reference cannot be downloaded leaves P1 and is reported.
3. **Orchestration.** The same as in development:
   - two ORB-SLAM3 units run concurrently, and three Open3D units;
   - BLAS and OpenMP use one thread;
   - replays within a unit run sequentially;
   - the machine type is 4 vCPU Intel Xeon at 2.10 GHz, with Python 3.13 and the pinned requirements.
4. **Outputs and commands.**
   - ORB-SLAM3 writes to `results/fase4` and uses the development archives in `results/fase3`.
   - Open3D writes to `results/fase4/open3d`, with `--dev-out results/fase3/open3d`.
   - η for test is 0.20 m (KITTI) and 0.010 m (TUM) for ORB-SLAM3, and 0.005 m (TUM) for Open3D.
5. **Code.** Test runs use `c81b963` plus the registration gate `b1ec92c`.
   - The runner, the analysis, `prism/` and `pilot/` are identical to `c81b963`.
   - Later changes to `experiments/phase3_report.py` only format tables.
6. **Scope.** P1 and P2 are computed on ORB-SLAM3 only. Open3D is analysed the same way and reported separately as exploratory.
7. **Good rejections.** The rate of good transfers rejected is also reported over units with defined geometry.
8. **Conformal width.** The narrower conformal width of protocol §4 is exploratory and not preregistered in design. It never affects a decision, P1 or P2.
9. **Multiplicity.** There is a single confirmatory test, and no multiplicity correction is applied.
10. **Gate.** The OSF link is committed to `docs/osf/registro.txt` before test runs. The code enforces this.

## 11. Deviations and concretizations recorded before registration

All were recorded before any test data, and none changes a hypothesis, endpoint, margin or decision rule. Details are in `docs/decisiones.md`.

- **Deviation 1.** An uninitialized OpenCV mask inflated the inlier count of the place check. It was fixed before the lottery, and the defective output is preserved.
- **Deviation 2.** A fractional descriptive field (γ*) could not be serialized. Two development decisions were recomputed from their stored replays, with no new runs.
- **D4.** The exploratory Open3D backend was made concrete: frame-to-frame RGB-D odometry at half resolution, with a 3 × 2 grid mapped onto the same search and control pair.
- **D5.** The relative criterion of §5 and the P1 bound over defined geometry are reported alongside P1.

## 12. Limits

The study cannot establish:
- a harm rate in new places with the precision a safety claim needs, because P1 is descriptive;
- generalization to other backends, because the second backend is exploratory and covers TUM only;
- behaviour under dynamic scenes, lighting changes between days, or loop closures outside the measured windows.

The certificate guarantees a property of the stability proxy, not of the trajectory.
