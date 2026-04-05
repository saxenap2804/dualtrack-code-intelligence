from pydantic import BaseModel, HttpUrl
from typing import List


class RepoAnalyzeRequest(BaseModel):
    repo_url: HttpUrl


class RepoAnalyzeResponse(BaseModel):
    repo_name: str
    repo_url: str
    local_path: str
    python_files: List[str]
    total_python_files: int