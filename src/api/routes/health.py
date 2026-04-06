from datetime import datetime

from fastapi import APIRouter

from src.monitoring.metrics import MetricsCollector

router = APIRouter()
metrics = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    return metrics


@router.get("/health")
async def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "metrics": metrics.get_summary(),
    }
