from .start import router as start_router
from .training import router as training_router
from .stats import router as stats_router

__all__ = ["start_router", "training_router", "stats_router"]
