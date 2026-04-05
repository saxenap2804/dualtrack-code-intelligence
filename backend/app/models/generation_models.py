from pydantic import BaseModel
from typing import List, Optional


class SpecItem(BaseModel):
    item_type: str
    file_path: str
    name: str
    class_name: Optional[str] = None
    parameters: List[str]
    return_type: Optional[str] = None
    is_async: bool
    complexity: int
    docstring: Optional[str] = None


class DocItem(BaseModel):
    item_type: str
    file_path: str
    name: str
    class_name: Optional[str] = None
    content: str


class RepoGenerateRequest(BaseModel):
    repo_url: str


class RepoGenerateResponse(BaseModel):
    repo_name: str
    specs: List[SpecItem]
    docs: List[DocItem]