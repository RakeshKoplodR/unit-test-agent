
from src.graph.test_record import TestRecord
from src.services.ast_test_replacement_service import ASTTestReplacementService
from src.repair.models import RepairContext
from src.repair.repair_prompt_builder import RepairPromptBuilder
from src.repair.repair_agent import RepairAgent

class RepairService:

    def __init__(self, repair_agent:RepairAgent):
        #self.builder = RepairPromptBuilder()
        self.ast_service = ASTTestReplacementService()
        self.agent = repair_agent

    def repair(
        self,
        test_record: TestRecord,
        failure_log: str,
    ) -> bool:

        #Rakesh: we are receiving an array here and we trying to access file_pathe directly
        current_test_code = self.ast_service.get_test_source(
            test_file_path=test_record.file_path,
            test_function_name=test_record.function_name,
            class_name=test_record.class_name
        )

        if not current_test_code.strip():
            raise ValueError(f"Could not extract the function {test_record.function_name}")

        
        repaired_code = self.agent.repair(
            function_info=test_record.function_info,
            generated_test=test_record.generated_test,
            failure_log=failure_log,
            test_function_name=test_record.function_name,
            current_test_code=current_test_code
        )

        if not isinstance(repaired_code, str):
            raise ValueError(
                "RepairAgent must return Python source code"
            )

        replaced = self.ast_service.replace_test(
            test_file_path=test_record.file_path,
            test_function_name=test_record.function_name,
            repaired_test_code=repaired_code,
            class_name=test_record.class_name,
        )
        return replaced
        