# OSF registration · field-by-field texts (English)

Template: **OSF Preregistration**, current form. Its sections are: Metadata, Overview (with "Foreknowledge of data or evidence"), Research Design, Sampling, Variables, Analysis Plan and Other. The field names below follow that form. Copy each block into the field of the same name; the text is plain text, ready to paste. Where a field is a choice, the recommended option is given verbatim.

Registered commit: `c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8`.

Before starting, upload these files to the project's OSF Storage. Several fields refer to them by name, and they can also be attached where the form offers an attachment:
- `PRISM-BO_protocol_v2.pdf`
- `BO-Lifosomal-Illness-c81b963.zip`
- `units.json`
- `data-split_en.md`
- `phase3_analysis.py`

---

## Metadata

### Title

```text
PRISM-BO: certified audits of configuration transfer for ORB-SLAM3 under unknown run coupling
```

### Description

```text
Confirmatory test of protocol v2 of PRISM-BO. A configuration of the visual SLAM system ORB-SLAM3 tuned on one route can harm accuracy when it is reused on another. PRISM audits such a transfer with paired panels of perturbed replays. It certifies that at most h of n transferred runs are worse than the local runs by more than a margin, under every admissible coupling between the two arms, whose pairing is unknown. The adaptive audit rule "cuts" buys only the optional replays that the certificate needs. On 22 held-out sequences of KITTI odometry and TUM RGB-D, we test whether "cuts" saves more than 10% of the replay time of the full panel (confirmatory). We also describe how often the audit authorizes transfers that harm the trajectory (descriptive). The protocol was sealed by commit and SHA-256 before any development data existed. This registration freezes commit c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8, which closes the development phase. No test run has been made.
```

### Contributors

```text
Eduardo Pérez González
```

### License

```text
GNU General Public License (GPL) 3.0
```

(The repository is GPL-3.0-or-later.)

### Subject

```text
Physical Sciences and Mathematics > Computer Sciences > Artificial Intelligence and Robotics
Physical Sciences and Mathematics > Statistics and Probability > Statistical Methodology
```

(If the picker also offers a "Robotics" subject under Engineering, it can be added.)

### Tags

```text
visual SLAM; ORB-SLAM3; configuration transfer; algorithm configuration; certification; unknown coupling; competitive analysis; BCa bootstrap; KITTI; TUM RGB-D
```

---

## Overview

### Research questions or hypotheses

```text
Question. When a configuration of ORB-SLAM3 tuned on one route is transferred to another, how much replay time does the certified audit save compared with running the full panel? And how often does it authorize a transfer that harms the trajectory?

P2 (confirmatory, directional). For each test unit, D = (cost of the full panel - cost of the rule "cuts") / cost of the full panel. Each cost is the sum of the cold wall-clock seconds, as measured, of the replays the procedure uses.
H0: E[D] <= 0.10.  H1: E[D] > 0.10.  One-sided test at alpha = 0.05.
Predicted effect, estimated before sealing: E[D] about 0.145, SD 0.069. A saving below 0.10 is not considered worth the complexity of auditing.

P1 (descriptive, no confirmatory claim). The joint rate of "authorizes and harms the geometry" over the test units with a reference trajectory, with its exact one-sided 95% Clopper-Pearson upper bound. It has no success threshold. A confirmatory version would need at least 19 independent development places (beta = 0.15, alpha = 0.05), and licence-verified public data do not provide them.

Secondary outcomes, all descriptive:
- authorization rate;
- harm rate given authorization;
- rate of good transfers rejected;
- Spearman correlation between the proxy difference and Delta ATE;
- cost of the rules "balance", "rounds", "cheapest" and a fixed random order relative to the hindsight optimum;
- decisions under physical, independent and free coupling, and the breaking coupling gamma*;
- wall-clock time.
```

### Foreknowledge of data or evidence

Recommended option:

```text
Authors' limited observation of the data could not influence their analysis decisions.
```

### Explanation of foreknowledge and managing unintended influences

