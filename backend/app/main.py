from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.database import Base, engine, ensure_interaction_schema
from app.routes.interaction_routes import router as interaction_router

Base.metadata.create_all(bind=engine)
ensure_interaction_schema()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Backend for the AI-powered Healthcare HCP Interaction Logger.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interaction_router)


@app.get("/health", tags=["health"])
def health_check() -> dict:
    return {"status": "ok", "service": settings.app_name}
