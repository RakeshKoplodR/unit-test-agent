from src.services.test_generation_service import TestGenerationService
from src.test_generation.builders.context_builder import ContextBuilder
from src.test_generation.builders.prompt_builder import PromptBuilder
from src.test_generation.test_generation_agent import TestGenerationAgent
from src.test_generation.utils.generated_test_writer import GeneratedTestWriter
from src.test_generation.selectors.function_selector import FunctionSelector
from src.graph.state import AgentState

class GenerateNode:
    def __init__(self):
        self.service = TestGenerationService()
        self.context_builder = ContextBuilder()
        self.prompt_builder = PromptBuilder()
        self.agent = TestGenerationAgent()
        self.writer = GeneratedTestWriter()
        self.selector = FunctionSelector()

    def execute(self, state: AgentState):
        print("Generating Test...")
        # function = state["function_info"]
        # framework = state["framework"]
        # context = self.context_builder.build(language="python", framework=framework, function=function)
        # prompt = self.prompt_builder.build_prompt(context=context)
        # generated_test_code = self.agent.generate_test(prompt=prompt)
        # generatest_test = self.writer.save(repo_path=state["repo_path"], source_file=function.file_path, function=function, test_code=generated_test_code)
        # state["genrated_tests"] = generatest_test

        inventory = state["inventory"]
        framework = state["framework"]
        repo_path = state["repo_path"]
        generated_tests = []

        functions = self.selector.select_functions(inventory)
        #Rakesh: Change functions[:1] to functions
        for function in functions[:1]:
            context = self.context_builder.build(
                inventory.language,
                framework,
                function
            )

            prompt = self.prompt_builder.build_prompt(context=context)

            generated_test_code = self.agent.generate_test(prompt=prompt)

            generated_test = self.writer.save(
                repo_path=repo_path,
                source_file=function.file_path,
                function=function,
                test_code=generated_test_code
            )
            generated_tests.append(generated_test)

        state["generated_tests"] = generated_tests
        return state