```text
Why this level. The test data partly exist: the image sequences of the 22 test units and the public reference trajectories of 16 of them. The authors have accessed the images, so the levels "Data does not yet exist" and "Data exists but the authors have not observed it yet" do not apply. The observation was limited and came after every analysis decision had been sealed, so it could not influence those decisions.

What has been accessed or observed:
1. Images of the test sequences were downloaded. They were processed only by code, never inspected, for two purposes:
   - an image-only place-overlap check between KITTI sequences (ORB matching; maximum 57 inliers against a threshold of 150);
   - a count of associated RGB-D pairs in TUM.
   Both ran after the protocol was sealed (commit e467e46) and applied sealed rules mechanically: they decided eligibility and the development/test split (commit d18185b, results/fase3/place-check.json and units.json).
2. No ORB-SLAM3 or Open3D replay of any test unit has been run. No timing, loss, decision or trajectory of a test unit exists. Earlier phases and software smoke tests ran SLAM only on KITTI 00, on development units and on TUM freiburg1_xyz, which is not eligible.
3. No reference trajectory of any test unit has been extracted, written to disk or read. Two technical points are disclosed:
   a. KITTI distributes the poses of sequences 00-10 in a single zip archive. To obtain the development references (01, 07, 08), the loader fetched that archive into memory and extracted only the development members.
   b. TUM distributes each sequence as one tgz archive that also contains groundtruth.txt. When the images were fetched, the loader streamed each archive and skipped that member without writing or parsing it.
4. Other evidence known to the authors:
   - the development results on separate units (15 ORB-SLAM3 units: mean D = 0.131, one-sided 95% lower bound 0.110; reported in docs/resultados-fase3.md);
   - the pilot on KITTI 01 and 08;
   - published ORB-SLAM2/3 accuracy on these benchmarks, from which the sealed protocol set the initial geometric tolerance eta.
   Development served only to fix eta through a sealed noise rule. The test units are disjoint from the development units.

How unintended influences are managed:
- Every hypothesis, metric, threshold, test, seed and split was sealed by commit and SHA-256 before any development data existed. The analysis code is frozen at the registered commit.
- The code refuses to run any test unit until this registration is committed to the repository (docs/osf/registro.txt).
- Test references can only be downloaded after all test decisions are committed. The download command checks this, and a receipt stores the SHA-256 of every decision and reference.
- Clarifications written after development (addenda D6 and D7) were recorded before any test data existed and change no hypothesis, metric or criterion.
- All results will be published, including negative ones.
```

---

## Research Design

### Study type

Recommended option:

```text
Simulation study
```

(The option covers existing data used to assess the performance of a method in a controlled setting, which is what this study does. The data are real recorded sequences, not synthetic; the "Study design" field says so.)

### Intention for causal interpretation (optional)

Recommended option:

```text
Direct inference on causal relationship(s)
```

(P2 is a paired, within-unit contrast between two audit procedures evaluated on the same replays, so the effect of the procedure on cost is identified by design. P1 and the secondary outcomes are descriptive.)

### Blinding of experimental treatments

Recommended option:

```text
No blinding is involved.
```

### Additional blinding during research or analysis (optional)

```text
Procedural blinding to the outcome data. Reference (ground-truth) trajectories of the test units are downloaded only after the audit decisions of every test unit, under all rules, have been committed to the public git repository.
- The download command checks this and refuses to run if any decision is uncommitted or modified.
- The reference receipt stores the SHA-256 of every decision and every reference file.
- The test runs themselves cannot start until this OSF registration is committed to the repository (docs/osf/registro.txt). The code enforces this as well.
At the time of registration, no reference trajectory of a test unit has been extracted, written to disk or read.
```

### Study design

