"""FastAPI entrypoint for Manhwa Recap Studio."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.project_routes import router as project_router
from app.api.render_routes import router as render_router
from app.api.scene_routes import router as scene_router
from app.core.config import get_settings

settings = get_settings()
app = FastAPI(title=settings.app_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(project_router)
app.include_router(scene_router)
app.include_router(render_router)


@app.get("/health")
def health_check():
    """Basic health endpoint for deployment checks."""
    return {"status": "ok", "app": settings.app_name}
