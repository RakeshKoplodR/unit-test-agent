import json
import os
from pathlib import Path



class PythonFailrePlugin:

    def __init__(self):
        self.failed_test_ids = []
        self.failed_logs = {}
    

    def pytest_runtest_logreport(self, report):

        if not report.failed:
            return
        
        node_id = report.nodeid
        if node_id not in self.failed_test_ids:
            self.failed_test_ids.append(node_id)
        self.failed_logs[node_id] = str(report.longrepr)

    def pytest_collectreport(self, report):

        if not report.failed:
            return
        
        node_id = report.nodeid
        if node_id not in self.failed_test_ids:
            self.failed_test_ids.append(node_id)
        self.failed_logs[node_id] = str(report.longrepr)

    def pytest_sessionfinish(self, session, exitstatus):
        report_path = os.environ.get(
            "UNIT_TEST_AGENT_REPORT"
        )

        if not report_path:
            return

        report = {
            "failed_test_ids": self.failed_test_ids,
            "failed_logs": self.failed_logs,
            "exit_code": int(exitstatus),
        }

        Path(report_path).write_text(
            json.dumps(report, indent=2),
            encoding="utf-8",
        )
plugin = PythonFailrePlugin()

def pytest_runtest_logreport(report):
    plugin.pytest_runtest_logreport(report=report)

def pytest_collectreport(report):
    plugin.pytest_collectreport(report=report)

def pytest_sessionfinish(session, exitstatus):
    plugin.pytest_sessionfinish(session, exitstatus=exitstatus)