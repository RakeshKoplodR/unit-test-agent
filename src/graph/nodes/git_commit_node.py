from pathlib import Path

from src.graph.agent_state import AgentState
from src.repo_loader.git_utils import GitUtils
from datetime import datetime




class GitCommitNode:

    def __init__(self, repo_path: str):

        self.repo_path = Path(repo_path).resolve()

        self.git = GitUtils(
            str(self.repo_path)
        )

    def _build_result(
        self,
        success=False,
        commit_hash="",
        message="",
        committed_files=None,
        push_success=False,
        error=""
    ):

        return {
            "success": success,
            "commit_hash": commit_hash,
            "message": message,
            "committed_files": committed_files or [],
            "push_success": push_success,
            "error": error
        }

    def commit(self, state: dict):

        branch_created = False
        committed_files = []
        commit_hash = ""
        commit_message = ""

        try:

            # 1. Verify validation status
            validation_result = state.get(
                "validation_result"
            )

            if not validation_result or not validation_result.success:

                return self._build_result(
                    error="Test validation has not passed."
                )

    
            validated_files = self.git.get_validated_test_files(state)

            if not validated_files:

                return self._build_result(
                    error="No validated test files found."
                )

            
            safe_files = []

            for file in validated_files:

                file_path = Path(file)

                if not file_path.is_absolute():
                    file_path = self.repo_path / file_path

                resolved_path = file_path.resolve()

                if not resolved_path.is_relative_to(self.repo_path):

                    raise ValueError(
                        f"Test file is outside repository: {file}"
                    )

                if not resolved_path.is_file():

                    raise FileNotFoundError(
                        f"Test file not found: {file}"
                    )

                safe_files.append(
                    resolved_path.relative_to(
                        self.repo_path
                    ).as_posix()
                )

            safe_files = sorted(set(safe_files))

            if self.git.has_staged_changes():
                raise RuntimeError(
                    "Existing staged changes detected. "
                    "Please resolve them before continuing."
                )

            branch_name = self.git.generate_branch_name()

            remote = state.get("git_remote", "origin")

            self.git.switch_branch("main")

            self.git.fetch_main(remote)

            self.git.update_main(remote)

            self.git.create_new_branch(branch_name)

            self.git.stage_files(safe_files)

            actual_staged_files = sorted(
                self.git.get_staged_files()
            )

            if actual_staged_files != sorted(safe_files):

                raise RuntimeError(
                    "Staged files do not match validated test files."
                )

            commit_message = state.get(
                "commit_message",
                "test: add generated unit test cases"
            )

            self.git.commit(commit_message)

            commit_hash = self.git.get_commit_hash()

            try:

                self.git.push(
                    remote,
                    branch_name
                )

                push_success = True
                push_error = ""

            except Exception as exc:

                push_success = False
                push_error = str(exc)

            return self._build_result(
                success=True,
                commit_hash=commit_hash,
                message=commit_message,
                committed_files=committed_files,
                push_success=push_success,
                error=push_error
            )
            

        except Exception as exc:

            return self._build_result(
                success=False,
                commit_hash=commit_hash,
                message=commit_message,
                committed_files=committed_files,
                push_success=False,
                error=str(exc)
            )


# LangGraph node entry point
def git_commit_node(state: AgentState) -> dict:

    git_node = GitCommitNode(
        repo_path=state["repo_path"]
    )

    result = git_node.commit(state)

    return {
        "git_commit_result": result,
        "workflow_status": (
            "git_completed"
            if result["success"] and result["push_success"]
            else "git_commit_failed"
            if not result["success"]
            else "git_push_failed"
        )
    }