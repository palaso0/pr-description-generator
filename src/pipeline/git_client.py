import subprocess
import tempfile
from pathlib import Path
from typing import Optional


class GitClient:
    def __init__(self, repo_path: Optional[str] = None):
        self.repo_path = Path(repo_path).resolve() if repo_path else Path.cwd()

    def get_diff(self, base_branch: str = "main", head_branch: Optional[str] = None) -> str:
        try:
            cmd = ["git", "-C", str(self.repo_path), "diff", f"{base_branch}...{head_branch or 'HEAD'}"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode != 0:
                cmd_fallback = ["git", "-C", str(self.repo_path), "diff", base_branch]
                result = subprocess.run(cmd_fallback, capture_output=True, text=True, timeout=30)
            return result.stdout if result.returncode == 0 else ""
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return ""

    def get_changed_files(self, base_branch: str = "main") -> list[str]:
        try:
            cmd = ["git", "-C", str(self.repo_path), "diff", base_branch, "--name-only"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return [f for f in result.stdout.splitlines() if f] if result.returncode == 0 else []
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return []

    def get_commit_messages(self, base_branch: str = "main", max_count: int = 10) -> list[str]:
        try:
            cmd = ["git", "-C", str(self.repo_path), "log", f"{base_branch}..HEAD", f"--max-count={max_count}", "--format=%s"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return [m for m in result.stdout.splitlines() if m] if result.returncode == 0 else []
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return []
