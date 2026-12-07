from src.services.repair_service import RepairService
from src.graph.state import AgentState
from pathlib import Path

class RepairNode:


    def __init__(self):
        self.repair_service = RepairService()

    def execute(self, state:AgentState):
        print("Repairing Test...")

        inventory = state["inventory"]
        function = state["function_info"]
        generated_test = state["generated_tests"]
        validation_result = state["validation_result"]
        framework = state["framework"]

        test_lookup = {
            test.generated_test_file: test
            for test in generated_test
        }

        generated_test_metadata = test_lookup[validation_result[0].test_file]
        if generated_test_metadata is None:
            raise Exception(f"Could not find metadata for "f"{validation_result[0].test_file}")
        function = inventory.get_function(generated_test_metadata.function_name)
        generated_test = generated_test_metadata.test_code

        repo_info = state["repo_path"]
        project_path = "/".join(Path(repo_info).parts[-2:])
        project_structure = self.get_project_structure(project_path=project_path)
    

#     fixed_test = repair_service.repair_test(
#         function=function,
#         generated_test=generated_test,
#         framework=framework.test_framework,
#         validation_result=failed_result,
#         project_structure=project_structure
#     )
#     Path(failed_result.test_file).write_text(fixed_test, encoding="utf-8")

        fixed_test = self.repair_service.repair_test(
            function=function,
            generated_test=generated_test,
            framework=framework.test_framework,
            validation_result=validation_result,
            project_structure=project_structure
        )

        Path(validation_result[0].test_file).write_text(fixed_test, encoding="utf-8")

        # generated_test[0].test_code = fixed_test
        # state["genrated_tests"] = generated_test[0]

        state["repair_attempts"] += 1

        return state

    def get_project_structure(self, project_path: str) -> str:
        root = Path(project_path).resolve()

        structure = []

        for path in sorted(root.rglob("*")):
        # Ignore unnecessary directories
            if any(
                part in {".git", ".venv", "__pycache__", ".pytest_cache"}
                for part in path.parts
            ):
                continue

            relative_path = path.relative_to(root)

            if path.is_dir():
                structure.append(f"{relative_path}/")
            else:
                structure.append(str(relative_path))

        return "\n".join(structure)