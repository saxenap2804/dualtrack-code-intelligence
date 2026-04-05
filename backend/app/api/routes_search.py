from fastapi import APIRouter
from pydantic import BaseModel

from app.services.retrieval_service import build_index, search

router = APIRouter(prefix="/search", tags=["Search"])


class BuildIndexRequest(BaseModel):
    chunks: list[str]


class SearchRequest(BaseModel):
    query: str


@router.post("/build")
def build(req: BuildIndexRequest):
    build_index(req.chunks)
    return {"status": "index built", "num_chunks": len(req.chunks)}


@router.post("/")
def search_api(req: SearchRequest):
    results = search(req.query)
    return {"results": results}