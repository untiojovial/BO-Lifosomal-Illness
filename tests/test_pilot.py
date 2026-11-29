from itertools import combinations, permutations, product
from random import Random
import unittest

import numpy as np
from scipy.spatial.transform import Rotation

from pilot.common import EPS, aligned_rmse, proxy
from pilot.cuts import max_harm, witness, run_gate
from pilot.geometry import evaluate, compare


class TestCertificate(unittest.TestCase):
    def test_strict_matching_including_ties(self):
        for a in product(range(3), repeat=3):
            for b in product(range(3), repeat=3):
                expected = max(sum(x > y for x, y in zip(a, p)) for p in permutations(b))
                self.assertEqual(max_harm(a, b, 0), expected)

    def test_minimum_certificate_and_decision(self):
        rng = Random(2701)
        for _ in range(32):
            bounds = [tuple(sorted((rng.randrange(1001), rng.randrange(1001)))) for i in range(8)]
            exact = [rng.randint(lo, hi) for lo, hi in bounds]
            price = None
            for k in range(9):
                for subset in combinations(range(8), k):
                    a = [exact[i] if i in subset else bounds[i][1] for i in range(4)]
                    b = [exact[i] if i in subset else bounds[i][0] for i in range(4, 8)]
                    if max_harm(a, b) <= 1:
                        price = k
                        break
                if price is not None:
                    break
            best = witness(bounds, exact)
            self.assertEqual(price, None if best is None else best[0])
            bought = []

            def reveal(i):
                self.assertNotIn(i, bought)
                bought.append(i)
                return exact[i]

            gate = run_gate(bounds, reveal)
            self.assertEqual(gate["accept"], price is not None)
            if price is not None:
                self.assertLessEqual(price, len(bought))
        self.assertEqual(max_harm([EPS] * 4, [0] * 4), 0)


class TestGeometry(unittest.TestCase):
    def test_rigid_and_scale(self):
        rng = np.random.default_rng(17)
        x = rng.normal(size=(12, 3))
        r = Rotation.from_rotvec([0.15, 0.7, -0.3]).as_matrix()
        y = x @ r.T + [0.18, 7.4, -3.2]
        rmse, ok = aligned_rmse(x, y)
        self.assertTrue(ok)
        self.assertLess(rmse, 1e-12)
        self.assertGreater(aligned_rmse(2 * x, y)[0], 0.2)

    def test_missing_poses_and_rpe(self):
        gt = np.repeat(np.eye(4)[None, :3], 15, axis=0)
        gt[:, :, 3] = np.array([(i, i % 3, 0.7 * i) for i in range(15)])
        rec = {"first": 0, "poses_wc": [m.ravel().tolist() for m in gt]}
        missing = {**rec, "poses_wc": rec["poses_wc"][:9] + [None] * 6}
        result = evaluate(missing, gt)
        self.assertEqual(result["valid"], 9)
        self.assertEqual(result["rpe_pairs"], 4)
        self.assertAlmostEqual(result["coverage"], 0.6)
        self.assertAlmostEqual(result["rpe_m"], 0)
        self.assertFalse(compare(missing, rec, gt)["within_margins"])
        self.assertEqual(proxy(rec, rec), 0)
        self.assertEqual(proxy(rec, missing), 120)
        self.assertEqual(proxy(rec, {**rec, "poses_wc": [None] * 15}), 1000)


if __name__ == "__main__":
    unittest.main()
