from pathlib import Path
from fastapi import APIRouter, HTTPException

from app.models.parse_models import RepoParseRequest, RepoParseResponse
from app.services.github_service import extract_repo_name, clone_repo
from app.services.parser_service import parse_python_file

router = APIRouter(prefix="/parse", tags=["Parsing"])


@router.post("/repo", response_model=RepoParseResponse)
def parse_repo(payload: RepoParseRequest):
    try:
        repo_url = payload.repo_url
        repo_name = extract_repo_name(repo_url)

        project_root = Path(__file__).resolve().parents[3]
        repo_path = project_root / "repos" / repo_name

        # Auto-clone if missing
        if not repo_path.exists():
            clone_repo(repo_url)

        if not repo_path.exists():
            raise HTTPException(
                status_code=404,
                detail="Repository could not be cloned or found locally.",
            )

        python_files = list(repo_path.rglob("*.py"))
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

        filtered_files = []
        for file_path in python_files:
            if any(part in ignored_dirs for part in file_path.parts):
                continue
            filtered_files.append(file_path)

        parsed_files = []
        for file_path in filtered_files:
            try:
                parsed_files.append(parse_python_file(file_path, repo_path))
            except Exception:
                continue

        return RepoParseResponse(
            repo_name=repo_name,
            total_files_parsed=len(parsed_files),
            parsed_files=parsed_files,
        )

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to parse repository: {str(exc)}"
        )