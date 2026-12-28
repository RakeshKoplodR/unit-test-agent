from pathlib import Path

class FailureResolver:

    @staticmethod
    def normalize_test_id(test_id: str) -> str:

        parts = test_id.split("::")
        if parts:
            parts[-1] = parts[-1].split("[", 1)[0]

        return "::".join(parts)

    @staticmethod
    def resolve(test_id:str, repo_path: str):
        normalized = FailureResolver.normalize_test_id(test_id=test_id)
        parts = normalized.split("::")
        if len(parts) < 2:
            raise ValueError(f"Invalid pytest test ID: {test_id}")
        relative_file = parts[0]
        function_name = parts[-1]
        class_name = (
            parts[-2]
            if len(parts) >= 3
            else None
        )

        repo_root = Path(repo_path).resolve()
        file_path = (repo_root / relative_file).resolve()

        if not file_path.relative_to(repo_root):
            raise ValueError("Test path escape repository")

        return {
            "test_id": normalized,
            "file_path": str(file_path),
            "function_name": function_name,
            "class_name": class_name,
        }