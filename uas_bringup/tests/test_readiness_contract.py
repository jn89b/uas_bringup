import unittest

from uas_bringup.readiness_contract import ReadinessTracker, profile_topics


class TestReadinessContract(unittest.TestCase):
    def test_baseline_profile(self):
        expected = profile_topics("baseline")
        self.assertIn("vehicle_state", expected)
        self.assertIn("gateway_status", expected)

    def test_active_profile_superset(self):
        baseline = set(profile_topics("baseline"))
        active = set(profile_topics("active"))
        self.assertTrue(baseline.issubset(active))
        self.assertIn("guidance_command", active)
        self.assertIn("approved_command", active)

    def test_tracker(self):
        tracker = ReadinessTracker(("vehicle_state", "safety_status"))
        tracker.mark_received("vehicle_state", 1.0)
        self.assertEqual(tracker.missing(), ("safety_status",))
        tracker.mark_received("safety_status", 1.5)
        report = tracker.report(2.0)
        self.assertTrue(report["ready"])
        self.assertEqual(report["missing"], [])

    def test_invalid_profile(self):
        with self.assertRaises(ValueError):
            profile_topics("unsupported")


if __name__ == "__main__":
    unittest.main()
