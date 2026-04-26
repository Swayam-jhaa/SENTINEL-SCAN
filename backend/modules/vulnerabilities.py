import httpx
import logging

logger = logging.getLogger(__name__)

SECRET_FILES = [
    "/.env",
    "/.git/config",
    "/docker-compose.yml",
    "/phpinfo.php"
]

TAKEOVER_FINGERPRINTS = {
    "NoSuchBucket": "AWS S3",
    "There isn't a GitHub Pages site here.": "GitHub Pages",
    "project not found": "Heroku"
}

async def scan_secrets(url: str) -> list[dict]:
    results = []
    async with httpx.AsyncClient(verify=False, timeout=5.0) as client:
        for f in SECRET_FILES:
            target = f"{url.rstrip('/')}{f}"
            try:
                resp = await client.get(target, follow_redirects=False)
                if resp.status_code == 200:
                    content = resp.text.lower()
                    # Basic anti-false-positive: ignore HTML pages returned as 200 OK
                    if "<html" not in content[:100] and "<body" not in content[:100]:
                        results.append({
                            "type": "Secret Leakage",
                            "severity": "High",
                            "details": f"Found sensitive file: {target}"
                        })
            except Exception:
                pass
    return results

async def scan_takeover(url: str) -> list[dict]:
    results = []
    try:
        async with httpx.AsyncClient(verify=False, timeout=5.0) as client:
            resp = await client.get(url)
            for fingerprint, provider in TAKEOVER_FINGERPRINTS.items():
                if fingerprint in resp.text:
                    results.append({
                        "type": "Subdomain Takeover",
                        "severity": "Critical",
                        "details": f"Possible dangling CNAME pointing to {provider} at {url}"
                    })
    except Exception:
        pass
    return results

async def scan_headers(url: str) -> list[dict]:
    results = []
    try:
        async with httpx.AsyncClient(verify=False, timeout=5.0) as client:
            resp = await client.get(url)
            headers = resp.headers
            missing = []
            if 'content-security-policy' not in headers:
                missing.append("Content-Security-Policy")
            if 'x-frame-options' not in headers:
                missing.append("X-Frame-Options")
                
            if missing:
                results.append({
                    "type": "Missing Security Headers",
                    "severity": "Low",
                    "details": f"Missing headers on {url}: {', '.join(missing)}"
                })
    except Exception:
        pass
    return results

async def run_all_scans(url: str) -> list[dict]:
    """Runs all vulnerability checks for a given URL and returns findings."""
    all_findings = []
    all_findings.extend(await scan_secrets(url))
    all_findings.extend(await scan_takeover(url))
    all_findings.extend(await scan_headers(url))
    return all_findings
