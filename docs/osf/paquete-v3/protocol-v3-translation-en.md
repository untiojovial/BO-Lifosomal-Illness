# Protocol v3 · Phase 5: a prospective test of the geometric loss and the saturation guard

*English translation of `docs/protocolo-v3.md`. The sealed Spanish text (SHA-256 in `docs/osf/sello-v3.txt`) is authoritative; where the two differ, the Spanish text prevails.*

**Status: closed** (8 December 2026). The protocol is sealed by the commit that introduces it and by its SHA-256 fingerprint, recorded in `docs/osf/sello-v3.txt`. The sealed text is never modified. Deviations go to the appendix of deviations from protocol v3 in `docs/decisiones.md`, with date and reason. The design was fixed beforehand in decision D10 (commit `117a68c`).

The earlier protocols (`protocolo.md` and `protocolo-v2.md`) remain frozen, and so do their results.

**Registration schedule:**
1. **Internal sealing** (commit and fingerprint), before any reference of the new units is opened.
2. **External registration** on OSF of this document together with the development closure commit, **before any test step**. The author does it with their own account. The link is stored in `docs/osf/registro-v3.txt`. `experiments/phase5.py` refuses to run any test step unless that file is in a commit and this document matches its seal.

**Before sealing**, only the following was done, always without references:
- images and calibration were downloaded and extracted; the preparation of step 3 in Section 8 was under way;
- one nominal replay was run on V1_02_medium, a development unit; it tracked all 300 frames of the audit window;
- contention was measured with 2 and 4 simultaneous replays: 13.4 s per replay when run alone, and an average of 9.0 s and 7.1 s per replay, respectively.

The implementation is part of this protocol, including its constants:
- `experiments/phase5.py`: units, references, decisions, outcome, latency and the η rule;
- `experiments/phase5_analysis.py`: analysis;
- `prism/policy.py`: the cut rule, including its batched form.

Frames and replays reuse `experiments/phase3.py` (protocol v2), extended with the EuRoC stereo loader.

## 1. Question, hypotheses and variables

**Question.** The exact audit of protocol v2 uses a loss against the reference (D8) and a saturation guard applied online (D9). On new units, does it authorize harmful transfers rarely, while still authorizing harmless ones? Does it save cost compared with the full panel and with a random order?

**Population.** The 30 ordered pairs (candidate, incumbent) of the six pool configurations, in every test unit. The unit of analysis is the pair. Uncertainty is computed over clusters, one per sequence. EuRoC and TUM are analysed together.

**Primary hypotheses.** Each one is tested one-sided at level $\alpha=0.05/3$ (Bonferroni):

- **P1 · safety.** Let $\pi=P(\text{harmful on the audit window}\mid\text{authorized})$. Two conditions are required:
  - the bootstrap upper bound of $\pi$ at level $1-\alpha$ is below 0.10;
  - at least 50% of the harmless pairs on that window are authorized.

  The second condition prevents meeting the first by authorizing almost nothing. Exploratory reference from protocol v2 (D8, ORB-SLAM3): 0 harmful out of 11 authorizations, and 11 of 14 harmless comparisons authorized.
- **P2 · order.** For each pair, let $\Delta=\text{saving}_{\texttt{cuts}}-\overline{\text{saving}}_{\text{random}}$, where the second term is the mean over 512 random orders. $H_0:\mathbb E[\Delta]\le0$ is rejected if the lower bound at level $1-\alpha$ is above 0. Reference (D9): 7.0 points [3.4, 9.5].
- **P3 · saving.** $H_0:\mathbb E[\text{saving with guard}]\le0.10$ is rejected if the lower bound at level $1-\alpha$ is above 0.10. Reference (D8): 15.8%. The threshold is the one of protocol v2.