```text
Computational experiment on public benchmark sequences, with no human or animal subjects. The data are real recorded image sequences (KITTI odometry, TUM RGB-D) replayed through ORB-SLAM3; nothing is synthetic. The treatments (configurations) are chosen by a frozen optimizer, not assigned at random. The full protocol is in the project files: PRISM-BO_protocol_v2.pdf (sealed Spanish text, English translation, addenda).

Unit: a whole sequence, split into three 300-frame windows: search [0,300), audit [300,600), evaluation [600,900).

Within each test unit:
1. Search. A frozen Bayesian optimizer (AdaptiveTransfer, AxisForge3D at commit 80013bcb) recommends one of six ORB-SLAM3 configurations (900/1500/2100 features x initial FAST threshold 12/28). It runs twice: once with an empty archive (local arm), and once with the development archives of the same dataset, plus KITTI 00 for KITTI units, never including the unit itself (transferred arm). Each run starts at (1500, 12) and makes two expected-improvement queries without repetition. If both recommendations coincide, the fixed control pair (900, 28) vs (2100, 12) is audited instead, and the unit still counts.
2. Audit. Paired panel on the audit window: n = 8 rows per arm, K = 3 photometric perturbation atoms per row (gamma, gain, Gaussian noise; seeds 5000 + 10i + k shared by both arms), tolerance h = 2 (delta = 0.25), margin epsilon = 0.03 per atom (90 in summed thousandths). There are 34 mandatory replays (two nominal runs and the first two atoms of each row) and 16 optional replays. The full panel of 50 replays is always run. Each audit rule ("cuts" primary; "balance", "rounds", "cheapest", a random order with seed 137; full panel) is evaluated on the same observations and pays the measured seconds of the replays it would have bought. The price a rule sees for a row is the mean seconds of the mandatory replays of that configuration in the same panel.
3. Evaluation, on units with a reference. Nominal run and one repetition of each audited configuration on the evaluation window. ATE of each arm is computed against the reference after a rigid alignment without scale, on frames valid in both arms.

Backend: ORB-SLAM3 through pyorbslam3 0.1.3 on CPU, with a fresh process and map per replay.
- KITTI: stereo.
- TUM: RGB-D, depth factor 5000, virtual baseline 0.0773 m, ThDepth 40.
- Images are converted to grey with PIL before entering the system.
An exploratory second backend (Open3D 0.20 dense RGB-D odometry, TUM only) is run with the same design and reported separately.
```

### Randomization (optional)

```text
No treatment is randomized; configurations are chosen by the frozen optimizer. Randomness is fixed in advance as follows.
- Partition of units. KITTI 00-10 are assigned by fixed rules (00 is the source; 01, 07 and 08 are development; 02, 05, 06, 09 and 10 are test). KITTI 11-21 (2 development units) and the eligible TUM sequences (floor(m/2) to development) were drawn by lottery after an image-only place check. The lottery uses random.Random(int(s, 16)), where s is the first 16 hex digits of the protocol's SHA-256 (1ffd95f3c6584...). It samples over the sorted list for KITTI and shuffles the sorted list for TUM. The result is committed in results/fase3/units.json (commit d18185b) and is in the project files.
- Perturbation seeds: 5000 + 10i + k for row i and atom k, shared by both arms.
- Archive seed: 73.
- Random-order comparator: seed 137.
- Bootstrap seed: 20261206.
```

---

## Sampling

### Data collection procedures

```text
Data are generated by replaying public image sequences through ORB-SLAM3. There are no human subjects.

Datasets and licences:
- KITTI odometry, stereo (CC BY-NC-SA 3.0, academic use only).
- TUM RGB-D, static sequences with a public reference (CC BY 4.0).
- EuRoC MAV is excluded because its licence could not be verified.
Images and reference poses are never uploaded to the repository.

Eligibility:
- KITTI: at least 900 frames. 03 and 04 are excluded.
- TUM: static scenes with a public reference and at least 900 RGB-depth pairs associated within 20 ms, each depth used once. Validation sequences, dynamic sequences, object-reconstruction sequences, 360_kidnap and nostructure_notexture are excluded. 21 of 29 candidates are eligible.

Test units (fixed in results/fase3/units.json; readable list in data-split_en.md):
- KITTI with reference: 02, 05, 06, 09, 10.
- KITTI without public reference (P2 only): 11, 13, 15, 16, 18, 21.
- TUM: freiburg1_teddy, freiburg2_360_hemisphere, freiburg2_desk, freiburg2_large_with_loop, freiburg2_pioneer_slam3, freiburg2_rpy, freiburg2_xyz, freiburg3_cabinet, freiburg3_large_cabinet, freiburg3_long_office_household, freiburg3_structure_texture_far.

Measurement: each replay is a fresh process with a timeout of 900 s. Its cold wall-clock seconds (process start to end) and its estimated poses, rounded to 1e-6 m, are stored. The orchestration is the same as in development: two ORB-SLAM3 units at a time, BLAS/OpenMP limited to one thread, and replays within a unit run sequentially, on the same machine type (4 vCPU Intel Xeon 2.10 GHz, Python 3.13, pinned requirements).
```

