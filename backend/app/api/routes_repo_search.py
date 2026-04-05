from pathlib import Path
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException

from app.models.parse_models import RepoParseRequest
from app.services.github_service import extract_repo_name, clone_repo
from app.services.parser_service import parse_python_file
from app.services.chunking_service import build_chunks_from_parsed_files
from app.services.retrieval_service import build_index, search

router = APIRouter(prefix="/repo-search", tags=["Repo Search"])


class RepoSearchRequest(BaseModel):
    repo_url: str
    query: str
    top_k: int = 5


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


@router.post("/build")
def build_repo_index(payload: RepoParseRequest):
    repo_name, parsed_files = parse_repo_locally(payload.repo_url)
    chunks = build_chunks_from_parsed_files(parsed_files)
    build_index(chunks)

    return {
        "status": "repo index built",
        "repo_name": repo_name,
        "num_files": len(parsed_files),
        "num_chunks": len(chunks),
    }


@router.post("/")
def search_repo(payload: RepoSearchRequest):
    repo_name, parsed_files = parse_repo_locally(payload.repo_url)
    chunks = build_chunks_from_parsed_files(parsed_files)
    build_index(chunks)

    results = search(payload.query, top_k=payload.top_k)

    return {
        "repo_name": repo_name,
        "query": payload.query,
        "num_files": len(parsed_files),
        "num_chunks": len(chunks),
        "results": results,
    }