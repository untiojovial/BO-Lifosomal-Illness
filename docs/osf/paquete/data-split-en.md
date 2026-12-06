# Data split of protocol v2 (registered commit c81b963)

Generated from `results/fase3/units.json`, `results/fase3/place-check.json` and `results/fase3/eta.json`, as they are at commit `c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8`. The split was sealed in commit `d18185bd3629296ad3bb08840fad160b90c82396`, before any SLAM run on a study unit.

- **Seal (protocol SHA-256) used by the lottery:** `1ffd95f3c65841bca0bfb2e23c9186350749215067702f715d1939d74cf1058f`. The seed is `int('1ffd95f3c65841bc', 16)`.
- **Place check:** 130 KITTI pairs, one frame in 20, 1000 ORB features, ratio 0.8, threshold 150 inliers, OpenCV 5.1.0.
  - Largest counts: 09-10 = 57, 01-12 = 33, 06-19 = 30.
  - No pair reached the threshold, so no sequence was moved to development and no two test sequences were merged into one group.

## KITTI odometry

| Role | Sequences |
|---|---|
| Archive source | 00 |
| Development | 01, 07, 08, 12, 19 |
| Test | 02, 05, 06, 09, 10, 11, 13, 15, 16, 18, 21 |
| Test with a public reference (P1 and P2) | 02, 05, 06, 09, 10 |
| Test without a public reference (P2 only) | 11, 13, 15, 16, 18, 21 |
| Excluded | 03 (801 frames), 04 (271 frames), 14, 17, 20 (fewer than 900 frames) |

Place groups for the sensitivity analysis: each KITTI test sequence is its own group.

## TUM RGB-D

Eligible: 21 of 29 candidates, with at least 900 RGB-depth pairs associated within 20 ms. Of the 21 eligible, floor(21/2) = 10 go to development and 11 to test.

| Sequence | Associated pairs | Role | Place group |
|---|---|---|---|
| freiburg1_360 | 744 | not eligible | — |
| freiburg1_desk | 573 | not eligible | — |
| freiburg1_desk2 | 620 | not eligible | — |
| freiburg1_floor | 1227 | development | freiburg1 |
| freiburg1_plant | 1126 | development | freiburg1 |
| freiburg1_room | 1352 | development | freiburg1 |
| freiburg1_rpy | 694 | not eligible | — |
| freiburg1_teddy | 1401 | test | freiburg1 |
| freiburg1_xyz | 792 | not eligible | — |
| freiburg2_360_hemisphere | 2670 | test | freiburg2 |
| freiburg2_desk | 2893 | test | freiburg2 |
| freiburg2_large_no_loop | 3299 | development | freiburg2 |
| freiburg2_large_with_loop | 5057 | test | freiburg2 |
| freiburg2_pioneer_360 | 830 | not eligible | — |
| freiburg2_pioneer_slam | 2198 | development | freiburg2_pioneer |
| freiburg2_pioneer_slam2 | 1645 | development | freiburg2_pioneer |
| freiburg2_pioneer_slam3 | 2266 | test | freiburg2_pioneer |
| freiburg2_rpy | 3221 | test | freiburg2 |
| freiburg2_xyz | 3615 | test | freiburg2 |
| freiburg3_cabinet | 1112 | test | freiburg3 |
| freiburg3_large_cabinet | 984 | test | freiburg3 |
| freiburg3_long_office_household | 2488 | test | freiburg3 |
| freiburg3_nostructure_texture_far | 451 | not eligible | — |
| freiburg3_nostructure_texture_near_withloop | 1639 | development | freiburg3 |
| freiburg3_structure_notexture_far | 794 | not eligible | — |
| freiburg3_structure_notexture_near | 1054 | development | freiburg3 |
| freiburg3_structure_texture_far | 907 | test | freiburg3 |
| freiburg3_structure_texture_near | 1057 | development | freiburg3 |
| freiburg3_teddy | 2327 | development | freiburg3 |

## Totals for the test phase

- **P2 (confirmatory):** 22 units (11 KITTI + 11 TUM).
- **P1 (descriptive):** 16 units with a reference (5 KITTI + 11 TUM).

## Geometric tolerance η for test (fixed in development)

| Backend | Dataset | Sealed η (m) | Development P90 of repeat abs(ΔATE) (m) | Doubled | η for test (m) |
|---|---|---|---|---|---|
| ORB-SLAM3 | KITTI | 0.2 | 0.0470 (3 repeats) | no | 0.2 |
| ORB-SLAM3 | TUM | 0.005 | 0.0060 (9 repeats) | yes | 0.01 |
| Open3D (exploratory) | TUM | 0.005 | 0.0000 (9 repeats) | no | 0.005 |
