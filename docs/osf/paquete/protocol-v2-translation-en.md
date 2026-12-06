# Protocol v2 · Phases 3 and 4 (English translation)

> **Translation notice.** This is an English translation of `docs/protocolo-v2.md`, prepared for the OSF registration. The authoritative text is the Spanish original, sealed in commit `e467e468b0e665e1969258dea51a6ae19c2c23bf`. Its SHA-256 is `1ffd95f3c65841bca0bfb2e23c9186350749215067702f715d1939d74cf1058f`, and it is byte-identical in the registered commit `c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8`. Where the two differ, the Spanish text governs. Links to repository files are given as paths.

**Status: closed** (6 December 2026). The protocol is sealed in two ways: by the commit that introduces it, published on GitHub, and by its SHA-256 fingerprint, recorded in `docs/osf/sello.txt`. The sealed text is not modified. Any deviation is recorded, with date and reason, in the deviations appendix of `docs/decisiones.md`.

The pilot protocol (`docs/protocolo.md`) remains frozen.

**Registration schedule:**
1. **Internal sealing** (commit and fingerprint), before any development data are obtained.
2. **External registration** of this same document on OSF, together with the development closure commit, **before any test run**. The author registers it with their own OSF account; the materials are in `docs/osf/`.

**Before sealing,** only software smoke tests without a reference trajectory were run:
- one nominal run on KITTI 00, window [0,300);
- one nominal and one perturbed run on TUM fr1_xyz, which is not eligible because it has 798 frames.

Images of the study's KITTI sequences were also downloaded, but never their reference trajectories.

Each decision carries its justification. The figures come from the internal committee's reports (`docs/decisiones.md`, D3) and from repository commands. The implementation is in two files: `experiments/phase3.py` handles the runs, and `experiments/phase3_study.py` fixes the units, search, panel and evaluation. Their constants are part of this protocol.

## 1. Question, hypotheses and variables

**Question.** When ORB-SLAM3 configurations are transferred between routes, how much cost does the certified audit save compared with the full panel, and how often does it authorize transfers that harm the geometry?

**P2 · confirmatory.** Relative saving of the `cuts` rule compared with the full panel. For each test unit:

$$D=\frac{\text{cost}_{\text{full panel}}-\text{cost}_{\texttt{cuts}}}{\text{cost}_{\text{full panel}}}.$$

Each cost is the sum of the cold wall-clock seconds, as measured, of the runs that the procedure uses (section 6).

- **Hypotheses:** $H_0:\ \mathbb E[D]\le0.10$ against $H_1:\ \mathbb E[D]>0.10$.
- **Test:** $H_0$ is rejected if the one-sided 95% BCa lower bound of the mean of $D$ exceeds 0.10. The bootstrap resamples units, with 10,000 resamples and seed 20261206.
- **Also reported:** the two-sided 95% BCa interval and the effect size $(\bar D-0.10)/s_D$.

*Why a threshold of 0.10.* A smaller saving does not compensate for the complexity of auditing. The statistician estimated $D\approx0.145$ with a standard deviation of 0.069 from the existing data.

**P1 · descriptive.** Joint rate of "authorizes and harms the geometry" over the test units with a reference trajectory, with its exact 95% Clopper–Pearson upper bound.

*Why it is descriptive.* To be confirmatory, the margin would have to be calibrated with at least 19 independent development places ($\beta=0.15$, $\alpha=0.05$; `python -m prism.calibration`). The datasets with a public reference and a verified licence do not provide them (section 2).

**Secondary outcomes, all descriptive:**
- authorization rate;
- harm rate conditional on authorizing;
- rate of good transfers rejected;
- Spearman rank correlation between the proxy difference and $\Delta$ATE;
- cost of `balance`, `rounds`, `cheapest` and the random order, compared with $C^*$ or $R^*$;
- decision under physical, independent and free coupling, and $\gamma^*$;
- wall-clock time.

## 2. Data and units

The **unit is the whole sequence**. Windows of one sequence are never split across partitions. No image or reference trajectory is uploaded to the repository.

| Dataset | Licence | Units | Assignment |
|---|---|---|---|
| KITTI odometry, stereo, with reference (00–10) | CC BY-NC-SA 3.0 | 00 is the archive source. Development: 01 and 08 (their reference was already opened in the pilot) and 07 (it shares a place with 00). Test candidates: 02, 05, 06, 09 and 10. Excluded: 03 (801 frames) and 04 (271) | Fixed, except for the place check |
| KITTI odometry without a public reference (11–21) | CC BY-NC-SA 3.0 | Those with at least 900 frames: 11, 12, 13, 15, 16, 18, 19 and 21. They count only for P2 | 2 to development and the rest to test |
| TUM RGB-D, static sequences with a public reference | CC BY 4.0 | Candidates: fr1 360, desk, desk2, floor, plant, room, rpy, teddy, xyz; fr2 360_hemisphere, desk, large_no_loop, large_with_loop, pioneer_360, pioneer_slam, pioneer_slam2, pioneer_slam3, rpy, xyz; fr3 cabinet, large_cabinet, long_office_household, nostructure_texture_far, nostructure_texture_near_withloop, structure_notexture_far, structure_notexture_near, structure_texture_far, structure_texture_near, teddy | Eligible: those with at least 900 associated RGB–depth pairs. Of the $m$ eligible, $\lfloor m/2\rfloor$ go to development and the rest to test |
| EuRoC MAV | Not verified | — | **Excluded**: data of unknown licence are not used |