### Sample size

```text
22 test units (whole sequences) for P2: 11 KITTI (02, 05, 06, 09, 10, 11, 13, 15, 16, 18, 21) and 11 TUM RGB-D.
16 of them have a public reference and form the P1 sample: 5 KITTI and 11 TUM.

Each unit requires about 66 replays: up to 12 for the search, 50 for the full panel and 4 for the evaluation. Each replay covers 300 frames.
The unit of analysis is the sequence. Windows and replays are never independent units.
```

### Sample size rationale (optional)

```text
P2: the protocol targets at least 20 units. The statistician's planning estimate (E[D] about 0.145, SD 0.069) gives a power of 0.87 at 20 units for the one-sided test at alpha = 0.05. The available sample is 22: all licence-verified eligible test sequences after the fixed split and the lottery, with no units added. The development phase (15 units, not part of the test) gave mean D = 0.131 with SD 0.049, so success is not assured.

Panel size n = 8, from a simulation of about 2,500 panels per design: the probability of authorizing at a population harm of 0.75 falls from 34% (n = 4) to 10% (n = 8), and to 3% with n = 12, at little extra saving.

P1 is descriptive because a confirmatory bound would need at least 19 independent development places.
```

### Starting and stopping rules

```text
Start: test data collection begins only after this registration is committed to the repository (docs/osf/registro.txt); the code refuses to run any test unit before that. There is no pilot phase within the test: development, on separate units, is closed in the registered commit.
Order: search and panels of all test units, then all test decisions committed, then nominal evaluation, then the download of test references, then the analysis.
Stop: the sample is fixed at the 22 test units listed in units.json. All of them are run once through the whole procedure. There are no interim analyses, no optional stopping and no units added or replaced after results are seen.
```

---

## Variables

### Manipulated variables

```text
- Configuration source: the transferred recommendation (archive of development units) versus the local recommendation (empty archive), or the fixed control pair (900, 28) versus (2100, 12) when the two coincide.
- Configuration: number of ORB features (900, 1500, 2100) x initial FAST threshold (12, 28), with a minimum FAST threshold of 7.
- Photometric perturbation: the atom seed 5000 + 10i + k, which sets gamma, gain and Gaussian noise on the grey image. Depth is not perturbed.
- Audit rule: "cuts" (primary), "balance", "rounds", "cheapest", a fixed random order (seed 137), and the full panel.
```

### Measured variables

```text
Per replay:
- cold wall-clock seconds of every attempt (they enter the costs as stated under Missing data);
- estimated poses and tracking validity per frame;
- the proxy loss 0.7*min(1, RMSE/d0) + 0.3*(1 - coverage), in thousandths, against the nominal replay of the same configuration, with d0 = 0.5 m (KITTI) and 0.05 m (TUM), and 1000 when fewer than 6 frames are common.

Per unit and rule: the decision (authorize/refute), the replays bought and the seconds paid.

Per unit with a reference, on the evaluation window:
- the ATE of each arm after rigid alignment without scale on common valid frames (TUM references associated within 20 ms);
- Delta ATE (transferred minus local);
- the coverage drop;
- the repeat Delta ATE of the local configuration.
```

