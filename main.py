from pathlib import Path

from src.graph.agent_state import AgentState
from src.graph.nodes.repair_node import RepairNode
from src.graph.nodes.validate_node import ValidateNode
from src.repair.repair_agent import RepairAgent
from src.graph.nodes.generate_node import GenerationNode
from src.services.generation_service import GenerationService
from src.services.repair_service import RepairService
from src.parsers.parser_factory import ParserFactory
from src.repo_loader.loader import RepositoryLoader
from src.language_detector.language_detector import LanguageDetector
from src.services.code_inventory_service import CodeInventoryService
from src.services.framework_service import FrameworkService
from src.services.test_generation_service import TestGenerationService
from dotenv import load_dotenv
from src.services.validation_service import ValidateService
from src.graph.workflow import build_workflow
from src.graph.nodes.git_commit_node import git_commit_node as git_commit_node_function

load_dotenv()


MAX_REPAIR_ATTEMPTS = 3
GITHUB_URL = "https://github.com/RakeshKoplodR/demo_git_project"

def main():

    print("\n========================================================")
    print("STEP 1 :- REPOSITORY LOADER")
    loader = RepositoryLoader()
    #https://github.com/RakeshKoplodR/demo_git_project
    #https://github.com/pallets/flask
    repo_info = loader.clone_repository(github_url=GITHUB_URL)
    print(repo_info.model_dump())
    repo_path = Path(repo_info.local_path).resolve()

    
    print("\n========================================================")
    print("STEP 2 :- LANGUAGE DETECTION")
    detector = LanguageDetector()
    language_detector_result = detector.detectLanguage(
        repo_info.local_path
    )
    print(language_detector_result.model_dump())
    # parser = ParserFactory.get_parser(language_detector_result.primary_language)
    # for file in language_detector_result.source_files:
    #     result = parser.parse(file)
    #     print(result.model_dump())


    print("\n========================================================")
    print("STEP 3 :- REPOSITORY INVENTORY")
    service = CodeInventoryService()
    inventory = service.generate_inventory(
        language=language_detector_result.primary_language,
        source_files=language_detector_result.source_files,
        repo_root=repo_info.local_path
    )
    print(inventory.get_statistics())

    print("\n========================================================")
    print("STEP 4 :- FRAMEWORK MAPPING")
    framework_service = FrameworkService()
    framework = framework_service.detect_framework(
        repo_path=repo_info.local_path,
        language=inventory.language
    )
    print(framework.model_dump_json())

    print("\n========================================================")
    print("STEP 5 :- LANGGRAPH INITIALIZATION")
    workflow = initialize_workflow(
        inventory=inventory,
        framework=framework,
        repo_path=repo_path
    )

    print("\n========================================================")
    print("STEP 6 :- INITIALIZE AGENT STATE")
    initial_state = create_initial_state(
        repo_path=str(repo_path),
        inventory=inventory,
        framework=framework
    )

    print("\n========================================================")
    print("STEP 7 :- EXECUTING LANGGRAPH WORKFLOW")
    final_state = workflow.invoke(
        initial_state,
        config={
            "recursion_limit": 100
        }
    )

    # final_state = {}

    # for mode, event in workflow.stream(
    #     initial_state,
    #     config={
    #         "recursion_limit": 100
    #     },
    #     stream_mode=["updates", "values"]
    # ):
    #     if mode == "updates":
    #         print("\n========== LANGGRAPH UPDATE ==========")
    #         print(event)

    #     elif mode == "values":
    #         final_state = event
    

    print("\n========================================================")
    print("STEP 8 :- WORKFLOW RESULTS")
    success = display_workflow_results(final_state=final_state)

    if success:
        print("UNIT TEST GENERATION COMPLETED SUCCESSFULLY")
    else:
        print("UNIT TEST GENERATION COMPLETED WITH FAILURES")


 # ========================================================
 # LANGGRAPH WORKFLOW INITIALIZATION
 # ========================================================
def initialize_workflow(
        inventory,
        framework,
        repo_path
 ):
    print("\n========================================================")
    print("INITIALIZING LANGGRAPH WORKFLOW")
    
    test_generation_service = TestGenerationService()
    generation_service = GenerationService(test_generation_service=test_generation_service)
    generation_node = GenerationNode(generation_service=generation_service)

    validation_service = ValidateService()
    validate_node = ValidateNode(validation_service=validation_service)

    repair_agent = RepairAgent()
    repair_service = RepairService(repair_agent=repair_agent)
    repair_node = RepairNode(repair_service=repair_service)

    # Initialize Git configuration
    def initialize_git_commit_node():

        return lambda state: git_commit_node_function({
            **state,
            "repo_path": str(repo_path),
            "branch_name": "feature/generated-unit-tests",
            "commit_message": "test: add generated unit test cases",
            "git_remote": "origin"
        })

    # Initialize nodes
    git_commit_node = initialize_git_commit_node()

    workflow = build_workflow(
        generate_node=generation_node,
        validate_node=validate_node,
        repair_node=repair_node,
        git_commit_node=git_commit_node
    )

    return workflow


def create_initial_state(
        repo_path,
        inventory,
        framework
):
    return {
        "repo_path": str(repo_path),
        "function_info": inventory,
        "framework": framework,
        "generatrd_tests": [],
        "validation_result": None,
        "failed_test_ids": [],
        "repair_attempts": {},
        "repair_errors": {},
        "max_repair_attempts": MAX_REPAIR_ATTEMPTS,
        "workflow_status": "running",
        "branch_name": "feature/generated-unit-tests",
        "commit_message": "test: add generated unit test cases",
        "git_remote": "origin"
    }

def display_workflow_results(final_state: AgentState):
    validation_result = final_state.get("validation_result")
    generated_tests = final_state.get("generated_tests", [])
    repair_attempts = final_state.get("repair_attempts", {})
    repair_errors = final_state.get("repair_errors", {})
    failed_test_ids = final_state.get("failed_test_ids", [])
    success = bool(
        validation_result is not None
        and validation_result.success
    )

    print(f"\nWorflow Success: {success}")
    #print(f"\nGenerated Tests: {generated_tests}")
    print(f"\nFailed Tests: {failed_test_ids}")
    print(f"\nTotal repair attempts: {sum(repair_attempts.values())}")
    if validation_result is not None:
        print(f"\nValidation Exit Code: {validation_result.exit_code}")
    if repair_attempts:
        print(f"\nRepair attempts:")
        for test_id, attempts in repair_attempts.items():
            print(f"{test_id} {attempts}")
    if repair_errors:
            print(f"\nRepair errors:")
            for test_id, error in repair_errors.items():
                print(f"{test_id} {error}")
    if not success:
        print(f"\Remaining Failed Tests:")
        for test_id in failed_test_ids:
            print(test_id)

    git_result = final_state.get("git_commit_result", {})

    print("\nGit Operation Result")
    print("--------------------")

    print("Success:", git_result.get("success"))

    print("Commit Hash:", git_result.get("commit_hash"))

    print("Message:", git_result.get("message"))

    print("Committed Files:", git_result.get("committed_files"))

    print("Push Success:", git_result.get("push_success"))

    print("Error:", git_result.get("error"))
    
    return success
    



def get_project_structure(project_path: str) -> str:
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





if __name__=="__main__":
    main()