**Why these exclusions:**
- KITTI 03 and 04 do not have 900 frames, which three disjoint windows of 300 require.
- In TUM, the following are excluded:
  - the validation sequences, because their reference is not public;
  - the dynamic sequences (sitting, walking, desk_with_person), because they break the static-scene assumption;
  - the object-reconstruction sequences and 360_kidnap;
  - nostructure_notexture, because it has no features to track.
- The place overlap between 00 and 07 is documented (Object Scan Context, arXiv:2206.03062).

**TUM association.** Each RGB image is paired with the depth image of nearest timestamp, within 20 ms, using each depth image only once, as in the benchmark's `associate.py`. Frames are numbered by their position in that association. Only the first 900 pairs are kept.

**Place check** (before the lottery, with images only, no reference):
1. **What is compared:** each KITTI sequence eligible for test (02, 05, 06, 09, 10 and the eligible ones among 11–21) against all other KITTI sequences of the study.
2. **Frames:** one in every 20 in $[0,900)$ of the left image. In 00, one in every 20 in $[0,300)$.
3. **Matching:** 1000 OpenCV ORB features, ratio test 0.8, and a fundamental matrix by RANSAC with 1 px and confidence 0.999.
4. **Criterion:** two sequences are the same place if some pair of frames reaches at least 150 inliers.
   - If an eligible sequence matches 00, 01, 07 or 08, it moves to development.
   - If two eligible sequences match each other, they form a single analysis group.

**Lottery.**
- **Seed:** the first 16 hexadecimal digits of the SHA-256 fingerprint of this sealed document, with `random.Random(int(seed,16))`.
- **KITTI 11–21:** the units still needed to have 2 in development are sampled, after discounting those the place check has already moved. Sampling is over the sorted list.
- **TUM:** the same generator shuffles the sorted list of eligible sequences.
- **Implementation:** `lottery` in `experiments/phase3_study.py`.

**Place groups for the sensitivity analysis:**
- in KITTI, the sequence, or the group resulting from the check;
- in TUM: fr1, fr2 pioneer, the rest of fr2, and fr3.

**Size.**
- **P2:** about 5 + 6 = 11 KITTI units plus the TUM test units. The target is ≥ 20, which gives a power of 0.87 according to the statistician. If there are fewer than 20, the power achieved is reported and no units are added after results are seen.
- **P1:** the test units with a reference (KITTI 00–10 and TUM).

## 3. Backend, configurations and search

