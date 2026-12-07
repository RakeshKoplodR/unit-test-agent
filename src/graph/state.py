from typing import TypedDict

from src.inventory.models import RepositoryInventory
from src.framework_mapper.models import FrameworkResult
from src.parsers.models import FunctionInfo
from src.test_generation.models import GeneratedTest
from src.validation.models import ValidateTestResult

class AgentState(TypedDict):
    repo_path: str
    function_info: FunctionInfo
    framework: FrameworkResult
    generated_tests: list[GeneratedTest] | None
    validation_result: ValidateTestResult | None
    #repaired_test:str | None
    repair_attempts: int
    inventory: RepositoryInventory