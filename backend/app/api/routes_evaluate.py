from pathlib import Path
from fastapi import APIRouter, HTTPException

from app.services.github_service import extract_repo_name, clone_repo
from app.services.parser_service import parse_python_file
from app.services.generation_service import generate_from_parsed_files
from app.services.validation_service import validate_specs
from app.services.evaluation_service import compute_metrics

router = APIRouter(prefix="/evaluate", tags=["Evaluation"])


def parse_repo_locally(repo_url: str):
    repo_name = extract_repo_name(repo_url)

    project_root = Path(__file__).resolve().parents[3]
    repo_path = project_root / "repos" / repo_name

    if not repo_path.exists():
        clone_repo(repo_url)

    python_files = list(repo_path.rglob("*.py"))

    parsed_files = []
    for file_path in python_files:
        try:
            parsed_files.append(parse_python_file(file_path, repo_path))
        except:
            continue

    return repo_name, parsed_files


@router.post("/repo")
def evaluate_repo(payload: dict):
    repo_url = payload["repo_url"]

    repo_name, parsed_files = parse_repo_locally(repo_url)

    specs, _ = generate_from_parsed_files(parsed_files)
    validations = validate_specs(specs, parsed_files)

    metrics = compute_metrics(specs, validations)

    return {
        "repo_name": repo_name,
        "metrics": metrics
    }