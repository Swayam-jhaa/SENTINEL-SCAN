import asyncio
import logging
from .database import init_db, record_asset, record_vulnerability, mark_notified
from modules.enumeration import enumerate_subdomains
from modules.probing import probe_liveness
from modules.vulnerabilities import run_all_scans
from utils.notifier import send_alert

logger = logging.getLogger(__name__)

class ScannerOrchestrator:
    def __init__(self):
        self.probe_queue = asyncio.Queue()
        self.scan_queue = asyncio.Queue()
        self.alert_queue = asyncio.Queue()
        self.is_running = False

    async def producer_recon(self, domain: str):
        logger.info(f"Starting recon for {domain}")
        subdomains = await enumerate_subdomains(domain)
        for sub in subdomains:
            await self.probe_queue.put(sub)
        logger.info(f"Recon finished for {domain}. Found {len(subdomains)} subdomains.")

    async def worker_prober(self):
        while self.is_running or not self.probe_queue.empty():
            try:
                subdomain = await asyncio.wait_for(self.probe_queue.get(), timeout=1.0)
                url = await probe_liveness(subdomain)
                if url:
                    await record_asset(subdomain, is_live=True)
                    await self.scan_queue.put(url)
                else:
                    await record_asset(subdomain, is_live=False)
                self.probe_queue.task_done()
            except asyncio.TimeoutError:
                continue

    async def worker_scanner(self):
        while self.is_running or not self.scan_queue.empty():
            try:
                url = await asyncio.wait_for(self.scan_queue.get(), timeout=1.0)
                findings = await run_all_scans(url)
                domain = url.split("//")[-1].split("/")[0]
                for finding in findings:
                    is_new = await record_vulnerability(
                        domain=domain,
                        vuln_type=finding['type'],
                        severity=finding['severity'],
                        details=finding['details']
                    )
                    if is_new:
                        await self.alert_queue.put((domain, finding))
                self.scan_queue.task_done()
            except asyncio.TimeoutError:
                continue

    async def worker_notifier(self):
        while self.is_running or not self.alert_queue.empty():
            try:
                domain, finding = await asyncio.wait_for(self.alert_queue.get(), timeout=1.0)
                await send_alert(domain, finding['type'], finding['severity'], finding['details'])
                self.alert_queue.task_done()
            except asyncio.TimeoutError:
                continue

    async def run_scan(self, root_domain: str):
        await init_db()
        self.is_running = True
        
        probers = [asyncio.create_task(self.worker_prober()) for _ in range(10)]
        scanners = [asyncio.create_task(self.worker_scanner()) for _ in range(5)]
        notifiers = [asyncio.create_task(self.worker_notifier())]
        
        await self.producer_recon(root_domain)
        
        await self.probe_queue.join()
        await self.scan_queue.join()
        await self.alert_queue.join()
        
        self.is_running = False
        await asyncio.gather(*probers, *scanners, *notifiers)
        logger.info(f"Scan complete for {root_domain}")