### Indices

```text
- D (P2): (full-panel seconds - "cuts" seconds) / full-panel seconds, per unit. Cost of a rule = the 34 mandatory replays plus the replays it buys; the full panel = all 50.
- Harm (P1): Delta ATE > eta or a coverage drop greater than 0.05.
  eta for test was fixed in development by the sealed noise rule (double eta if the development 90th percentile of the repeat |Delta ATE| exceeds eta/2): 0.20 m for KITTI (P90 = 0.047 m, not doubled) and 0.010 m for TUM (sealed 0.005 m, P90 = 0.0060 m, doubled).
  If geometry is undefined (fewer than 6 common frames), the unit counts as harmful if coverage drops by more than 0.05, and is undefined otherwise.
- Authorize-and-harm: the panel authorizes the transfer and the transfer is harmful.
- Relative criterion, reported alongside: Delta ATE / ATE_local > 0.10.
```

---

## Analysis Plan

### Statistical models

```text
P2: mean of D over the 22 test units. Bias-corrected and accelerated (BCa) bootstrap over units: scipy.stats.bootstrap (scipy 1.17.0), method "BCa", 10,000 resamples, random_state numpy.random.default_rng(20261206). Reported: the one-sided 95% lower bound (alternative "greater"), the two-sided 95% BCa interval and the standardized effect (mean(D) - 0.10) / SD(D).

P1: count k of authorized-and-harmful units over the m test units with a reference. Reported: the proportion k/m and the exact one-sided 95% Clopper-Pearson upper bound, the 0.95 quantile of Beta(k+1, m-k), which is 1 if k = m. Also reported: the same bound over units with defined geometry, and the relative criterion with its bound.

Secondary: authorization rate, harm rate given authorization, rate of good transfers rejected (all units with a reference, and those with defined geometry), and the Spearman rank correlation between the proxy difference and Delta ATE (units with defined geometry, if at least 3).

Implementation: experiments/phase3_analysis.py at commit c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8 (also in the project files). It recomputes every panel from the stored atoms and aborts if a stored decision or saving does not reproduce.
Command: python -m experiments.phase3_analysis results/fase4 --phase test --dev results/fase3
```

### Transformations

```text
- Losses are in thousandths and bounded in [0, 1000].
- D is a ratio of seconds within a unit, so the speed of the machine cancels to first order.
- For the place-group sensitivity analysis, D is averaged within each place group before bootstrapping. In KITTI each sequence is its own group (the place check found no overlaps). In TUM the groups are fr1, fr2_pioneer, the rest of fr2, and fr3.
- No other transformation, centring or recoding.
```

### Inference criteria

```text
P2 is the only confirmatory test: one-sided, alpha = 0.05.
- H0 is rejected if, and only if, the one-sided 95% BCa lower bound of mean D over the 22 test units exceeds 0.10.
- If the bound cannot be computed (fewer than 3 units, all D equal, or a NaN from scipy), H0 is not rejected.
- No other result is a success criterion.
P1, the secondary outcomes and the sensitivity analyses are descriptive and carry no inferential claim, so there is no multiplicity correction. The development result is not evidence for P2.
```

### Data inclusion and exclusion

```text
Inclusion: the 22 test units of results/fase3/units.json. They are the eligible sequences (KITTI with at least 900 frames; TUM static sequences with a public reference and at least 900 associated RGB-D pairs) assigned to test by the fixed rules and the lottery. All of them enter P2, including units where both searches coincide (they audit the fixed control pair). The 16 with a public reference enter P1.
Exclusion:
- No outlier exclusion: every replay of every test unit enters the analysis.
- A unit is excluded from P2 only if its input data cannot be obtained or no longer meet the eligibility checked before the lottery. Any exclusion is reported with its cause, and no unit is replaced.
- A unit whose reference cannot be downloaded leaves P1 only, and this is reported.
```

### Missing data

