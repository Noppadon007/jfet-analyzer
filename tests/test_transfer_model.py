"""Short checks for the Transfer Model (stdlib unittest, no dependencies)."""

import unittest

from jfet_analyzer.transfer_model import (
    REGION_CUTOFF,
    REGION_SATURATION,
    REGION_TRIODE,
    output_curves,
    transfer_curve,
)

IDSS = 10.0
VP = -4.0


class TransferModelTests(unittest.TestCase):
    def test_saturation(self):
        point = next(iter(output_curves(IDSS, VP, vgs_values=[-2.0], vds_max=5.0, vds_steps=2)))[1][-1]
        self.assertEqual(point.region, REGION_SATURATION)
        self.assertAlmostEqual(point.id_ma, 2.5)

    def test_boundary_prefers_saturation(self):
        point = next(iter(output_curves(IDSS, VP, vgs_values=[-2.0], vds_max=2.0, vds_steps=2)))[1][-1]
        self.assertEqual(point.region, REGION_SATURATION)
        self.assertAlmostEqual(point.id_ma, 2.5)

    def test_triode(self):
        point = next(iter(output_curves(IDSS, VP, vgs_values=[-2.0], vds_max=1.0, vds_steps=2)))[1][-1]
        self.assertEqual(point.region, REGION_TRIODE)
        self.assertAlmostEqual(point.id_ma, 1.875)

    def test_cutoff_is_checked_first(self):
        point = next(iter(output_curves(IDSS, VP, vgs_values=[-5.0], vds_max=0.5, vds_steps=2)))[1][-1]
        self.assertEqual(point.region, REGION_CUTOFF)
        self.assertEqual(point.id_ma, 0.0)
        self.assertIn("cutoff", point.notices[0])

    def test_transfer_endpoints(self):
        curve = transfer_curve(IDSS, VP, steps=5)
        self.assertAlmostEqual(curve[0].vgs, VP)
        self.assertAlmostEqual(curve[0].id_ma, 0.0)
        self.assertAlmostEqual(curve[-1].vgs, 0.0)
        self.assertAlmostEqual(curve[-1].id_ma, IDSS)

    def test_output_curve_reaches_saturation(self):
        curves = list(output_curves(IDSS, VP))
        self.assertEqual(len(curves), 6)
        self.assertAlmostEqual(curves[0][0], 0.0)
        self.assertAlmostEqual(curves[-1][0], VP)
        self.assertAlmostEqual(curves[0][1][-1].id_ma, IDSS)

    def test_forward_bias_notice(self):
        point = next(iter(output_curves(IDSS, VP, vgs_values=[0.6], vds_max=0.1, vds_steps=2)))[1][-1]
        self.assertTrue(any("forward-biased" in n for n in point.notices))

    def test_transfer_curve_cutoff_region(self):
        curve = transfer_curve(IDSS, VP, steps=6, vgs_start=-5.0, vgs_stop=0.0)
        self.assertAlmostEqual(curve[0].vgs, -5.0)
        self.assertEqual(curve[0].id_ma, 0.0)


if __name__ == "__main__":
    unittest.main()
