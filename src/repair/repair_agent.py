import ast
import textwrap
from typing import Any

from src.test_generation.llm.openai_provider import ChatAIProvider
from src.repair.repair_prompt_builder import SYSTEM_PROMPT

class RepairAgent:

    def __init__(self):
        self.model = ChatAIProvider.get_llm()
        
    def repair(
        self,
        function_info: Any,
        generated_test: Any,
        failure_log: str,
        test_function_name: str,
        current_test_code: str | None = None
    ):


        source_code = getattr(
            function_info,
            "source_code",
            None,
        )

        test_code = current_test_code

        if  not test_code:
            test_code = getattr(
                generated_test,
                "test_code",
                "",
            )

        if not source_code:
            raise ValueError(
                "FunctionInfo.source_code is missing"
            )

        if not test_code:
            raise ValueError(
                "FunctionInfo.source_code is missing"
            )


        if not test_function_name:
            test_function_name = self._extract_test_name(
                test_code=test_code
            )

        prompt = f"""
        ORIGINAL SOURCE FUNCTION: {source_code}
        EXISTING FAILED TEST: {test_code}
        EXPECTED TEST FUNCTION NAME: {test_function_name}
        PYTEST FAILURE LOG: {failure_log}
        TASK:
        Repair the failed pytest test function. Return only the complete repaired function definition,
        including it's existing decorators where applicable.
        Do not include imports, explanations or markdown
        """

        response = self.model.invoke(
            [
                ("system", SYSTEM_PROMPT),
                ("human", prompt)
            ]
        )

        if not isinstance(response.content, str):
            raise ValueError(
                "LLM has returned non-test repair output"
            )

        repaired_code = self._clean_response(
            response=response.content
        )

        self._validate_repaired_code(
            repaired_code=repaired_code,
            expected_name=test_function_name,
        )

        # Track token usage
        usage = response.response_metadata.get(
            "token_usage", {}
        )

        prompt_details = usage.get(
            "prompt_tokens_details", {}
        )

        print("Input tokens:",
              usage.get("prompt_tokens", 0))

        print("Output tokens:",
              usage.get("completion_tokens", 0))

        print("Cached tokens:",
              prompt_details.get("cached_tokens", 0))

        return repaired_code


    @staticmethod
    def _clean_response (response: str) -> str:

        code = response.strip()

        if code.startswith("```"):
            lines = code.splitlines()

            if lines[-1].strip() == "```":
                lines = lines [1:-1]

            if lines and lines [0].strip().startswith("```"):
                lines = lines [1:]
                code = "\n".join(lines)

        return textwrap.dedent(code).strip() 

    @staticmethod
    def _extract_test_name(test_code: str) -> str:
        tree = ast.parse(
            textwrap.dedent(test_code)
        )
        
        functions = [
            node
            for node in tree.body
            if isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef),
            )
        ]

        if len(functions) != 1:
            raise ValueError(
                "Expected exaclty one genrated test function"
            )
        return functions[0].name

    @staticmethod
    def _validate_repaired_code(
        repaired_code: str,
        expected_name: str,
    ):
        try:
            tree = ast.parse(repaired_code)
        except SyntaxError as exc:
            raise ValueError(
                f"LLM generated invalid Python code: {exc}"
            ) from exc
        
        if len(tree.body) != 1:
            raise ValueError(
                "Repair must contail exactly on function"
            )
        
        function_node = tree.body[0]

        if not isinstance(
            function_node,
            (ast.FunctionDef, ast.AsyncFunctionDef),
        ):
            raise ValueError(
                "Repair output must be a python function"
            )

        if function_node.name != expected_name:
            raise ValueError(
                f"Expected function {expected_name}, "
                f"received {function_node.name}"
            )

        for node in ast.walk(function_node):
            if isinstance(node, ast.Call):
                if(
                    isinstance(node.func, ast.Attribute)
                    and node.func.attr in ("skip", "xfail")
                ):
                    raise ValueError(
                        "Repair cannot introduce skip/xfail calls"
                    )

            if isinstance(node, ast.Assert):
                if isinstance(node.test, ast.Constant):
                    if node.test.value is True:
                        raise ValueError(
                            "Repair can not use assert True"
                        )