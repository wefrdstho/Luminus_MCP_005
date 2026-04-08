"""
⚙️ Smart Emergency Response System — FastAPI Main App

Endpoints:
  POST /api/analyze  — Process emergency query
  POST /api/sos      — SOS emergency pipeline
  GET  /             — Serve frontend
"""

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

from agents.orchestrator import process_request, process_sos

app = FastAPI(
    title="Smart Emergency Response System",
    description="Multi-agent emergency classification and response system",
    version="1.0.0"
)

# --- Request Models ---

class AnalyzeRequest(BaseModel):
    input: str
    lat: Optional[float] = None
    lon: Optional[float] = None

class SOSRequest(BaseModel):
    lat: Optional[float] = None
    lon: Optional[float] = None


# --- API Routes ---

@app.post("/api/analyze")
async def analyze_endpoint(req: AnalyzeRequest):
    """Process an emergency query through the full agent pipeline."""
    try:
        result = await process_request(
            user_input=req.input,
            lat=req.lat,
            lon=req.lon
        )
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": str(e)}
        )


@app.post("/api/sos")
async def sos_endpoint(req: SOSRequest):
    """Process an SOS emergency through the fast pipeline."""
    try:
        result = await process_sos(lat=req.lat, lon=req.lon)
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": str(e)}
        )


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "openai_configured": bool(os.getenv("OPENAI_API_KEY")),
        "weather_configured": bool(os.getenv("OPENWEATHER_API_KEY")),
    }


# --- Static Files ---
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def serve_frontend():
    """Serve the main frontend page."""
    return FileResponse("static/index.html")
