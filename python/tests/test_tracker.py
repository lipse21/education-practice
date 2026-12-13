"""Тесты процедурной реализации (unittest)."""

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import tracker

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_data.json")


class TestTracker(unittest.TestCase):
    def setUp(self):
        self.data = tracker.load_data(DATA_PATH)

    def test_progress_alpha(self):
        # сборка 0.1: выполнено 4 критерия из 5
        self.assertAlmostEqual(tracker.milestone_progress(self.data, 1), 80.0)

    def test_progress_beta_last_build(self):
        # последняя сборка Beta (0.6): 6 из 6
        self.assertAlmostEqual(tracker.milestone_progress(self.data, 2), 100.0)

    def test_progress_empty_milestone(self):
        # milestone без критериев, но со сборкой, не должен ронять программу
        empty = {"id": 4, "kind": "alpha", "name": "Empty",
                 "due_date": "2026-12-31", "required_progress": 50, "criteria": []}
        self.data["milestones"].append(empty)
        self.data["builds"].append({"id": 105, "milestone_id": 4, "version": "0.0",
                                    "build_date": "2026-12-01", "results": {}})
        self.assertEqual(tracker.milestone_progress(self.data, 4), 0.0)

    def test_accept_alpha(self):
        d = tracker.accept_build(self.data, 101)
        self.assertEqual(d["decision"], "принята")
        self.assertEqual(d["reasons"], [])

    def test_reject_beta_below_threshold(self):
        # сборка 0.5: 4 из 6 = 66.7% < порога 80%
        d = tracker.accept_build(self.data, 102)
        self.assertEqual(d["decision"], "отклонена")
        self.assertTrue(any("ниже порога" in r for r in d["reasons"]))

    def test_accept_beta_second_build(self):
        d = tracker.accept_build(self.data, 103)
        self.assertEqual(d["decision"], "принята")

    def test_reject_gold_critical(self):
        # сборка 0.9: не выполнен обязательный критерий 32
        d = tracker.accept_build(self.data, 104)
        self.assertEqual(d["decision"], "отклонена")
        self.assertTrue(any("обязательные критерии" in r for r in d["reasons"]))

    def test_milestone_status(self):
        self.assertEqual(tracker.milestone_status(self.data, 1), "принят")
        self.assertEqual(tracker.milestone_status(self.data, 2), "принят")
        self.assertEqual(tracker.milestone_status(self.data, 3), "на доработке")

    def test_overdue(self):
        # Gold: срок 2026-12-10 прошёл, не принят -> просрочен
        self.assertEqual(tracker.overdue_milestones(self.data, "2026-12-13"), ["Gold"])

    def test_due_today_is_not_overdue(self):
        # milestone со сроком сегодня ещё не считается просроченным
        data = copy.deepcopy(self.data)
        data["milestones"][2]["due_date"] = "2026-12-13"
        self.assertEqual(tracker.overdue_milestones(data, "2026-12-13"), [])

    def test_report_contains_project(self):
        report = tracker.project_report(self.data, "2026-12-13")
        self.assertIn("Звёздный курьер", report)
        self.assertIn("Просроченные milestone: Gold", report)


if __name__ == "__main__":
    unittest.main()