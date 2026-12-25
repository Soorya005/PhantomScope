import unittest

from alerts.alert_manager import AlertManager
from analytics.statistics import Statistics
from cross_view.detector import CrossViewDetector
from models.process import Process


MEMORY_VIEW = [
    Process(1, "systemd"),
    Process(100, "bash"),
    Process(200, "sleep"),
    Process(300, "python"),
]

OS_VIEW = [
    Process(1, "systemd"),
    Process(100, "bash"),
]


class TestCrossViewDetector(unittest.TestCase):

    def test_detects_processes_missing_from_os_view(self):
        hidden = CrossViewDetector.compare(MEMORY_VIEW, OS_VIEW)

        self.assertEqual([p.pid for p in hidden], [200, 300])

    def test_returns_empty_when_views_match(self):
        self.assertEqual(CrossViewDetector.compare(MEMORY_VIEW, MEMORY_VIEW), [])

    def test_returns_all_when_os_view_is_empty(self):
        hidden = CrossViewDetector.compare(MEMORY_VIEW, [])

        self.assertEqual(len(hidden), len(MEMORY_VIEW))


class TestAlertManager(unittest.TestCase):

    def test_marks_suspicious_processes_critical(self):
        alerts = AlertManager.generate([Process(300, "python"), Process(200, "sleep")])

        severities = {alert["process"]: alert["severity"] for alert in alerts}

        self.assertEqual(severities["python"], "CRITICAL")
        self.assertEqual(severities["sleep"], "MEDIUM")

    def test_alert_shape(self):
        alerts = AlertManager.generate([Process(400, "bash")])

        self.assertEqual(alerts, [{
            "severity": "CRITICAL",
            "type": "Hidden Process",
            "pid": 400,
            "process": "bash",
        }])

    def test_no_hidden_processes_produces_no_alerts(self):
        self.assertEqual(AlertManager.generate([]), [])


class TestStatistics(unittest.TestCase):

    def test_counts_hidden_processes_and_severities(self):
        hidden = [Process(300, "python"), Process(200, "sleep"), Process(400, "bash")]
        alerts = AlertManager.generate(hidden)

        stats = Statistics.generate(hidden, alerts)

        self.assertEqual(stats, {
            "hidden_process_count": 3,
            "alert_count": 3,
            "critical_alerts": 2,
            "medium_alerts": 1,
        })

    def test_empty_inputs(self):
        stats = Statistics.generate([], [])

        self.assertEqual(stats["hidden_process_count"], 0)
        self.assertEqual(stats["alert_count"], 0)
        self.assertEqual(stats["critical_alerts"], 0)
        self.assertEqual(stats["medium_alerts"], 0)


if __name__ == "__main__":
    unittest.main()
