"""Short checks for the self-bias Q-point (Lab cases J4 and J5)."""

import unittest

from jfet_analyzer.self_bias import STATUS_SATURATION, STATUS_WARNING, solve_self_bias


class SelfBiasTests(unittest.TestCase):
    def test_j4_valid_q_point(self):
        q = solve_self_bias(vdd=15.0, rd=2.0, rs=1.0, idss=8.0, vp=-4.0)
        self.assertAlmostEqual(q.idq_ma, 2.0, places=6)
        self.assertAlmostEqual(q.vgsq_v, -2.0, places=6)
        self.assertAlmostEqual(q.vdsq_v, 9.0, places=6)
        self.assertEqual(q.status, STATUS_SATURATION)

    def test_j5_low_vdd_warns(self):
        q = solve_self_bias(vdd=6.0, rd=2.0, rs=1.0, idss=8.0, vp=-4.0)
        self.assertAlmostEqual(q.idq_ma, 2.0, places=6)
        self.assertAlmostEqual(q.vdsq_v, 0.0, places=6)
        self.assertEqual(q.status, STATUS_WARNING)
        self.assertTrue(any("not applicable" in n for n in q.notices))

    def test_physical_root_range(self):
        q = solve_self_bias(vdd=15.0, rd=2.0, rs=1.0, idss=8.0, vp=-4.0)
        self.assertGreaterEqual(q.vgsq_v, -4.0)
        self.assertLessEqual(q.vgsq_v, 0.0)


if __name__ == "__main__":
    unittest.main()
