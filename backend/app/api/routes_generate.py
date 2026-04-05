from pathlib import Path
from fastapi import APIRouter, HTTPException

from app.models.generation_models import RepoGenerateRequest, RepoGenerateResponse
from app.services.github_service import extract_repo_name, clone_repo
from app.services.parser_service import parse_python_file
from app.services.generation_service import generate_from_parsed_files

router = APIRouter(prefix="/generate", tags=["Generation"])


def parse_repo_locally(repo_url: str):
    repo_name = extract_repo_name(repo_url)

    project_root = Path(__file__).resolve().parents[3]
    repo_path = project_root / "repos" / repo_name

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

    return repo_name, parsed_files


@router.post("/repo", response_model=RepoGenerateResponse)
def generate_repo_artifacts(payload: RepoGenerateRequest):
    repo_name, parsed_files = parse_repo_locally(payload.repo_url)
    specs, docs = generate_from_parsed_files(parsed_files)

    return RepoGenerateResponse(
        repo_name=repo_name,
        specs=specs,
        docs=docs,
    )