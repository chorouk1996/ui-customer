"""API routers module."""
from .chat import router as chat_router
from .customers import router as customers_router

__all__ = ["chat_router", "customers_router"]
