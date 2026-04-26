from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
from core.scanner import ScannerOrchestrator
from core.database import init_db
import aiosqlite

app = FastAPI(title="Sentinel-Scan API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScanRequest(BaseModel):
    domain: str

@app.on_event("startup")
async def startup():
    await init_db()

@app.post("/api/scan")
async def start_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    orchestrator = ScannerOrchestrator()
    background_tasks.add_task(orchestrator.run_scan, request.domain)
    return {"message": f"Scan started for {request.domain}", "status": "running"}

@app.get("/api/results")
async def get_results():
    async with aiosqlite.connect("sentinel.db") as db:
        db.row_factory = aiosqlite.Row
        
        assets_cursor = await db.execute("SELECT * FROM assets")
        assets = [dict(row) for row in await assets_cursor.fetchall()]
        
        vulns_cursor = await db.execute("SELECT * FROM vulnerabilities")
        vulns = [dict(row) for row in await vulns_cursor.fetchall()]
        
    return {"assets": assets, "vulnerabilities": vulns}
