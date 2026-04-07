from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_repo import router as repo_router
from app.api.routes_parse import router as parse_router
from app.api.routes_search import router as search_router
from app.api.routes_repo_search import router as repo_search_router
from app.api.routes_repo_chat import router as repo_chat_router
from app.api.routes_generate import router as generate_router
from app.api.routes_validate import router as validate_router
from app.api.routes_evaluate import router as evaluate_router


app = FastAPI(title="DualTrack Code Intelligence API")

# ✅ IMPORTANT: Replace with your actual Vercel frontend URL
origins = [
    "http://localhost:3000",
    "https://dualtrack-code-intelligence.vercel.app",
]

# ✅ Correct CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # 🔥 FIXED (was "*")
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Routes
app.include_router(repo_router)
app.include_router(parse_router)
app.include_router(search_router)
app.include_router(repo_search_router)
app.include_router(repo_chat_router)
app.include_router(generate_router)
app.include_router(validate_router)
app.include_router(evaluate_router)


# ✅ Root
@app.get("/")
def root():
    return {"message": "DualTrack backend is running"}


# ✅ Health check
@app.get("/health")
def health_check():
    return {"status": "ok"}