"""The phase 2 determinism analysis on synthetic replays (no SLAM backend)."""

import unittest

import numpy as np

from experiments.determinism import icc_oneway, summarize_records


def record(positions):
    mats = []
    for p in positions:
        m = np.eye(4)[:3]
        m[:, 3] = p
        mats.append(m.ravel().tolist())
    return {"first": 0, "poses_wc": mats}


def path(rng, noise):
    t = np.arange(24)
    base = np.stack([t * 0.5, 0.1 * np.sin(t / 3), t * 0.05], axis=1)
    return base + rng.normal(0, noise, base.shape)


class TestDeterminism(unittest.TestCase):
    def test_icc_extremes(self):
        self.assertEqual(icc_oneway([[1, 1, 1], [5, 5, 5]]), 1.0)
        rng = np.random.default_rng(0)
        noise_only = rng.normal(size=(40, 30))
        self.assertLess(abs(icc_oneway(noise_only)), 0.1)
        self.assertIsNone(icc_oneway([[1, 2, 3]]))

    def test_seed_fixes_or_not(self):
        rng = np.random.default_rng(1)
        nominal = path(rng, 0)
        fixed, loose = {}, {}
        for cfg, table in ((1, fixed), (2, loose)):
            table[(cfg, -1)] = [record(nominal) for _ in range(4)]
        for s, scale in zip((5000, 5010, 5020), (0.05, 0.2, 0.4)):
            seeded = path(np.random.default_rng(s), scale)
            fixed[(1, s)] = [record(seeded) for _ in range(4)]  # same seed, same trajectory
            loose[(2, s)] = [record(path(rng, rng.choice([0.05, 0.4]))) for _ in range(4)]
        a = summarize_records(fixed)["1"]
        self.assertTrue(all(a["identical_repeats"].values()))
        self.assertEqual(a["icc"], 1.0)
        self.assertLess(a["nominal_floor_m"]["max"], 1e-12)
        b = summarize_records(loose)["2"]
        self.assertFalse(b["identical_repeats"]["5000"])
        self.assertLess(b["icc"], 0.9)


if __name__ == "__main__":
    unittest.main()
