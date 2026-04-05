from pydantic import BaseModel
from typing import List, Optional


class ValidationIssue(BaseModel):
    field: str
    expected: Optional[str] = None
    actual: Optional[str] = None
    message: str


class ValidationItem(BaseModel):
    item_type: str
    file_path: str
    name: str
    class_name: Optional[str] = None
    status: str
    score: float
    issues: List[ValidationIssue]


class RepoValidationRequest(BaseModel):
    repo_url: str


class RepoValidationResponse(BaseModel):
    repo_name: str
    total_items: int
    passed: int
    warnings: int
    failed: int
    results: List[ValidationItem]