import os
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, AnyUrl
from dotenv import load_dotenv

from scanner import run_scan
from ai_analyzer import analyze_findings
from report_generator import generate_pdf_report

# Load environment variables  
load_dotenv()

# Configure logging
logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# FastAPI instance
app = FastAPI(title="AI Vulnerability Scanner")

# CORS settings
origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model
class ScanRequest(BaseModel):
    target_url: AnyUrl

@app.post("/scan")
async def scan_site(request: ScanRequest):
    logger.info(f"Starting scan for {request.target_url}")
    try:
        findings = run_scan(str(request.target_url))
        enriched = analyze_findings(findings)
        pdf_path = generate_pdf_report(str(request.target_url), enriched)
        logger.info(f"Scan complete for {request.target_url}, report at {pdf_path}")
        return {"findings": enriched, "report_url": pdf_path}
    except Exception as e:
        logger.exception("Scan failed")
        raise HTTPException(status_code=500, detail=f"Scan error: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True, log_level="info")
