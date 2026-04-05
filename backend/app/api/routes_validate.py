from pathlib import Path
from fastapi import APIRouter, HTTPException

from app.models.validation_models import RepoValidationRequest, RepoValidationResponse
from app.services.github_service import extract_repo_name, clone_repo
from app.services.parser_service import parse_python_file
from app.services.generation_service import generate_from_parsed_files
from app.services.validation_service import validate_specs

router = APIRouter(prefix="/validate", tags=["Validation"])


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


@router.post("/repo", response_model=RepoValidationResponse)
def validate_repo_artifacts(payload: RepoValidationRequest):
    repo_name, parsed_files = parse_repo_locally(payload.repo_url)
    specs, _docs = generate_from_parsed_files(parsed_files)
    results = validate_specs(specs, parsed_files)

    passed = sum(1 for r in results if r.status == "pass")
    warnings = sum(1 for r in results if r.status == "warning")
    failed = sum(1 for r in results if r.status == "fail")

    return RepoValidationResponse(
        repo_name=repo_name,
        total_items=len(results),
        passed=passed,
        warnings=warnings,
        failed=failed,
        results=results,
    )