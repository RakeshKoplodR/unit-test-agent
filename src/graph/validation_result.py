from pydantic import BaseModel
from dataclasses import dataclass


@dataclass
class ValidationResult:

    success: bool

    failed_test_ids: list[str]

    failed_logs: dict[str, str]

    stdout: str = ""

    stderr: str = ""

    exit_code: int = 0