- **Primary backend:** ORB-SLAM3 through pyorbslam3 0.1.3, on CPU. The vocabulary is the pilot's (SHA-256 `f8dd027f…`). Each run starts a new process and a new map. Images are converted to grey with PIL (ITU-R 601 luma) before entering ORB-SLAM3.
  - **KITTI:** stereo, with the pilot's calibration.
  - **TUM:** RGB-D, with the published calibration of the colour camera of each freiburg group (official page, https://cvg.cit.tum.de/data/datasets/rgbd-dataset/file_formats, accessed 6 December 2026). Depth is used with factor 5000; the data are already bias-corrected. The virtual baseline is 0.0773 m and ThDepth is 40.
- **Second backend (exploratory):** dense RGB-D odometry from Open3D (MIT licence), on TUM only. If it cannot be run within the budget, this is reported and it is not replaced by another one.
- **Configurations:** the six of the pilot (900/1500/2100 features × initial FAST threshold 12/28, minimum 7).
- **Windows:** of 300 frames, contiguous and disjoint. Search in $[0,300)$, audit in $[300,600)$, evaluation in $[600,900)$, counted from the start of the sequence.
- **Perturbations:** those of the pilot (gamma, gain and Gaussian noise on the grey image, fixed by the seed). Depth is not perturbed.
- **Archive:** for 00 and for each development unit, the six configurations are run on the search window (seed 73) and the loss of each is stored.
- **Search:** frozen AdaptiveTransfer (AxisForge3D at 80013bcb), starting at (1500, 12) with two EI queries without repetition, as in the pilot.
  - The local arm uses the empty archive.
  - The transferred arm uses the development archives of the same dataset, plus 00 in KITTI, never including the unit itself.
- **Primary comparison:** the two recommendations. If they coincide, the unit is recorded as a coincidence, but the fixed control (900, 28) against (2100, 12) is audited anyway, so that every unit contributes to P2. In the control, (900, 28) plays the role of the transferred configuration.

## 4. Loss, panel and intervals

- **Loss:** the pilot's, $0.7\min(1,\mathrm{RMSE}/d_0)+0.3(1-\text{coverage})$ in thousandths, against the nominal run of the same configuration. $d_0=0.5$ m in KITTI and $d_0=0.05$ m in TUM: the scale is adjusted to the typical magnitude of each dataset. Poses are stored rounded to $10^{-6}$ m before any computation.
- **Panel:** $n=8$ rows per arm, $K=3$ atoms and $h=\lfloor n\delta\rfloor=2$ with $\delta=0.25$. According to the statistician, $n=8$ lowers the probability of authorizing when the population harm is 0.75 from 34% to 10%, and $n=12$ hardly improves on it.
- **Seeds:** $5000+10i+k$, shared between arms, as in the pilot.
- **Mandatory runs:** the two nominal runs and the first two atoms of each row, 34 in total.
- **Interval of the pending atom:** $[0,1000]$, valid by construction because the loss is bounded. A narrower conformal width is studied only as an exploratory analysis, because with atoms grouped by unit there is not enough exchangeability.

## 5. Margin and tolerances

**Harm margin:** $\varepsilon=0.03$ per atom (90 in sum units).
- It is fixed with the previous development: the pilot comparisons, on development units 01 and 08, only separated harm from no harm with $\varepsilon\in[0.011,\,0.054]$.
- The fixed-sequence calibration (theory, §10) is run on development **descriptively**, because there are not enough units to certify.
- Preregistered sensitivity: $\varepsilon\in\{0.01,\,0.02,\,0.05,\,0.10\}$.

**Geometric tolerance $\eta$.** It is measured as the $\Delta$ATE between the transferred and the local configuration, both nominal, on the evaluation window. Each arm is aligned with the reference separately by a rigid transformation without scale, using only the frames that are valid in both arms and have a reference. In TUM, the reference is associated by timestamp within 20 ms.
- **KITTI: 0.20 m.** This is twice the accuracy of the KITTI reference and about 40 times the pilot's repeat noise. The pilot's rule was 0.10 m over 80 frames.
- **TUM: 0.005 m**, about 20% of ORB-SLAM2's typical ATE on TUM.
- **Harm criterion:** $\Delta\text{ATE}>\eta$ or a coverage drop greater than 5 points.

If, in development, the 90th percentile of $|\Delta\text{ATE}|$ between the local nominal run and its repetition exceeds $\eta/2$, the $\eta$ of that dataset is doubled before test. The relative criterion $\Delta\text{ATE}/\text{ATE}_{\rm local}>10\%$ is also reported.

## 6. Audit rules and budget

- **Primary rule:** `cuts`.
- **Comparators:** `balance`, `rounds`, `cheapest`, a random order fixed by seed 137, and the full panel.
- **Physical budget per unit:** the full panel (50 runs) is always run. Each rule is evaluated on those observations: it decides like the others and pays the seconds of the runs it would have bought.
- **Prices for the rules:** the price of revealing a row is the mean of the seconds of the mandatory runs of its configuration in that same panel, which is observable before buying. What is paid, and enters P2, is the measured seconds of the runs bought.
- **Cost of a rule:** the 34 mandatory runs plus those bought. The full panel costs all 50.
- **Total budget per unit:** about 66 runs, about 15 minutes per core.
  - search: ≤ 12;
  - panel: 50;
  - evaluation: 4, namely the nominal run and one repetition of each audited configuration, only on units with a reference;
  - development: 12 more for the archive.
- **Failures:** a run that fails is repeated at most 2 times. If it still fails, its loss is 1000.

## 7. Sealing order

1. Commit of this document and its fingerprint in `docs/osf/sello.txt`.
2. KITTI place check, TUM pair count and lottery of units, in one commit.
3. Development:
   1. archive, search and panel, with the decisions in one commit;
   2. evaluation and download of the development references;
   3. descriptive calibration and the noise check of $\eta$;
   4. report and development closure commit, which includes the analysis code.
4. **OSF registration by the author** of this document and of the closure commit. Without this step, the test is not run.
5. Test: search and panel, decisions of all rules sealed in one commit, and then nominal evaluation.
6. Download of the test references, checked against the commit of step 5.
7. Analysis of this protocol and publication of all results, including negative ones.

## 8. Analysis

- **P2:** mean of $D$, BCa interval and the one-sided test of section 1. **Sensitivities:**
  - aggregation by place group;
  - P2 measured in number of runs;
  - leaving out one dataset at a time;
  - $h\in\{1,3\}$ and $n=4$ (the first four rows of each arm).
- **P1:** count, proportion and Clopper–Pearson bound. Sensitivity with $\eta\times0.5$ and $\eta\times1.5$.
- **Dependence:** always reported per unit. No window counts as an independent unit.

## 9. What this study cannot prove

- A harm rate in new places with the precision a safety claim needs: P1 is descriptive.
- Generalization to other backends: the second backend is exploratory and covers TUM only.
- Dynamic scenes, lighting changes between days, or loop closures outside the measured windows.
