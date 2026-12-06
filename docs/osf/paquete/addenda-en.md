# Addenda D6 and D7 (English translation)

Both addenda were written after the registered commit `c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8` and before any test data existed. They are recorded in `docs/decisiones.md`, whose Spanish text governs. Neither changes a hypothesis, metric, margin or success criterion.

## D6 · Target journal (provisional, 6 December 2026)

Commit `7d76ac7eb372c350c82f76c69d75b3a0bc81ea07` (2026-12-06T05:58:49Z).

**What the article contributes:**

1. An exact procedure to certify or refute a transfer under unknown coupling: the minimum cut and the minimum-cost matching.
2. Its competitive analysis, with tight bounds, which specializes known witness-set techniques.
3. A preregistered study on visual SLAM, with negative results.

The practical contribution in development is moderate: a saving of 13% with a narrow margin, and a certificate that protects the proxy, not the trajectory.

**Decision.** The venue is chosen after the test, with a criterion fixed now, before any test data are seen:

| P2 result in test | Primary venue | Alternative | Reason |
|---|---|---|---|
| H0 is rejected | IEEE Transactions on Robotics (regular paper) | Autonomous Robots | The tool delivers what it promises on a real system; the theory fits in the appendix |
| H0 is not rejected | Journal of Artificial Intelligence Research | Machine Learning (Springer) | The weight shifts to the theory and to a preregistered negative result on algorithm configuration, a line that JAIR already publishes (ParamILS) |

**Ruled out:**
- **RA-L.** Its 6 + 2 pages would force the proofs out of the text.
- **Pure algorithms journals.** The theoretical part specializes known techniques and is not enough on its own.

**Left to the author.** Check the current quartile in JCR or SJR (it cannot be consulted from this environment), the open-access fees, and each journal's policy on the use of AI. The manuscript uses the `article` class and will be moved to the journal's template at the end.

## D7 · Clarifications before the OSF registration (6 December 2026)

Commit `73a2e5e695d914fac12cd14294e1d9026faabb05` (2026-12-06T12:04:29Z). The note on the public archives was added in the commit that adds this package.

Before preparing the registration, the development closure commit (`c81b963`) was reviewed for decisions that the sealed protocol does not settle. When these clarifications were written, no test data existed: there was no `results/fase4/`, no replay of a test window, and no test reference had been extracted.

None of them changes a hypothesis, metric, margin or success criterion. They fix how the code at `c81b963` is run and read in cases the sealed text does not address. Where the code already decides, its behaviour is stated.

1. **Undefined BCa bound.** If the lower bound cannot be computed, H0 is not rejected. This happens with fewer than 3 units, with all D equal, or if scipy returns NaN. It is what `p2` does: `reject_h0` stays `None` or `False`, and it is reported as "not rejected".
2. **Units that cannot be processed.** All 22 test units of `units.json` enter P2, including those that audit the control pair.
   - **Exclusion of a unit from P2.** Only if its input data cannot be obtained or no longer meet the eligibility checked at the lottery (900 frames or pairs). Every exclusion is reported with its cause, and no unit replaces it.
   - **Failed runs.** They do not exclude the unit: they follow §6 (loss 1000 after two repeats).
   - **Seconds counted.** The code decides: if a repeat succeeds, only the seconds of that run count; if all three fail, their sum.
   - **No reference.** If the test reference of a unit cannot be downloaded, the unit leaves P1 and this is reported.
3. **Orchestration.** The same as in development:
   - ORB-SLAM3 processes two units at a time and Open3D three;
   - BLAS and OpenMP use one thread;
   - the runs of a unit are sequential;
   - same machine type: 4 vCPU Intel Xeon at 2.10 GHz, Python 3.13 and the versions pinned in `requirements.txt` and `requirements-phase3.txt`.

   All rules are evaluated on the same full panel, so contention affects the numerator and the denominator of D alike.
4. **Outputs and commands.**
   - **ORB-SLAM3:** `--out results/fase4`, with the development archives of `results/fase3`. The analysis is `python -m experiments.phase3_analysis results/fase4 --phase test --dev results/fase3`.
   - **Open3D:** `--out results/fase4/open3d --dev-out results/fase3/open3d`. The analysis takes `--dev results/fase3/open3d`.
   - **η in test:**
     - ORB-SLAM3: 0.20 m on KITTI and 0.010 m on TUM (`results/fase3/eta.json`);
     - Open3D: 0.005 m on TUM (`results/fase3/open3d/eta.json`, repeat P90 of 0).
5. **Code version.** The test runs with the code of `c81b963` plus the registration gate `b1ec92c3d78f7217ca5a9fce66d4c94ffa36a20d`, which only prevents running the test without a registration. `experiments/phase3.py`, `experiments/phase3_analysis.py`, `prism/` and `pilot/` are identical to `c81b963`. Later changes to `experiments/phase3_report.py` only format tables and macros.
6. **Scope of P1 and P2.** They are computed with ORB-SLAM3 only: 22 units for P2 and 16 with a reference for P1. Open3D is exploratory; it is analysed in the same way but reported separately.
7. **Good transfers rejected.** Reported over all units with a reference and also over those with defined geometry only, as in the development report.
8. **Conformal width (§4).** It is exploratory and its design is not preregistered. It plays no part in any decision, nor in P1 or P2.
9. **Multiplicity.** There is a single confirmatory test (P2). Everything else is descriptive or a sensitivity analysis and is not corrected for multiple comparisons.
10. **Registration gate.** After the registration, the OSF link or DOI is saved in `docs/osf/registro.txt` and committed. Without that commit, `unit --phase test` refuses to run.

**What has been downloaded from the test datasets.** No reference of a test unit has been extracted, written or read. How the public files are obtained needs to be stated precisely, though:

- **KITTI.** It publishes the poses of 00–10 in a single zip. For the development references (01, 07 and 08), `kitti_poses` fetched that zip into memory and extracted only the development files.
- **TUM.** Each sequence is a tgz that includes `groundtruth.txt`. `tum_sequence` streams it and skips that file without writing or parsing it.

The OSF registration declares this.

**Errata in the development report.** Corrected in `docs/resultados-fase3.md` after `c81b963`. They are descriptive and touch no sealed record:

- **Bound of `cuts` when authorizing.** It is n + h + 1 = 11, not 6.
- **Rejections without harm.** Over defined geometry, 6 of 7 in ORB-SLAM3 and 3 of 8 in Open3D.
- **Relative criterion.** Of the two authorizations that exceed it, the one on fr3_structure_notexture_near is a control pair.

The rounding 15.8/8.6 → 15.7/8.5 had already been corrected in `3ce88c4`.
