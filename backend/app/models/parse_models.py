from pydantic import BaseModel
from typing import List, Optional


class FunctionInfo(BaseModel):
    name: str
    parameters: List[str]
    return_type: Optional[str] = None
    docstring: Optional[str] = None
    is_async: bool = False
    complexity: int = 1


class ClassInfo(BaseModel):
    name: str
    docstring: Optional[str] = None
    methods: List[FunctionInfo]


class FileParseInfo(BaseModel):
    file_path: str
    imports: List[str]
    functions: List[FunctionInfo]
    classes: List[ClassInfo]


class RepoParseRequest(BaseModel):
    repo_url: str


class RepoParseResponse(BaseModel):
    repo_name: str
    total_files_parsed: int
    parsed_files: List[FileParseInfo]