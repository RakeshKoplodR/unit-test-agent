from typing import TypedDict, Any

from src.inventory.models import RepositoryInventory
from src.framework_mapper.models import FrameworkResult
from src.parsers.models import FunctionInfo
from src.test_generation.models import GeneratedTest
from src.graph.validation_result import ValidationResult

class AgentState(TypedDict):

    # Repository information
    repo_path: str

    # Existing agent information
    function_info: FunctionInfo
    framework: FrameworkResult

    # Test generation and validation
    generated_tests: list[GeneratedTest]
    validation_result: ValidationResult

    # Repair information
    failed_test_ids: list[str]
    repair_attempts: dict[str, int]
    repair_errors: dict[str, str]
    max_repair_attempts: int

    # Workflow information
    workflow_status: str

    # Git configuration
    branch_name: str
    commit_message: str
    git_remote: str

    # Git execution result
    git_commit_result: dict
