import json
import os
import tempfile
import unittest

from reporting.report_generator import ReportGenerator


SAMPLE_REPORT = {
    "vm_name": "debian-lab",
    "dump_file": "dumps/debian-lab3.dump",
    "alerts": [
        {"severity": "CRITICAL", "type": "Hidden Process", "pid": 300, "process": "python"},
    ],
    "statistics": {
        "hidden_process_count": 1,
        "alert_count": 1,
        "critical_alerts": 1,
        "medium_alerts": 0,
    },
}


class TestReportGenerator(unittest.TestCase):

    def setUp(self):
        self._original_cwd = os.getcwd()
        self._tmpdir = tempfile.TemporaryDirectory()
        os.chdir(self._tmpdir.name)

    def tearDown(self):
        os.chdir(self._original_cwd)
        self._tmpdir.cleanup()

    def test_creates_reports_directory_and_file(self):
        report_file = ReportGenerator.generate(SAMPLE_REPORT)

        self.assertTrue(os.path.isdir("reports"))
        self.assertTrue(os.path.isfile(report_file))

    def test_filename_uses_reports_prefix_and_timestamp(self):
        report_file = ReportGenerator.generate(SAMPLE_REPORT)

        self.assertRegex(
            report_file.replace("\\", "/"),
            r"^reports/report_\d{8}_\d{6}\.json$",
        )

    def test_round_trips_report_contents(self):
        report_file = ReportGenerator.generate(SAMPLE_REPORT)

        with open(report_file, encoding="utf-8") as file:
            loaded = json.load(file)

        self.assertEqual(loaded, SAMPLE_REPORT)


if __name__ == "__main__":
    unittest.main()
