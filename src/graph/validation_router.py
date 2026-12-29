from langgraph.graph import END

from src.graph.agent_state import AgentState
from src.graph.failure_resolver import FailureResolver

class ValidationRouter:

    def validation_router(state: AgentState):

        result = state['validation_result']

        if result.success:
            return "git_commit"

        failed_ids = state.get("failed_test_ids",[])
        if not failed_ids:
            return "end"

        attempts = state.get("repair_attempts", {})
        max_attempts = state.get("max_repair_attempts", 3)
        known_tests = {
            FailureResolver.normalize_test_id(
                record.test_id
            )
            for record in state.get(
                "generated_tests",
                []
            )
        }

        for failed_id in failed_ids:
            normalized = FailureResolver.normalize_test_id(failed_id)
            if normalized in known_tests and attempts.get(normalized, 0) < max_attempts:
                return "repair"

        return "end"
        
