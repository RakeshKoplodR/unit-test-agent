

from src.graph.agent_state import AgentState
from src.services.generation_service import GenerationService
from src.services.test_generation_service import TestGenerationService
from src.test_generation.selectors.function_selector import FunctionSelector
from src.test_generation.builders.context_builder import ContextBuilder
from src.test_generation.builders.prompt_builder import PromptBuilder
from src.test_generation.test_generation_agent import TestGenerationAgent
from src.test_generation.utils.generated_test_writer import GeneratedTestWriter


class GenerationNode:

    def __init__(self, generation_service: GenerationService):
        self.generation_service = generation_service

    def __call__(self, state: AgentState):
        generated_tests = self.generation_service.generate(
            repo_path=state['repo_path'],
            function_info=state['function_info'],
            framework=state['framework'],
        )
        
        return {
            "generated_tests": generated_tests,
            "failed_test_ids": [],
            "repair_attemps": {},
            "repair_errors": {},
            "workflow_status": "generated",
        }

