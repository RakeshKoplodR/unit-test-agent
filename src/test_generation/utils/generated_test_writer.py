from pathlib import Path
from src.test_generation.models import GeneratedTest

class GeneratedTestWriter:

    def save(
        self,
        repo_path,
        source_file,
        function,
        test_code
    ):
        source = Path(source_file)
        test_file_name = f"test_{source.stem}.py"
        output_path = Path(repo_path)/"generated_tests"/test_file_name
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )
        output_path.write_text(
            test_code,
            encoding="utf-8"
        )

        function_id = f"{function.module_name}."f"{function.name}"

        return GeneratedTest(
            function_id=function_id,
            function_name=function.name,
            module_name=function.module_name,
            class_name=function.class_name,
            source_file=function.file_path,
            generated_test_file=str(output_path),
            test_code=test_code
        )