import ast
import textwrap
from pathlib import Path
from typing import Callable
from src.graph.test_record import TestRecord
from src.services.test_generation_service import TestGenerationService

class GenerationService:

    def __init__(self, test_generation_service: TestGenerationService):
        self.test_generation_service = test_generation_service

    def generate(
        self,
        repo_path,
        function_info,
        framework,
    ) -> list:


        inventory = function_info
        generated_tests = self.test_generation_service.generate_tests(
            inventory=inventory,
            framework=framework,
            repo_path=repo_path
        )

        records = []
        repo_root = Path(repo_path).resolve()
        for generated_test in generated_tests:
            source_function_name = generated_test.function_name
            function = inventory.get_function(source_function_name)
            if function is None:
                raise ValueError(
                    f"FunctionInfo not found for "
                    f"{source_function_name}"
                )
            test_file = Path(generated_test.generated_test_file)
            if not test_file.is_absolute():
                test_file = repo_root / test_file
            test_file = test_file.resolve()
            if not test_file.is_relative_to(repo_root):
                raise ValueError("Generated test path is outside repository")
            if not test_file.is_file():
                raise FileNotFoundError(test_file)
            test_code = generated_test.test_code
            tree = ast.parse(textwrap.dedent(test_code))
            test_functions = []
            for node in tree.body:
                if isinstance(
                    node,
                    (ast.FunctionDef, ast.AsyncFunctionDef),
                ) and node.name.startswith("test_"):
                    test_functions.append((node, None))
                elif isinstance(node, ast.ClassDef):
                    class_name = node.name
                    for method in node.body:
                        if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) and method.name.startswith("test_"):
                            test_functions.append((method, class_name))
            if not test_functions:
                raise ValueError(
                    f"No test functions found for {source_function_name}"
                )
            
    
            relative_path = test_file.relative_to(repo_root).as_posix()

            for test_function, class_name in test_functions:
                test_function_name = test_function.name
                if class_name:
                    test_id = f"{relative_path}::{class_name}::{test_function_name}"
                else:
                    test_id = f"{relative_path}::{test_function_name}"
                record = TestRecord(
                    test_id=test_id,
                    file_path=str(test_file),
                    function_name=test_function_name,
                    function_info=function,
                    generated_test=generated_test,
                    class_name=class_name
                )
                records.append(record)
        return records

            