**Secondary endpoints, all descriptive:**
- P1 on the later window $[600,900)$;
- decisions and harm of the stability proxy of protocol v2, computed on the same replays;
- latency of three schedules with 4 workers: full panel, sequential cuts and batched cuts;
- agreement between the original decision and the three decisions on fresh replays of the latency pair;
- cost of the guard: firings, atoms bought, and authorizations withheld, harmful or harmless;
- causes of saturation;
- purchase rounds of sequential and batched cuts;
- Spearman correlation between the mean panel difference and ΔATE;
- all of the above, by dataset.

## 2. Data and units

**The unit is the sequence.** No image or reference is uploaded to the repository. The SHA-256 fingerprints of all prepared files go to `results/fase5/data-manifest.json.gz`.

| Dataset | Licence | Development | Test |
|---|---|---|---|
| EuRoC MAV, stereo (cam0 and cam1) | "In Copyright – Non-Commercial Use Permitted", doi:10.3929/ethz-b-000690084 | One sequence per place, drawn with `Random(f"20261209-{prefix}")`: MH_05_difficult, V1_02_medium, V2_01_easy | MH_01_easy, MH_02_easy, MH_03_medium, MH_04_difficult, V1_01_easy, V1_03_difficult, V2_02_medium, V2_03_difficult |
| TUM RGB-D, static sequences with a public reference not used in protocol v2 | CC BY 4.0 | freiburg1_floor (a development unit of protocol v2), only to check the TUM code path | fr1 360, desk2, rpy, xyz; fr2 pioneer_360; fr3 structure_notexture_far; fr2 coke, dishes, flowerbouquet, flowerbouquet_brownbackground, metallic_sphere, metallic_sphere2 |

**Why these units:**
- The first six TUM sequences are the static ones that protocol v2 excluded for having fewer than 900 frames. Here 600 frames are enough: the full audit window.
- The six freiburg2 sequences are the object-reconstruction ones: static, with a reference, and never used before.
- The following stay excluded, for the reasons of protocol v2:
  - dynamic sequences;
  - 360_kidnap;
  - nostructure_notexture;
  - fr1_desk and fr3 nostructure_texture_far, which have fewer than 600 frames.

**Frames:**
- **EuRoC.** Stereo frames are the cam0 images, in `data.csv` order, that have a cam1 image with the same timestamp. Of the $n$ stereo frames of a sequence, the folder holds $[\lfloor n/2\rfloor-450,\ \lfloor n/2\rfloor+450)$. The middle of the sequence is far from take-off and landing, and it is chosen without looking at the reference.
- **TUM.** The first 900 associated RGB-depth pairs, as in protocol v2.

**Windows**, counted from the start of the folder:
- **audit:** $[300,600)$;
- **later:** $[600,900)$, only where the folder has 900 frames.

**Exclusions.**
- A test unit is excluded if it has fewer than 600 frames.
- It is also excluded if its reference covers less than 90% of the frames of the audit window. A frame is covered if there is a reference pose within 5 ms (EuRoC) or 20 ms (TUM). Coverage is measured after registration and before any decision, and it is recorded in the reference receipt.
- The later window counts only with the same minimum coverage.
- Every exclusion is reported.

**Size.** Up to 20 test units, that is, 600 pairs. No units are added after results are seen.

## 3. Backend, configurations and replays

**Backend:** ORB-SLAM3 through pyorbslam3 0.1.3, on CPU, with the vocabulary of the pilot (SHA-256 `f8dd027f…`). Every replay starts a new process and a new map.
- **EuRoC:** stereo. Images are rectified with the published calibration (`sensor.yaml` of cam0 and cam1):
  - `cv2.stereoRectify` with zero disparity and $\alpha=0$, and maps with linear interpolation (OpenCV 5.1.0);
  - settings: those of the rectified camera, ThDepth 60 and 20 fps.
- **TUM:** RGB-D, as in protocol v2.

**Configurations:** the six of the pilot (900/1500/2100 features × initial FAST 12/28, minimum 7).

**Perturbations:** those of the pilot, applied to the grey image after rectification; depth is not perturbed.

