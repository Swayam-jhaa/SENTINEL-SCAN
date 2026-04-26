import httpx
import logging

logger = logging.getLogger(__name__)

async def probe_liveness(subdomain: str) -> str | None:
    """Probes if a subdomain is alive over HTTP/HTTPS. Returns the base URL if live."""
    protocols = ['https://', 'http://']
    
    async with httpx.AsyncClient(verify=False, timeout=5.0) as client:
        for proto in protocols:
            url = f"{proto}{subdomain}"
            try:
                resp = await client.get(url, follow_redirects=True)
                if resp.status_code < 400 or resp.status_code in [401, 403]:
                    return url
            except Exception:
                pass
    return None
