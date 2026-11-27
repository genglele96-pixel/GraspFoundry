import unittest

import numpy as np

from .policies import SAFE_X_MM, STALL_TICKS, make_policy


class InsertionPolicyTest(unittest.TestCase):
    def test_tracking_bias_does_not_move_the_lateral_waypoint_away(self):
        fixed = make_policy("fixed_search", 110)
        recovery = make_policy("contact_recovery", 110)
        tcp = np.zeros(3)
        bias_mm = np.array([0.2, 1.4, -2.0])
        reposition_targets = []
        for _ in range(180):
            target = fixed.next_target(tcp, 0.0)
            np.testing.assert_array_equal(target, recovery.next_target(tcp, 0.0))
            if fixed.phase == "reposition":
                self.assertLessEqual(tcp[0], SAFE_X_MM)
                reposition_targets.append(target[1:])
            tcp += 0.4 * (target + bias_mm - tcp)
            if fixed.attempt == 2:
                break

        self.assertEqual(fixed.attempt, 2)
        np.testing.assert_array_equal(reposition_targets[-1], [3.0, 0.0])
        self.assertEqual(recovery.force_recoveries, 0)

    def test_only_sustained_force_and_stall_trigger_early_retreat(self):
        recovery = make_policy("contact_recovery", 110)
        fixed = make_policy("fixed_search", 110)
        tcp = np.zeros(3, dtype=int)
        for policy in (fixed, recovery):
            policy.next_target(tcp, 0.0)
            for _ in range(STALL_TICKS - 1):
                policy.next_target(tcp, 10.0)
                self.assertEqual(policy.phase, "insert")
            policy.next_target(tcp, 10.0)

        self.assertEqual(fixed.phase, "insert")
        self.assertEqual(recovery.phase, "retract")
        self.assertEqual(recovery.force_recoveries, 1)
        recovery.next_target(np.array([-8, 0, 0]), 0.0)
        self.assertEqual(recovery.phase, "reposition")


if __name__ == "__main__":
    unittest.main()
