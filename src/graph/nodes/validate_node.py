from pathlib import Path

from src.graph.agent_state import AgentState
from src.services.validation_service import ValidateService
from src.validation.validator import TestValidator

class ValidateNode:

    def __init__(self, validation_service: ValidateService):
        self.validator = validation_service

    def __call__ (self, state: AgentState):

        repo_path = state['repo_path']
        result = self.validator.validate(
            repo_path=repo_path
        )

        failed_test_ids = list(
            dict.fromkeys(
                result.failed_test_ids
            )
        )

        return {
            "validation_result": result,
            "failed_test_ids": failed_test_ids,
            "workflow_status": ("validated" if result.success else "validation_failed")
        }