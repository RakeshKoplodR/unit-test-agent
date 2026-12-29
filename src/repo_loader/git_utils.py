import subprocess
from pathlib import Path

from src.graph.agent_state import AgentState
from datetime import datetime


class GitUtils:

    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path).resolve()

        self._run("rev-parse", "--show-toplevel")

    def _run(self, *args):

        result = subprocess.run(
            ["git", *args],
            cwd=self.repo_path,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.strip() or result.stdout.strip()
            )

        return result.stdout.strip()

    def get_working_changes(self):

        output = self._run(
            "status",
            "--short"
        )

        return output.splitlines() if output else []

    def get_staged_files(self):

        output = self._run(
            "diff",
            "--cached",
            "--name-only"
        )

        return output.splitlines() if output else []

    def fetch_main(self, remote="origin"):

        self._run(
            "fetch",
            remote,
            "main"
        )

    def switch_branch(self, branch_name):

        self._run(
            "switch",
            branch_name
        )

    def create_new_branch(self, branch_name: str):

        self._run(
            "switch",
            "-c",
            branch_name
        )

    def update_main(self, remote="origin"):

        self._run(
            "merge",
            "--ff-only",
            f"{remote}/main"
        )

    def stage_files(self, files: list[str]):

        if not files:
            raise RuntimeError(
                "No files available for staging."
            )

        self._run(
            "add",
            "--",
            *files
        )

    def get_commit_hash(self):

        return self._run(
            "rev-parse",
            "HEAD"
        )

    def commit(self, message: str):

        self._run(
            "commit",
            "-m",
            message
        )

    def push(self, remote: str, branch_name: str):

        self._run(
            "push",
            "--set-upstream",
            remote,
            f"HEAD:refs/heads/{branch_name}"
        )

    def has_staged_changes(self):

        result = subprocess.run(
            ["git", "diff", "--cached", "--quiet"],
            cwd=self.repo_path,
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            return False

        if result.returncode == 1:
            return True

        raise RuntimeError(
            result.stderr.strip() or "Git verification failed."
        )

    def get_current_branch(self):

        return self._run(
            "branch",
            "--show-current"
        )

    def fetch_branch(self, remote: str, branch_name: str):

        self._run(
            "fetch",
            remote,
            f"refs/heads/{branch_name}:refs/remotes/{remote}/{branch_name}"
        )

    def is_rebase_in_progress(self) -> bool:

        result = subprocess.run(
            ["git", "rev-parse", "--git-path", "rebase-merge"],
            cwd=self.repo_path,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            return False

        rebase_path = Path(
            result.stdout.strip()
        )

        if not rebase_path.is_absolute():
            rebase_path = self.repo_path / rebase_path

        return rebase_path.exists()

    def rebase_branch(self, remote: str, branch_name: str):

        remote_tracking_branch = (
            f"refs/remotes/{remote}/{branch_name}"
        )

        self._run(
            "rebase",
            remote_tracking_branch
        )

    def remote_branch_exists(
        self,
        remote: str,
        branch_name: str
    ) -> bool:

        result = subprocess.run(
            [
                "git",
                "ls-remote",
                "--heads",
                remote,
                f"refs/heads/{branch_name}"
            ],
            cwd=self.repo_path,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.strip()
            )

        return bool(result.stdout.strip())

    def abort_rebase(self):

        if self.is_rebase_in_progress():
            self._run("rebase", "--abort")

    def generate_branch_name(self):

        timestamp = datetime.now().strftime(
            "%Y%m%d-%H%M%S-%f"
        )

        return f"feature/generated-tests-{timestamp}"

    def get_validated_test_files(self, state: AgentState) -> list[str]:

        generated_tests = state.get("generated_tests", [])

        validation_result = state.get("validation_result")

        failed_test_ids = state.get("failed_test_ids", [])

        if not validation_result:
            return []

        # Overall validation must pass
        if not validation_result.success:
            return []

        # Identify corresponding test files
        validated_files = set()

        for test in generated_tests:

            if test.test_id not in failed_test_ids:

                if test.file_path:
                    validated_files.add(test.file_path)

        return sorted(validated_files)