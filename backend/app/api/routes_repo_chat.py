from pathlib import Path
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException

from app.services.github_service import extract_repo_name, clone_repo
from app.services.parser_service import parse_python_file
from app.services.chunking_service import build_chunks_from_parsed_files
from app.services.retrieval_service import build_index, search
from app.services.llm_service import answer_with_llm

router = APIRouter(prefix="/repo-chat", tags=["Repo Chat"])


class RepoChatRequest(BaseModel):
    repo_url: str
    question: str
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


@router.post("/")
def chat_with_repo(payload: RepoChatRequest):
    repo_name, parsed_files = parse_repo_locally(payload.repo_url)
    chunks = build_chunks_from_parsed_files(parsed_files)
    build_index(chunks)

    retrieved_chunks = search(payload.question, top_k=payload.top_k)
    answer = answer_with_llm(payload.question, retrieved_chunks)

    return {
        "repo_name": repo_name,
        "question": payload.question,
        "answer": answer,
        "sources": retrieved_chunks,
    }