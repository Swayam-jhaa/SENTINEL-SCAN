import os
import httpx
import logging

logger = logging.getLogger(__name__)

# User should set this in environment
WEBHOOK_URL = os.environ.get("SENTINEL_WEBHOOK_URL")

async def send_alert(domain: str, vuln_type: str, severity: str, details: str):
    """Sends a vulnerability alert to Discord/Slack webhook."""
    if not WEBHOOK_URL:
        logger.warning(f"No WEBHOOK_URL configured. Cannot alert for {domain} - {vuln_type}")
        return

    payload = {
        "content": f"🚨 **Vulnerability Detected!** 🚨",
        "embeds": [
            {
                "title": f"[{severity.upper()}] {vuln_type}",
                "description": f"Target: `{domain}`\n\n**Details:**\n```\n{details}\n```",
                "color": 16711680 if severity.lower() in ['high', 'critical'] else 16753920
            }
        ]
    }

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(WEBHOOK_URL, json=payload, timeout=5.0)
            resp.raise_for_status()
            logger.info(f"Alert sent successfully for {domain}")
    except Exception as e:
        logger.error(f"Failed to send webhook alert: {e}")
