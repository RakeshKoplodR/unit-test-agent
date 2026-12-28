from pathlib import Path
import os
import tempfile
import subprocess
import sys
import json

from src.graph.validation_result import ValidationResult
from src.validation.validator import TestValidator

class ValidateService:
    def __init__(self):
        self.validator = TestValidator()

    def validate(
        self,
        repo_path
    ) -> ValidationResult:

        repo_root = Path(repo_path).resolve()

        if not repo_root.is_dir():
            raise FileNotFoundError(repo_root)

        plugin_dir = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as temp_dir:
            report_path = Path(temp_dir) / "pyteest_report.json"
            environment = os.environ.copy()
            existing_pythonpath = environment.get(
                "PYTHONPATH",
                "",
            )
            environment["PYTHONPATH"] = os.pathsep.join(
                filter(
                    None,
                    [
                        str(plugin_dir),
                        existing_pythonpath,
                    ],
                )
            )

            environment["UNIT_TEST_AGENT_REPORT"] = str(report_path)

            command = [
                sys.executable,
                "-m",
                "pytest",
                "-p",
                "pytest_failure_plugin",
                "-q",
            ]

            try:
                process = subprocess.run(
                    command,
                    cwd=repo_root,
                    env=environment,
                    capture_output=True,
                    text=True,
                    timeout=300,
                    check=False,
                )
            except subprocess.TimeoutExpired as exc:
                return ValidationResult(
                    success=False,
                    stderr=f"Pytest timed out: {exc}",
                    exit_code=-1,
                )

            if report_path.exists():
                report = json.loads(report_path.read_text(encoding="utf-8"))
            else:
                report = {
                    "failed_test_ids": [],
                    "failed_logs": {},
                }

            return ValidationResult(
                success=process.returncode == 0,
                failed_test_ids=report.get("failed_test_ids", {}),
                failed_logs=report.get("failed_logs", {}),
                stdout=process.stdout,
                stderr=process.stderr,
                exit_code=process.returncode,
            )
        