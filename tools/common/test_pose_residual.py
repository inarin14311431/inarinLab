import unittest
from pose_residual import measure


def sample(point="ear", x="3", y="4", yaw="20"):
    return dict(id=point, group="face", yaw=yaw, pitch="10", residual_x_px=x, residual_y_px=y)


class ResidualTest(unittest.TestCase):
    def test_point_weighting(self):
        s = measure([sample(), sample("chin", "0", "0"), sample(yaw="-20")])
        self.assertEqual(s["point_weighted"], dict(n=3, mean_px=3.3333, median_px=5, p95_px=5, max_px=5))
        self.assertFalse(s["same_point_set"])
        self.assertEqual(s["poses"][0]["yaw"], -20)

    def test_reject_bad_input(self):
        for case in [[], [sample(), sample()], [sample(x="NaN")], [sample(point="")], [{}]]:
            with self.assertRaises(ValueError):
                measure(case)


if __name__ == "__main__":
    unittest.main()