**Replays per unit and configuration, on the audit window:**
- one nominal replay (seed −1), used only by the secondary proxy;
- 24 perturbed replays with seeds $5000+10r+k$, $r<8$, $k<3$.

A failing replay is repeated at most twice. If it still fails, its loss is 1000.

## 4. Loss, panel and decision

**Loss of an atom** (D8), in thousandths:
$$\ell=1000\,\bigl[0.7\min(1,\mathrm{ATE}/D)+0.3\,(1-q)\bigr],\qquad D=0.7\,\eta/0.03.$$
- $q$ is the fraction of frames with a pose.
- ATE is the position RMSE after aligning the estimated poses with the reference by a rigid transformation without scale, over the frames that have both a pose and a reference.
- In EuRoC, the reference is the optical centre of cam0, $T_{WS}\,T_{BS}^{-1}\,T_{BC_0}$.
- With fewer than 6 frames with a pose and a reference, $\ell=1000$.
- With this $D$, the margin of one atom (0.03) is worth $\eta$ of ATE below the cap.

**Panel of an ordered pair:** that of protocol v2.
- 8 rows per arm and 3 atoms per row.
- $h=2$ and $\varepsilon=90$ thousandths per row.
- Seeds are shared between arms.
- The first two atoms of each row are mandatory; the third has the interval $[0,1000]$ until it is bought.

**Certification:** $\max_\sigma\#\{r: X_r-Y_{\sigma(r)}>\varepsilon\}\le h$ over the unknown couplings $\sigma$ (`prism.max_harm`).

**Cut rule:** that of protocol v2. The price of a row is the mean CPU time of the mandatory atoms of its configuration in the unit.

**Online guard.** It is applied after a certification. An atom is at the cap if it has no ATE or if ATE $\ge D$. With $s$ capped atoms seen and $u$ pending in an arm:
- it fires if $s\ge12$ (half of the 24 atoms of the arm);
- it cannot fire if $s+u<12$;
- otherwise it buys pending atoms of that arm, cheapest first, until it decides.

**Authorized** = certified and the guard does not fire. The decision equals that of the full panel (tests in `tests/test_phase5.py` and `tests/test_prism.py`).

## 5. Tolerance η

