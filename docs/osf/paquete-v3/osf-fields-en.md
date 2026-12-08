# OSF registration of protocol v3 · field-by-field texts (English)

Template: **OSF Preregistration**, in the same OSF project as protocol v2 (https://osf.io/49v8u). Copy each block into the field of the same name; the text is plain text, ready to paste. Where a field is a choice, the recommended option is given verbatim.

Registered commit (development closure): `{{CLOSURE}}`. Commit hashes, the protocol fingerprint and eta for EuRoC in this text are filled in by `build.sh` from the closure commit.

Before starting, upload these files to the project's OSF Storage:
- `PRISM-BO_protocol_v3.pdf`
- `BO-Lifosomal-Illness-{{CLOSURE_SHORT}}.zip`
- `units.json`
- `phase5.py` and `phase5_analysis.py`

---

## Metadata

### Title

```text
PRISM-BO protocol v3: a prospective test of exact replay audits with a reference-based loss and an online saturation guard (ORB-SLAM3, EuRoC MAV and TUM RGB-D)
```

### Description

```text
Prospective test, on new data, of an audit rule for transferring ORB-SLAM3 configurations. The rule certifies, with paired panels of perturbed replays and under every admissible coupling between the two arms (the pairing of runs is unknown), that a candidate configuration is not worse than the incumbent by more than a margin in more than h of n rows. Its adaptive "cuts" rule buys only the optional replays the certificate needs, and reaches the same decision as the full panel. Protocol v2 (registered at https://osf.io/49v8u) found that its stability loss did not track trajectory error. An exploratory reanalysis then proposed a loss against the reference trajectory and an online guard against saturation. Protocol v3 freezes both and tests them on units never used before: 8 EuRoC MAV stereo sequences and 12 TUM RGB-D sequences, with all 30 ordered pairs of six configurations audited per unit. Primary hypotheses: the rate of harmful transfers among authorized ones is below 10% while at least half of the harmless ones are authorized (P1), the cut rule saves more than a random order (P2), and it saves more than 10% of the cost of the full panel (P3). The protocol was sealed by commit and SHA-256 before any reference of the new units was opened. This registration freezes commit {{CLOSURE}}, which closes the development phase. No test step has been run.
```

### Contributors

```text
Eduardo Pérez González
```

### License

```text
GNU General Public License (GPL) 3.0
```

### Subject

```text
Physical Sciences and Mathematics > Computer Sciences > Artificial Intelligence and Robotics
Physical Sciences and Mathematics > Statistics and Probability > Statistical Methodology
```

### Tags

```text
visual SLAM; ORB-SLAM3; configuration transfer; certification; unknown coupling; replay audit; saturation; EuRoC MAV; TUM RGB-D; cluster bootstrap
```

---

## Overview

### Research questions or hypotheses

```text
Question. The exact audit of protocol v2, with a loss against the reference trajectory and an online saturation guard, is applied to new units. Does it rarely authorize harmful transfers while still authorizing harmless ones? Does it save cost compared with the full panel and with a random order?

Population: the 30 ordered pairs (candidate, incumbent) of six ORB-SLAM3 configurations in each test unit. Unit of analysis: the pair. Uncertainty: clusters, one per sequence. EuRoC and TUM are pooled. Each primary test is one-sided at alpha = 0.05/3 (Bonferroni).

P1 (safety). Let pi = P(harmful on the audit window | authorized). Success requires both:
- the cluster-bootstrap upper bound of pi at level 1 - alpha is below 0.10;
- at least 50% of the harmless pairs on that window are authorized.

P2 (order). Per pair, Delta = saving of "cuts" - mean saving of 512 random orders. H0: E[Delta] <= 0 is rejected if the lower bound at level 1 - alpha is above 0.

P3 (saving). H0: E[saving of "cuts" including the guard] <= 0.10 is rejected if the lower bound at level 1 - alpha is above 0.10.

Exploratory reference values from protocol v2 data (not evidence for this study):
- P1: 0 harmful of 11 authorizations, and 11 of 14 harmless comparisons authorized;
- P2: 7.0 points [3.4, 9.5];
- P3: 15.8%.

Secondary outcomes, all descriptive:
- P1 on the later window [600, 900);
- decisions and harm of the stability proxy of protocol v2 on the same replays;
- latency of full panel, sequential cuts and batched cuts with 4 workers;
- agreement of decisions on fresh replays;
- cost of the guard and causes of saturation;
- purchase rounds;
- Spearman correlation between the panel difference and Delta ATE;
- all of the above by dataset.
```

### Foreknowledge of data or evidence

Recommended option:

```text
Authors' limited observation of the data could not influence their analysis decisions.
```

### Explanation of foreknowledge and managing unintended influences

```text
What exists and what has been observed:
1. Images of all units were downloaded and extracted by code, never inspected. For EuRoC, the archive that holds images and reference was deleted after the images were extracted. For TUM, groundtruth.txt was skipped when the archive was streamed and was never written.
2. No reference trajectory of any test unit has been downloaded, extracted or read. No ORB-SLAM3 replay of any test unit has been run.
3. Development used separate units (EuRoC MH_05_difficult, V1_02_medium and V2_01_easy, and TUM freiburg1_floor). Its references were opened after the protocol was sealed. Development served to fix eta for EuRoC through the sealed doubling rule ({{ETA_EUROC}} m) and to check the code. Its results, negative ones included, are in the attached development report (Spanish) and analysis.json. In summary:
   - eta reached the cap of the rule, because the 90th percentile of run-to-run ATE noise (0.055 m) stayed above eta/2; V1_02_medium alone drives that noise;
   - 1 harmful authorization among 108 on the audit window (V1_02_medium);
   - 15 harmful authorizations on the later window, all on freiburg1_floor, where three configurations lose coverage on that window (0.30, 0.44 and 0.90);
   - with 4 workers, sequential cuts were slower than the full panel in 3 of 4 units, and batched cuts faster in all 4.
   None of this changed any hypothesis, rule, metric or threshold.
4. Evidence known to the authors: the results of protocols v1 and v2 (pilot on KITTI; confirmatory study on KITTI and TUM; exploratory reanalyses D8 and D9). These motivated the study, and their numbers are quoted as reference values only.

How unintended influences are managed:
- The design was fixed in decision D10 (commit 117a68c) and the protocol sealed by commit and SHA-256 (commit 19f4b49), before any reference of the new units was opened.
- The code refuses to run any test step until this registration is committed to the repository (docs/osf/registro-v3.txt), and while the protocol differs from its seal.
- Order in test: references (with a receipt of SHA-256 and coverage) -> decisions of all units, committed -> independent outcome runs -> latency. The loss needs the reference before deciding, which is a declared departure from the repository's rule of opening references only after decisions. The outcome comes from new independent runs made after all decisions are committed, so the decisions cannot adapt to it.
- All results will be published, including negative ones.
```

---

## Research Design

### Study type

Recommended option:

```text
Simulation study
```

(The data are real recorded sequences replayed through a SLAM system; nothing is synthetic.)

### Intention for causal interpretation (optional)

```text
Direct inference on causal relationship(s)
```

(P2 and P3 are paired, within-pair contrasts between audit procedures evaluated on the same replays. P1 is a rate.)

### Blinding of experimental treatments

```text
No blinding is involved.
```

### Additional blinding during research or analysis (optional)

```text
Procedural blinding to the outcome: the harm of each pair is measured on five new nominal runs per configuration, launched only after the decisions of all test units are committed to the public repository. The code enforces this order.
```

### Study design

```text
Computational experiment on public benchmark sequences, no human or animal subjects. Full protocol: PRISM-BO_protocol_v3.pdf (sealed Spanish text and English translation).

Unit: a sequence. Windows of 300 frames: audit [300, 600) and later [600, 900). EuRoC folders hold the middle 900 stereo frames of each sequence; TUM folders the first 900 associated RGB-D pairs.

In each test unit:
1. Replays. For each of six ORB-SLAM3 configurations (900/1500/2100 features x initial FAST threshold 12/28):
   - one nominal replay on the audit window, used only by the secondary proxy;
   - 24 perturbed replays with photometric perturbation seeds 5000 + 10r + k (r < 8, k < 3), shared by both arms of every pair.
   EuRoC runs as stereo on rectified images; TUM as RGB-D.
2. Loss of a replay: 1000 * [0.7 min(1, ATE/D) + 0.3 (1 - q)], with D = 0.7 eta / 0.03. q is the fraction of frames with a pose, ATE is the position RMSE after rigid alignment without scale, and the loss is 1000 if fewer than 6 frames have both a pose and a reference.
3. Panel of each of the 30 ordered pairs: 8 rows per arm, 3 atoms per row, h = 2, margin 90 thousandths per row. The first two atoms of each row are mandatory; the third has the interval [0, 1000] until bought.
4. Decision: certified if, under every coupling of the rows, at most h rows of the candidate exceed the incumbent by more than the margin. The "cuts" rule buys optional atoms until the certificate is decided, and reaches the same decision as the full panel. Online guard: an atom is capped if it has no ATE or ATE >= D. The guard fires when 12 of the 24 atoms of an arm are capped, buying pending atoms only when the visible ones do not decide. Authorized = certified and the guard does not fire.
5. Outcome: 5 independent nominal runs per configuration and window, after all decisions are committed. Harmful pair: the candidate's coverage drops by more than 5 points, or its mean ATE exceeds the incumbent's by more than eta, or it has no ATE where the incumbent has one.
6. Latency (secondary): one pair per unit, fixed by a hash, is audited again on fresh replays with 4 workers under three schedules (full panel, sequential cuts, cuts in batches of 4), and the elapsed time is measured.

Cost: the CPU time of each replay process. Backend: ORB-SLAM3 through pyorbslam3 0.1.3, on CPU, with a fresh process and map per replay.
```

### Randomization (optional)

```text
No treatment is randomized: every ordered pair of configurations is audited. Fixed randomness:
- EuRoC development split: one sequence per place with random.Random("20261209-" + prefix);
- perturbation seeds 5000 + 10r + k;
- random-order comparator: seeds 20261209 + j, j < 512;
- latency pair and order of schedules: SHA-256 of "20261209-{dataset}-{unit}";
- bootstrap seed 20261209.
```

---

## Sampling

### Data collection procedures

```text
Datasets and licences:
- EuRoC MAV (ETH Zurich Research Collection, doi:10.3929/ethz-b-000690084, "In Copyright - Non-Commercial Use Permitted"), stereo cam0/cam1;
- TUM RGB-D (CC BY 4.0).
Images and references are never uploaded to the repository; SHA-256 of every prepared file is in results/fase5/data-manifest.json.gz.

Test units:
- EuRoC: MH_01_easy, MH_02_easy, MH_03_medium, MH_04_difficult, V1_01_easy, V1_03_difficult, V2_02_medium, V2_03_difficult.
- TUM: the static sequences with a public reference not used in protocol v2, with at least 600 associated frames:
  - freiburg1_360, freiburg1_desk2, freiburg1_rpy, freiburg1_xyz;
  - freiburg2_pioneer_360, freiburg3_structure_notexture_far;
  - freiburg2_coke, freiburg2_dishes, freiburg2_flowerbouquet, freiburg2_flowerbouquet_brownbackground, freiburg2_metallic_sphere, freiburg2_metallic_sphere2.
  Exclusions and counts are recorded in results/fase5/units.json.

Each replay is a fresh process with a timeout of 900 s; its CPU time, wall-clock time and estimated poses (rounded to 1e-6 m) are stored. Machine: 4 vCPU Intel Xeon at 2.30 GHz, Python 3.13, pinned requirements.
```

### Sample size

```text
Up to 20 test units (8 EuRoC, 12 TUM), 30 ordered pairs each: up to 600 pairs.
Per unit: 150 decision replays, 30 or 60 outcome runs, and up to 144 latency replays.
```

### Sample size rationale (optional)

```text
The sample is every licence-verified sequence that meets the eligibility rules and was not used before; no units are added. With about 600 pairs in 20 clusters, the bootstrap bounds are expected to be informative if the harm rate among authorized pairs is a few percent. Success is not assured.
```

### Starting and stopping rules

```text
Start: no test step runs before this registration is committed to the repository (docs/osf/registro-v3.txt); the code refuses otherwise.
Order: references -> decisions of all units, committed -> outcome runs -> latency -> analysis.
Stop: the sample is fixed by results/fase5/units.json and the coverage rule. There are no interim analyses and no optional stopping, and no unit is added or replaced.
```

---

## Variables

### Manipulated variables

```text
- Ordered pair of configurations (candidate, incumbent): all 30 ordered pairs of six configurations (900/1500/2100 ORB features x initial FAST threshold 12/28, minimum 7).
- Photometric perturbation seed 5000 + 10r + k (gamma, gain and Gaussian noise on the grey image; depth not perturbed).
- Audit procedure: sequential "cuts" (primary), batched cuts, full panel, and 512 random orders.
```

### Measured variables

```text
Per replay: CPU seconds, wall-clock seconds, poses and tracking validity per frame; ATE against the reference, coverage q, loss and cause (ok, cap, failed, few poses, no reference).
Per pair: certification, guard firing and atoms bought, authorization, atoms bought by each procedure and their cost, rounds.
Per configuration and window: the five outcome runs, their mean ATE and mean coverage.
Per latency unit: elapsed time of each schedule and its decision.
```

### Indices

```text
- Saving of a pair: (cost of the third atoms not bought) / (cost of the 48 atoms of the panel); with the guard, the atoms it buys are subtracted as well.
- Harm: candidate's coverage drops by more than 0.05, or mean ATE exceeds the incumbent's by more than eta, or candidate has no ATE (fewer than 3 runs with one) and the incumbent has one. Undetermined if neither has an ATE and coverage does not drop.
- eta: 0.010 m for TUM (protocol v2); {{ETA_EUROC}} m for EuRoC, from the sealed development rule.
```

---

## Analysis Plan

### Statistical models

```text
Percentile bootstrap over clusters (sequences), 10,000 resamples, numpy.random.default_rng(20261209).
- P1: the ratio (harmful authorized pairs) / (authorized pairs with determined harm), as sums over the resampled clusters. The upper bound is the 1 - 0.05/3 quantile. Resamples without any authorization are dropped and counted. The share of harmless pairs that are authorized is reported as a point value.
- P2 and P3: means over all pairs (sums over clusters divided by the number of pairs); the lower bound is the 0.05/3 quantile.
Implementation: experiments/phase5_analysis.py at the registered commit. Command: python -m experiments.phase5_analysis --phase test
```

### Transformations

```text
Losses are in thousandths in [0, 1000]. Savings are ratios of CPU seconds within a pair. No other transformation.
```

### Inference criteria

```text
Three one-sided tests at alpha = 0.05/3 each (Bonferroni over P1, P2, P3):
- P1 succeeds if the upper bound is below 0.10 and at least 50% of harmless pairs are authorized;
- P2 succeeds if the lower bound is above 0;
- P3 succeeds if the lower bound is above 0.10.
Each is reported separately; there is no composite criterion.
```

### Data inclusion and exclusion

```text
Inclusion: the test units of results/fase5/units.json whose reference covers at least 90% of the frames of the audit window, measured from timestamps before any decision. The later window counts only with the same coverage.
Exclusion: no outlier exclusion. Every replay and every pair of an included unit enters the analysis. Every exclusion is reported with its cause.
```

### Missing data

```text
A failing replay is rerun at most twice; if it still fails, its loss is 1000 and its cost is the wall-clock seconds of its attempts. Pairs with undetermined harm are excluded from P1 and reported.
```

### Other planned analysis (optional)

```text
Descriptive sensitivities of P1:
- eta x 0.5 and eta x 1.5;
- by dataset;
- on the later window;
- a per-unit view: units with at least one harmful authorization, with a 95% Clopper-Pearson bound. This is reported because a percentile bootstrap with 20 clusters can undercover.
Secondary outcomes as listed under the hypotheses.
```

---

## Other

### Context and additional information

```text
Repository: https://github.com/untiojovial/BO-Lifosomal-Illness (GPL-3.0-or-later).
Commits:
- design D10: 117a68c;
- protocol sealing: 19f4b49, docs/protocolo-v3.md SHA-256 {{PROTOCOL_SHA}};
- development closure (registered): {{CLOSURE}}.
Earlier registration of this project: protocol v2, https://osf.io/49v8u. Its results and the exploratory reanalyses D8 and D9 motivate this study and are not evidence for it.
Disclosure: the code, analyses and documents were developed with the assistance of an AI coding assistant (Claude, Anthropic) under the author's direction. The full history is public in the repository.
```
