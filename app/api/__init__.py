"""API module."""

from app.api.routes import router as loan_router
from app.api.health import router as health_router

__all__ = ["loan_router", "health_router"]
