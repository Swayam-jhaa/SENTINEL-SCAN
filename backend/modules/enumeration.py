import httpx
import logging

logger = logging.getLogger(__name__)

async def enumerate_subdomains(domain: str) -> set[str]:
    """Passive subdomain enumeration using crt.sh."""
    subdomains = set()
    url = f"https://crt.sh/?q=%.{domain}&output=json"
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=10.0)
            if resp.status_code == 200:
                data = resp.json()
                for entry in data:
                    name_value = entry.get('name_value', '')
                    for sub in name_value.split('\n'):
                        sub = sub.strip().lower()
                        if not sub.startswith('*') and sub.endswith(domain):
                            subdomains.add(sub)
    except Exception as e:
        logger.error(f"Enumeration failed for {domain}: {e}")
    
    return subdomains
