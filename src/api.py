# src/api.py
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uuid
import os
import json
import shutil
import datetime
from pathlib import Path

# Initialize FastAPI app
app = FastAPI(
    title="Risian API",
    description="Agentic AI for Actuarial Analysis - Backend API",
    version="1.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Lovable frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create runs directory and mount static files
RUNS_DIR = "outputs/runs"
os.makedirs(RUNS_DIR, exist_ok=True)

# Mount static files to serve generated charts and reports
app.mount("/static", StaticFiles(directory="outputs"), name="static")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Risian API is running",
        "version": "1.0.0",
        "status": "healthy",
        "endpoints": [
            "POST /upload - Upload claims data for analysis",
            "GET /status/{run_id} - Check analysis status",
            "GET /results/{run_id} - Get analysis results",
            "GET /download/{run_id} - Download complete analysis package",
            "GET /history - Get all past analyses"
        ]
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.datetime.now().isoformat(),
        "runs_directory": os.path.exists(RUNS_DIR),
        "outputs_directory": os.path.exists("outputs")
    }