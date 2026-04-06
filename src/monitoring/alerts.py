import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class AlertRule:
    name: str
    metric: str
    threshold: float
    comparison: str  # "gt" or "lt"

    def evaluate(self, value: float) -> bool:
        if self.comparison == "gt":
            return value > self.threshold
        return value < self.threshold


DEFAULT_RULES = [
    AlertRule(name="high_latency", metric="latency_ms", threshold=5000, comparison="gt"),
    AlertRule(name="high_cost", metric="cost_usd", threshold=0.05, comparison="gt"),
    AlertRule(name="low_score_confidence", metric="confidence", threshold=0.3, comparison="lt"),
]


def check_alerts(metrics: dict) -> list[dict]:
    triggered = []
    for rule in DEFAULT_RULES:
        value = metrics.get(rule.metric)
        if value is not None and rule.evaluate(value):
            alert = {
                "rule": rule.name,
                "metric": rule.metric,
                "value": value,
                "threshold": rule.threshold,
            }
            triggered.append(alert)
            logger.warning(f"Alert triggered: {alert}")
    return triggered
