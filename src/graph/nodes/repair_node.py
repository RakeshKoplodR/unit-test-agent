from src.graph.agent_state import AgentState
from src.graph.failure_resolver import FailureResolver
from src.services.repair_service import RepairService
from src.repair.models import RepairContext
from src.repair.repair_prompt_builder import RepairPromptBuilder
from src.repair.repair_agent import RepairAgent

class RepairNode:

    def __init__(self, repair_service: RepairService):
        self.repair_service = repair_service

    def __call__(self, state: AgentState):

        validation_result = state["validation_result"]
        attempts = dict(state.get("repair_attempts", {}))
        errors = dict(state.get("repair_errors", {}))
        max_attempts = state.get("max_repair_attempts", 3,)
        records = {
            FailureResolver.normalize_test_id(
                record.test_id
            ): record
            for record in state.get("generated_tests", [])
        }
        
        processed = set()

        for failed_id in state.get("failed_test_ids", []):
            normalized = FailureResolver.normalize_test_id(failed_id)
            if normalized in processed:
                continue
            processed.add(normalized)

            record = records.get(normalized)
            if record is None:
                errors[normalized] = "No TestRecord mapping found"
                continue

            current_attempts = attempts.get(normalized, 0,)
            if current_attempts >= max_attempts:
                continue

            attempts[normalized] = current_attempts + 1
            failure_log = validation_result.failed_logs.get(failed_id, "")

            try:
                self.repair_service.repair(
                    test_record=record,
                    failure_log=failure_log,
                )
                errors.pop(normalized, None)
            except Exception as exc:
                errors[normalized] = str(exc)

            return {
                "repair_attempts": attempts,
                "repair_errors": errors,
                "workflow_status": "repair_attempts",
            }