```text
Failed replays (crash, error or timeout at 900 s) are rerun at most twice.
- If all three attempts fail, the replay's loss is 1000 and its seconds are the sum of the failed attempts.
- If a retry succeeds, the replay counts with the seconds of the successful attempt.

Geometry with fewer than 6 common frames is undefined.
- Such a unit counts as harmful if coverage drops by more than 5 points.
- Otherwise its harm is undefined. It stays in the P1 denominator (units with a reference, as in the protocol), and the bound over units with defined geometry is reported alongside.
```

### Other planned analysis (optional)

```text
Preregistered sensitivity analyses, all descriptive:
- P2 aggregated by place group;
- P2 in numbers of replays instead of seconds;
- leaving out one dataset at a time;
- h in {1, 3};
- n = 4 (first four rows per arm, h = 1);
- epsilon in {0.01, 0.02, 0.05, 0.10} per atom;
- P1 with eta x 0.5 and eta x 1.5.

Other reported analyses:
- each rule's mean fraction of the full-panel seconds, and its mean and maximum ratio to the hindsight optimum;
- decisions under free, physical and independent coupling, and gamma*;
- wall-clock totals.

Exploratory:
- the second backend, Open3D 0.20 dense RGB-D odometry on the 11 TUM test units, with the same design and eta = 0.005 m, reported separately;
- a narrower conformal width for the pending atom, never used for any decision.
```

---

## Other

### Context and additional information

```text
Repository: https://github.com/untiojovial/BO-Lifosomal-Illness (public, GPL-3.0-or-later). A git archive of the registered commit is in the project files (BO-Lifosomal-Illness-c81b963.zip).

Commits:
- Registered commit, development closure: c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8 (2026-12-06T05:45:18Z).
- Protocol sealing: e467e468b0e665e1969258dea51a6ae19c2c23bf. Protocol docs/protocolo-v2.md, in Spanish and authoritative, SHA-256 1ffd95f3c65841bca0bfb2e23c9186350749215067702f715d1939d74cf1058f, identical at both commits.
- Place check and lottery: d18185bd3629296ad3bb08840fad160b90c82396.

Addenda recorded after c81b963 and before any test data. Neither changes a hypothesis, metric, margin or success criterion.
- D6 (7d76ac7eb372c350c82f76c69d75b3a0bc81ea07), venue rule fixed before test. If H0 is rejected: IEEE Transactions on Robotics, with Autonomous Robots as the alternative. If not: Journal of Artificial Intelligence Research, with Machine Learning (Springer) as the alternative.
- D7 (73a2e5e695d914fac12cd14294e1d9026faabb05), clarifications of how the code at c81b963 is run and read:
  - an undefined bound does not reject H0;
  - the exclusion and failure rules above;
  - the same orchestration as development;
  - the output folders;
  - code = c81b963 plus the registration gate b1ec92c3d78f7217ca5a9fce66d4c94ffa36a20d;
  - P1 and P2 on ORB-SLAM3 only;
  - good rejections reported also over defined geometry;
  - the conformal width is exploratory;
  - a single confirmatory test.

Deviations recorded before registration (docs/decisiones.md):
- the place check counted an uninitialized OpenCV mask, fixed before the lottery;
- a fractional descriptive field could not be serialized, and two development decisions were recomputed from stored replays with no new runs.
Concretizations recorded before registration:
- D4: the exploratory Open3D backend;
- D5: the relative criterion and the P1 bound over defined geometry, reported alongside.

Development (not confirmatory, docs/resultados-fase3.md):
- 15 ORB-SLAM3 units: mean D = 0.131, one-sided 95% lower bound 0.110;
- 0 of 13 units authorized and harmed, Clopper-Pearson bound 0.206.
The margin over 0.10 disappears under several preregistered sensitivities.

Related work: a sealed pilot on KITTI (docs/protocolo.md, frozen) preceded this study. Its references for 01 and 08 were opened, so those sequences are development units here.

Disclosure: the code, analyses and documents were developed with the assistance of an AI coding assistant (Claude, Anthropic) under the author's direction. The full history is public in the repository.
```
