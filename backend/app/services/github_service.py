import os
import shutil
from pathlib import Path
from git import Repo


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPOS_DIR = PROJECT_ROOT / "repos"


def extract_repo_name(repo_url: str) -> str:
    """
    Extracts repository name from a GitHub URL.
    Example: https://github.com/user/repo -> repo
    """
    repo_name = repo_url.rstrip("/").split("/")[-1]
    if repo_name.endswith(".git"):
        repo_name = repo_name[:-4]
    return repo_name


def clone_repo(repo_url: str) -> Path:
    REPOS_DIR.mkdir(parents=True, exist_ok=True)

    repo_name = extract_repo_name(repo_url)
    local_repo_path = REPOS_DIR / repo_name

    if local_repo_path.exists():
        return local_repo_path

    Repo.clone_from(repo_url, local_repo_path)
    return local_repo_path
def find_python_files(repo_path: Path) -> list[str]:
    """
    Recursively finds all .py files in the cloned repository.
    Returns relative paths.
    """
    python_files = []

    ignored_dirs = {
        ".git",
        "__pycache__",
        "venv",
        ".venv",
        "env",
        ".env",
        "node_modules",
        "dist",
        "build",
        ".next",
        ".idea",
        ".vscode",
    }

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in ignored_dirs]

        for file_name in files:
            if file_name.endswith(".py"):
                full_path = Path(root) / file_name
                relative_path = full_path.relative_to(repo_path)
                python_files.append(str(relative_path).replace("\\", "/"))

    python_files.sort()
    return python_files