- **TUM:** 0.010 m, the final value of protocol v2.
- **EuRoC:** calibrated in development, with the three development units and the outcome runs. Start at 0.010 m and double η, at most three times (maximum 0.080 m), while (a) or (b) holds:
  - (a) the 90th percentile of $|\mathrm{ATE}_r-\mathrm{ATE}_{r'}|$, over pairs of independent nominal runs of the same configuration on the audit window, exceeds $\eta/2$;
  - (b) more than 20% of the perturbed atoms with an ATE reach $D$.
- The resulting value is fixed in `experiments/phase5.py` (`ETA`) and in the development closure commit, before registration.
- EuRoC development decisions made before calibration are provisional (`results/fase5/dev/provisional`). They are then recomputed with the fixed η from the same replays.

## 6. Outcome

For each configuration, 5 independent nominal runs (seeds −2 to −6) are launched on each valid window:
- in test, all of them after the commit of the decisions of **all** units;
- in development, after the commit of the decisions of the unit.

The ATE of a configuration is the mean over its runs with an ATE, if at least 3 have one; its coverage is the mean of $q$.

An ordered pair is **harmful** on a window if any of the following holds:
- the candidate's coverage drops by more than 5 points relative to the incumbent's;
- the candidate's ATE exceeds the incumbent's by more than η;
- the candidate has no ATE and the incumbent has one.

It is **harmless** if it is not harmful and both have an ATE, or if only the incumbent lacks an ATE and coverage does not drop. If neither has an ATE and coverage does not drop, the outcome is **undetermined**: the pair is excluded from P1 and reported.

## 7. Cost, saving and latency

**Cost.**
- **Price of an atom:** the CPU time (user plus system) of its replay process. It does not depend on how many replays share the machine, so units can run in parallel.
- **Failed replays:** they cost the wall-clock seconds of their attempts.
- **Wall-clock seconds:** they are recorded as well and reported.

**Saving of a pair.** The fraction of the cost of the full panel (48 atoms) that corresponds to third atoms that were not bought. The version with the guard also subtracts the atoms the guard buys. The nominal replay does not count, because the loss does not use it.

**Comparator for P2:** the `order` rule with 512 random orders of the 16 rows (seeds $20261209+j$). Every order reaches the same decision; their savings are averaged.

**Latency (secondary).**
- In each unit, one ordered pair and the order of the three schedules come from `sha256("20261209-{dataset}-{unit}")`.
- That pair is audited again with each schedule, on fresh replays (same seeds, new execution) and 4 concurrent workers:
  - **full panel:** the 48 atoms;
  - **sequential cuts:** the 32 mandatory atoms in parallel, then one purchase per round;
  - **batched cuts:** up to 4 vertices of the optimistic certificate per round. The rule is exact because the stopping test does not change.
- The guard is included.
- The elapsed time of each schedule is measured with the machine dedicated to it (4 CPUs, Intel Xeon at 2.30 GHz).

## 8. Sealing order

1. D10 (done, commit `117a68c`).
2. Commit of this document and of its fingerprint in `docs/osf/sello-v3.txt`.
3. Preparation of the images of all units and the unit plan (`results/fase5/units.json`), in a commit.
4. Development:
   1. development references, with their receipt;
   2. decisions and their commit;
   3. outcome;
   4. calibration of the EuRoC η;
   5. decisions and outcome recomputed with the fixed η;
   6. latency;
   7. development analysis;
   8. closure commit, with η fixed in the code.
5. **Registration on OSF by the author** of this document and of the closure commit; commit of `docs/osf/registro-v3.txt`. Without this step the test is not run.
6. Test:
   1. test references, with a receipt of SHA-256 and coverage;
   2. decisions of all units and their commit;
   3. outcome;
   4. latency;
   5. commit.
7. Analysis under this protocol and publication of all results, including negative ones.

**Declared departure from rule 1 of AGENTS.md.** The loss needs the reference, so the reference is opened before deciding (step 6.1). The replays that decide cannot adapt to the outcome, because the outcome comes from independent runs made after the commit of all decisions (step 6.3). Before registration there is no test reference on disk:
- in EuRoC, the archive that contains images and reference is deleted after the images are extracted, and downloaded again in step 6.1;
- in TUM, `groundtruth.txt` is never extracted with the images.

## 9. Analysis

**Implementation:** `python -m experiments.phase5_analysis --phase test`.
- It refuses to analyse if decisions, outcomes or latencies of any eligible unit are missing, or if there are extra files.
- With `--partial` it marks the output as provisional.

**Intervals:** percentile bootstrap over clusters (the sequence), with 10,000 resamples and seed 20261209.
- The proportion of P1 is a ratio of sums over clusters. Resamples without any authorization are discarded and counted.
- P2 and P3 are means over all pairs.

**Descriptive sensitivities of P1:**
- η×0.5 and η×1.5;
- by dataset;
- on the later window;
- a conservative per-unit view: the number of units with at least one harmful authorization, with its 95% Clopper–Pearson bound.

With 20 clusters the percentile bootstrap can fall short, so the per-unit view is also reported.

**Dependence.** The 30 pairs of a unit share replays. No pair counts as independent in the intervals.

## 10. What this study cannot show

- A guarantee for a specific place. P1 is a rate over this population of sequences and pairs, not a per-place certificate.
- Generalization to other backends: only ORB-SLAM3 is used.
- That a decision carries over to another window of the same run. This is only described (later window).
- Dynamic scenes, lighting changes between days, or runs without a reference: the loss needs a reference on the audited window.
