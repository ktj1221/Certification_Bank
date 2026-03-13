from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.contents import router as contents_router
from app.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="스마트자격마스터 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(contents_router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/health/ai")
def ai_health_check():
    from app.services.ai_service import ai_service
    from app.core.config import settings
    available = ai_service.is_available()
    return {
        "status": "ok" if available else "unavailable",
        "provider": settings.AI_PROVIDER,
        "model": {
            "ollama": settings.OLLAMA_MODEL,
            "gemini": settings.GEMINI_MODEL,
            "openai": settings.OPENAI_MODEL,
            "claude": settings.CLAUDE_MODEL,
        }.get(settings.AI_PROVIDER, "unknown"),
    }
