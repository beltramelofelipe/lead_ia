import logging

from langchain_core.tools import tool

logger = logging.getLogger(__name__)


@tool
def send_webhook(channel: str, message: str) -> str:
    """Send notification to sales team via webhook."""
    # In production: Slack/Teams webhook
    logger.info(f"Webhook sent to {channel}: {message[:100]}")
    return f"Notification sent to {channel}"
