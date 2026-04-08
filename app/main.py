"""
Application factory.
Wires together routes, middleware, startup events, and static files.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.api.v1.endpoints.views import router as views_router
from app.core.config import get_settings
from app.db.init_db import init_db, seed_demo_data

settings = get_settings()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Billing System",
        version="1.0.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
    )

    # Static files
    app.mount("/static", StaticFiles(directory="app/static"), name="static")

    # Routers
    app.include_router(api_router)
    app.include_router(views_router)  # HTML pages at root

    @app.on_event("startup")
    def on_startup() -> None:
        init_db()
        seed_demo_data()

    return app


app = create_app()