from fastapi import APIRouter, HTTPException

from app.models.repo_models import RepoAnalyzeRequest, RepoAnalyzeResponse
from app.services.github_service import clone_repo, extract_repo_name, find_python_files

router = APIRouter(prefix="/repo", tags=["Repository"])


@router.post("/analyze", response_model=RepoAnalyzeResponse)
def analyze_repo(payload: RepoAnalyzeRequest):
    try:
        repo_url = str(payload.repo_url)
        local_repo_path = clone_repo(repo_url)
        python_files = find_python_files(local_repo_path)

        return RepoAnalyzeResponse(
            repo_name=extract_repo_name(repo_url),
            repo_url=repo_url,
            local_path=str(local_repo_path),
            python_files=python_files,
            total_python_files=len(python_files),
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to analyze repository: {str(exc)}")