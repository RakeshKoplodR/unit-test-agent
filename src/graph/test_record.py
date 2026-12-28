from dataclasses import dataclass
from pathlib import Path
from typing import Any
from src.parsers.models import FunctionInfo
from src.test_generation.models import GeneratedTest

@dataclass
class TestRecord:

    test_id: str
    file_path: str
    function_name: str
    function_info: FunctionInfo
    generated_test: GeneratedTest
    class_name: str | None = None

    def __post_init__(self):
        self.file_path = str(Path(self.file_path).resolve())