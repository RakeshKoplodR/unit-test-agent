from src.services.validation_service import ValidateService
from src.graph.state import AgentState
from src.validation.validator import TestValidator
from pathlib import Path

class ValidateNode:

    def __init__(self):
        self.validator = TestValidator()

    def execute(self, state:AgentState):
        print("Validating Test...")
        #generated_test = state["generated_tests"]
        repo_path = state["repo_path"]

        generated_path = Path(repo_path)/"generated_tests"
        validation_result = []
        for file in generated_path.glob("test_*.py"):
            result = self.validator.validate_test(
                repo_path,
                str(file)
            )
            validation_result.append(result)
        #validation_result = self.validator.validate_test(state["repo_path", generated_test.generated_test_file])

        state["validation_result"] = validation_result
        return state