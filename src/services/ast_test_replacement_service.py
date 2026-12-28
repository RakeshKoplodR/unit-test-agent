import ast
import os
import tempfile
import textwrap
import tokenize
from pathlib import Path

class ASTTestReplacementError(Exception):
    pass

class ASTTestReplacementService:

# Rakesh check code

    def replace_test(
        self,
        test_file_path: str,
        test_function_name: str,
        repaired_test_code: str,
        class_name: str | None
    ) -> bool:
        path = Path(test_file_path)

        if not path.is_file():
            raise FileNotFoundError(test_file_path)

        with tokenize.open(path) as file:
            original_source = file.read()
            encoding = file.encoding

        original_tree = ast.parse(original_source)

        target = self._find_target(original_tree, test_function_name, class_name)

        replacement = self._validate_replacement(repaired_test_code, test_function_name, class_name)

        lines = original_source.splitlines(keepends=True)

        start_line = min(
            [target.lineno]
            + [
                decorator.lineno
                for decorator in target.decorator_list
            ]
        )

        end_line = target.end_lineno

        original_indent = self._indentation(
            lines[start_line - 1]
        )

        replacement_lines = replacement.splitlines()

        if class_name:
            replacement_lines = [
                original_indent + line if line.strip() else line
                for line in replacement_lines
            ]

        newline = "\r\n" if "\r\n" in original_source else "\n"

        replacement_source = newline.join(replacement_lines) + newline

        updated_source = (
            "".join(lines[:start_line - 1])
            + replacement_source
            + "".join(lines[end_line:])
        )

        try:
            ast.parse(updated_source)
        except SyntaxError as exc:
            raise ASTTestReplacementError(f"Invalid updated test file: {exc}") from exc

        temporary_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding=encoding,
                newline="",
                dir=path.parent,
                delete=False,
            ) as temporary_file:
                temporary_path = temporary_file.name
                temporary_file.write(updated_source)

            os.chmod(temporary_path, path.stat().st_mode)
            os.replace(temporary_path, path)
        finally:
            if temporary_path and os.path.exists(temporary_path):
                os.unlink(temporary_path)

        return True
        

    def _find_target(
        self,
        tree: ast.Module,
        function_name: str,
        class_name: str | None,
    ):
        if class_name:
            classes = [
                node
                for node in tree.body
                if isinstance(node, ast.ClassDef)
                and node.name == class_name
            ]

            if len(classes) != 1:
                raise ASTTestReplacementError(f"Expected one class named {class_name}")

            nodes = classes[0].body
        else:
            nodes = tree.body

        matches = [
            node
            for node in nodes
            if isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef),
            )
            and node.name == function_name
        ]

        if len(matches) != 1:
            raise ASTTestReplacementError(f"Expected one function named {function_name}," f"found {len(matches)}")

        return matches[0]

    def _validate_replacement(
        self,
        repaired_code: str,
        expected_name: str,
        class_name: str | None,
    ) -> str:
        import textwrap
        source = textwrap.dedent(repaired_code).strip()

        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            raise ASTTestReplacementError(f"Invalid repair syntax: {exc}") from exc

        if len(tree.body) != 1:
            raise ASTTestReplacementError("Repaie must contain exactly one function")

        node = tree.body[0]

        if not isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef),
        ):
            raise ASTTestReplacementError("Repair must be a function")

        if node.name != expected_name:
            raise ASTTestReplacementError(f"Expected {expected_name}, received {node.name}")

        return source

    def get_test_source(
        self,
        test_file_path: str,
        test_function_name: str,
        class_name: str | None = None,
    ) -> str:

        path = Path(test_file_path)

        if not path.is_file():
            raise FileNotFoundError(
            f"Test file not found: {test_file_path}"
        )

        with tokenize.open(path) as file:
            source = file.read()

        try:
            tree = ast.parse(source=source)
        except SyntaxError as exc:
            raise ASTTestReplacementError(
                f"Invalid Python syntax in {path}: {exc}"
            ) from exc

        nodes = tree.body

        if class_name is not None:
            classes = [
                node
                for node in tree.body
                if isinstance(node, ast.ClassDef)
                and node.name == class_name
            ]

            if len(classes) != 1:
                raise ASTTestReplacementError(
                    f"Expected exactly one class {class_name}, "
                    f"found {len(classes)}"
                )

            nodes = classes[0].body

        matches = [
            node
            for node in nodes
            if isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef),
            )
            and node.name == test_function_name
        ]

        if len(matches) != 1:
            raise ASTTestReplacementError(
                f"Expected exactly one test function "
                f"{test_function_name}, found {len(matches)}"
            )

        target = matches[0]

        start_line = min(
            [target.lineno]
            + [
                decorator.lineno
                for decorator in target.decorator_list
            ]
        )

        end_line = target.end_lineno

        lines = source.splitlines(keepends=True)

        function_source = "".join(
            lines[start_line - 1:end_line]
        )

        return textwrap.dedent(function_source).strip()

    @staticmethod
    def _indentation(line: str) -> str:
        return line[:len(line) - len(line.lstrip())]