from typing import TypedDict, Any

from src.inventory.models import RepositoryInventory
from src.framework_mapper.models import FrameworkResult
from src.parsers.models import FunctionInfo
from src.test_generation.models import GeneratedTest
from src.graph.validation_result import ValidationResult

class AgentState(TypedDict):
    repo_path: str
    function_info: FunctionInfo
    framework: FrameworkResult
    generated_tests: list[GeneratedTest]
    validation_result: ValidationResult
    failed_test_ids: list[str]
    repair_attempts: dict[str, int]
    repair_errors: dict[str, str]
    max_repair_attempts: int
    workflow_status: str
