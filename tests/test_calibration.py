"""Fixed-sequence calibration of the harm margin (docs/teoria.md, section 10)."""

from fractions import Fraction
from math import comb
from random import Random
import unittest

from prism.calibration import binomial_cdf, calibrate_margin, scenes_needed


class TestCalibration(unittest.TestCase):
    def test_binomial_cdf_exact(self):
        p = Fraction(1, 10)
        for m in range(0, 8):
            for x in range(0, m + 1):
                direct = sum(comb(m, k) * p**k * (1 - p) ** (m - k) for k in range(x + 1))
                self.assertEqual(binomial_cdf(x, m, p), direct)
        self.assertEqual(binomial_cdf(5, 5, p), 1)

    def test_scenes_needed(self):
        self.assertEqual(scenes_needed(Fraction(1, 10), Fraction(1, 20)), 29)
        self.assertEqual(scenes_needed(Fraction(1, 20), Fraction(1, 20)), 59)

    def test_pilot_cannot_calibrate_and_order_matters(self):
        # The three pilot comparisons (sum units; only 01 control harms the geometry).
        pilot = [(162, True), (16, False), (31, False)]
        chosen, evidence = calibrate_margin([60, 150, 300], pilot, Fraction(1, 10), Fraction(1, 20))
        self.assertIsNone(chosen)  # three scenes are far too few
        self.assertFalse(evidence[0]["rejected"])
        with self.assertRaises(ValueError):
            calibrate_margin([300, 60], pilot, Fraction(1, 10), Fraction(1, 20))

    def test_stops_at_first_failure_even_if_later_margins_look_safe(self):
        scenes = [(None, False)] * 40 + [(10, True)] * 3  # harmful scenes authorized from eps > 10
        chosen, evidence = calibrate_margin([5, 20, 30], scenes, Fraction(1, 10), Fraction(1, 20))
        self.assertEqual(chosen, 5)
        self.assertEqual(len(evidence), 2)

    def test_type_one_error_is_controlled(self):
        # True joint risk crosses beta between the second and third margins.
        rng = Random(31)
        beta, alpha, m, trials = Fraction(1, 10), Fraction(1, 10), 60, 2000
        margins = [1, 2, 3, 4]
        risk = {1: 0.02, 2: 0.06, 3: 0.14, 4: 0.25}
        failures = 0
        for _ in range(trials):
            scenes = []
            for _ in range(m):
                u = rng.random()
                # A scene is harmful-and-authorized from the first margin whose risk covers u.
                first = next((e for e in margins if u < risk[e]), None)
                scenes.append((None, False) if first is None else (first - 1, True))
            chosen, _ = calibrate_margin(margins, scenes, beta, alpha)
            failures += chosen is not None and risk[chosen] > beta
        self.assertLessEqual(failures / trials, float(alpha) + 0.02)


if __name__ == "__main__":
    unittest.main()
