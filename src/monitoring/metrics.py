import logging
import statistics
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime

from src.config.models import MODEL_COSTS

logger = logging.getLogger(__name__)


@dataclass
class RequestMetric:
    timestamp: str
    latency_ms: float
    tokens_used: int
    cost_usd: float
    model: str
    score: float


class MetricsCollector:
    def __init__(self, max_history: int = 10000):
        self.history: deque[RequestMetric] = deque(maxlen=max_history)
        self.alerts: list[dict] = []

    def track_request(
        self,
        latency_ms: float,
        tokens_used: int,
        model: str,
        score: float = 0,
    ):
        cost = tokens_used * MODEL_COSTS.get(model, 0.000001)
        metric = RequestMetric(
            timestamp=datetime.now().isoformat(),
            latency_ms=latency_ms,
            tokens_used=tokens_used,
            cost_usd=cost,
            model=model,
            score=score,
        )
        self.history.append(metric)
        self._check_alerts(metric)

    def _check_alerts(self, metric: RequestMetric):
        if metric.latency_ms > 5000:
            alert = {
                "type": "HIGH_LATENCY",
                "value": metric.latency_ms,
                "threshold": 5000,
                "timestamp": metric.timestamp,
            }
            self.alerts.append(alert)
            logger.warning(f"ALERT: {alert}")

        if metric.cost_usd > 0.05:
            alert = {
                "type": "HIGH_COST",
                "value": metric.cost_usd,
                "threshold": 0.05,
                "timestamp": metric.timestamp,
            }
            self.alerts.append(alert)
            logger.warning(f"ALERT: {alert}")

    def get_summary(self) -> dict:
        if not self.history:
            return {"status": "no_data"}

        latencies = [m.latency_ms for m in self.history]
        costs = [m.cost_usd for m in self.history]
        tokens = [m.tokens_used for m in self.history]

        return {
            "total_requests": len(self.history),
            "latency": {
                "avg_ms": round(statistics.mean(latencies), 2),
                "p50_ms": round(statistics.median(latencies), 2),
                "p95_ms": round(
                    sorted(latencies)[int(len(latencies) * 0.95)], 2
                ) if len(latencies) > 1 else latencies[0],
                "max_ms": round(max(latencies), 2),
            },
            "cost": {
                "total_usd": round(sum(costs), 4),
                "avg_per_request_usd": round(statistics.mean(costs), 6),
                "projected_daily_usd": round(statistics.mean(costs) * 1000, 2),
            },
            "tokens": {
                "total": sum(tokens),
                "avg_per_request": round(statistics.mean(tokens)),
            },
            "recent_alerts": self.alerts[-5:],
        }
