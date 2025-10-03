# src/api.py
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
import uuid
import os
import json
import shutil
import datetime
import traceback
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Risian API",
    description="Agentic AI for Actuarial Analysis - Backend API",
    version="1.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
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

# =============================================================================
# RUN MANAGER HELPERS
# =============================================================================

def generate_run_id() -> str:
    """Generate a unique run ID with timestamp and UUID"""
    timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    short_uuid = str(uuid.uuid4())[:8]
    return f"{timestamp}-{short_uuid}"

def make_run_dir(run_id: str) -> str:
    """Create and return the directory path for a run"""
    run_dir = os.path.join(RUNS_DIR, run_id)
    os.makedirs(run_dir, exist_ok=True)
    return run_dir

def get_status_path(run_id: str) -> str:
    """Get the path to the status.json file for a run"""
    return os.path.join(RUNS_DIR, run_id, "status.json")

def get_log_path(run_id: str) -> str:
    """Get the path to the log.txt file for a run"""
    return os.path.join(RUNS_DIR, run_id, "log.txt")

def write_status(run_id: str, status_dict: dict):
    """Write status information to status.json"""
    status_path = get_status_path(run_id)
    with open(status_path, 'w') as f:
        json.dump(status_dict, f, indent=2, default=str)

def read_status(run_id: str) -> dict:
    """Read status information from status.json"""
    status_path = get_status_path(run_id)
    if not os.path.exists(status_path):
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    
    with open(status_path, 'r') as f:
        return json.load(f)

def append_log(run_id: str, message: str):
    """Append a timestamped message to the log file"""
    log_path = get_log_path(run_id)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {message}\n"
    
    with open(log_path, 'a') as f:
        f.write(log_entry)

def read_log_tail(run_id: str, lines: int = 20) -> list:
    """Read the last N lines from the log file"""
    log_path = get_log_path(run_id)
    if not os.path.exists(log_path):
        return []
    
    with open(log_path, 'r') as f:
        all_lines = f.readlines()
        return [line.strip() for line in all_lines[-lines:]]

def get_runs_index_path() -> str:
    """Get the path to the runs index file"""
    return os.path.join(RUNS_DIR, "runs_index.json")

def update_runs_index(run_id: str, status_data: dict):
    """Update the runs index with run metadata"""
    index_path = get_runs_index_path()
    
    # Read existing index
    if os.path.exists(index_path):
        with open(index_path, 'r') as f:
            runs_index = json.load(f)
    else:
        runs_index = []
    
    # Update or add run entry
    run_entry = {
        "run_id": run_id,
        "timestamp": status_data.get("started_at"),
        "filename": status_data.get("filename"),
        "status": status_data.get("status"),
        "model": status_data.get("model"),
        "total_reserves": status_data.get("total_reserves"),
        "finished_at": status_data.get("finished_at")
    }
    
    # Remove existing entry if it exists
    runs_index = [r for r in runs_index if r["run_id"] != run_id]
    
    # Add updated entry
    runs_index.append(run_entry)
    
    # Sort by timestamp (newest first)
    runs_index.sort(key=lambda x: x["timestamp"] or "0000", reverse=True)
    
    # Write back to file
    with open(index_path, 'w') as f:
        json.dump(runs_index, f, indent=2)

def initialize_run(run_id: str, filename: str) -> dict:
    """Initialize a new run with basic status"""
    status = {
        "run_id": run_id,
        "status": "running",
        "progress": "Initializing analysis",
        "started_at": datetime.datetime.now().isoformat(),
        "finished_at": None,
        "filename": filename,
        "model": None,
        "error": None,
        "total_reserves": None,
        "explanation": None
    }
    
    make_run_dir(run_id)
    write_status(run_id, status)
    append_log(run_id, f"🚀 Started analysis for file: {filename}")
    
    # Update runs index
    update_runs_index(run_id, status)
    
    return status

# =============================================================================
# BACKGROUND TASK EXECUTOR
# =============================================================================

from concurrent.futures import ThreadPoolExecutor
import aiofiles

# Thread pool for background tasks
executor = ThreadPoolExecutor(max_workers=2)

# =============================================================================
# API ENDPOINTS
# =============================================================================

@app.post("/upload")
async def upload_claims_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    run_name: str = None
):
    """
    Upload a claims CSV file and start actuarial analysis
    """
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    # Generate unique run ID
    run_id = generate_run_id()
    
    # Initialize run
    display_name = run_name if run_name else file.filename
    status = initialize_run(run_id, display_name)
    
    try:
        # Save uploaded file
        run_dir = make_run_dir(run_id)
        file_path = os.path.join(run_dir, "input.csv")
        
        # Use aiofiles for async file writing
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        append_log(run_id, f"📁 File uploaded: {file.filename} ({len(content)} bytes)")
        
        # Update status
        status["progress"] = "File uploaded, starting analysis"
        write_status(run_id, status)
        
        # Start background analysis (we'll implement this next)
        background_tasks.add_task(run_pipeline_wrapper, run_id, file_path)
        
        return {
            "run_id": run_id,
            "status": "started",
            "message": f"Analysis started for {file.filename}",
            "filename": file.filename
        }
        
    except Exception as e:
        # Handle upload errors
        error_msg = f"Failed to upload file: {str(e)}"
        append_log(run_id, f"❌ {error_msg}")
        
        status["status"] = "failed"
        status["error"] = error_msg
        status["finished_at"] = datetime.datetime.now().isoformat()
        write_status(run_id, status)
        
        raise HTTPException(status_code=500, detail=error_msg)

# =============================================================================
# BACKGROUND PIPELINE RUNNER
# =============================================================================

def run_pipeline_wrapper(run_id: str, input_csv_path: str):
    """
    Background task wrapper for running the actuarial analysis pipeline
    """
    try:
        append_log(run_id, "🔍 Starting data inspection...")
        
        # Update progress - Data loading
        status = read_status(run_id)
        status["progress"] = "Loading and inspecting data"
        write_status(run_id, status)
        
        # Import our existing agent (with dynamic import to avoid startup issues)
        from src.agent import run_pipeline
        from src.data_tools import read_data, clean_data
        
        append_log(run_id, "📊 Reading uploaded data file...")
        
        # Read and validate the data
        df = read_data(input_csv_path)
        append_log(run_id, f"📋 Data loaded: {len(df)} records, {df.shape[1]} columns")
        
        # Update progress - Data cleaning
        status["progress"] = "Cleaning and validating data"
        write_status(run_id, status)
        append_log(run_id, "🧹 Cleaning data...")
        
        df_clean = clean_data(df)
        
        # Update progress - Model selection
        status["progress"] = "AI is selecting optimal model"
        write_status(run_id, status)
        append_log(run_id, "🤖 AI model selection in progress...")
        
        # Create a custom output directory for this run
        run_dir = os.path.join(RUNS_DIR, run_id)
        
        # Copy input file to temporary location for our agent
        temp_input = os.path.join(run_dir, "temp_input.csv")
        shutil.copy2(input_csv_path, temp_input)
        
        # Update progress - Running analysis
        status["progress"] = "Running actuarial analysis"
        write_status(run_id, status)
        append_log(run_id, "📐 Building claims triangle and calculating reserves...")
        
        # Check for mock mode
        mock_mode = os.getenv("RISIAN_MOCK_LLM", "0") == "1"
        if mock_mode:
            append_log(run_id, "🎭 Running in mock LLM mode")
            # Temporarily clear OpenAI key to force mock mode
            original_key = os.environ.get("OPENAI_API_KEY")
            if original_key:
                os.environ.pop("OPENAI_API_KEY", None)
        
        # Run the pipeline (we'll need to modify this to use custom output dir)
        # For now, run it and then copy outputs
        results = run_pipeline(temp_input)
        
        # Restore OpenAI key if it was cleared
        if mock_mode and original_key:
            os.environ["OPENAI_API_KEY"] = original_key
        
        # Move generated outputs to run directory
        output_files = [
            "triangle.png",
            "reserves.png", 
            "development_factors.png",
            "summary_table.png"
        ]
        
        for output_file in output_files:
            src = os.path.join("outputs", output_file)
            dst = os.path.join(run_dir, output_file)
            if os.path.exists(src):
                shutil.copy2(src, dst)
                append_log(run_id, f"📊 Generated: {output_file}")
        
        # Copy the explanation file (find the latest one)
        explanation_files = [f for f in os.listdir("outputs") if f.startswith("explanation_")]
        if explanation_files:
            latest_explanation = max(explanation_files)
            src = os.path.join("outputs", latest_explanation)
            dst = os.path.join(run_dir, "explanation.txt")
            shutil.copy2(src, dst)
            append_log(run_id, "📝 Generated executive summary")
        
        # Update final status
        status["status"] = "completed"
        status["progress"] = "Analysis completed successfully"
        status["finished_at"] = datetime.datetime.now().isoformat()
        status["model"] = "CHAINLADDER"
        status["total_reserves"] = float(results["total_reserves"])
        
        # Read explanation for status
        explanation_path = os.path.join(run_dir, "explanation.txt")
        if os.path.exists(explanation_path):
            with open(explanation_path, 'r') as f:
                explanation_content = f.read()
                # Extract just the executive summary part
                if "EXECUTIVE SUMMARY" in explanation_content:
                    summary_start = explanation_content.find("EXECUTIVE SUMMARY")
                    summary_end = explanation_content.find("=" * 50, summary_start + 1)
                    if summary_end > summary_start:
                        status["explanation"] = explanation_content[summary_start:summary_end].strip()
        
        write_status(run_id, status)
        
        # Update runs index
        update_runs_index(run_id, status)
        
        # Create results.json for the frontend
        cum_triangle = results["triangle"]
        factors = results["factors"]
        reserves = results["reserves"]
        
        results_data = {
            "run_id": run_id,
            "model": "CHAINLADDER",
            "reason": "Standard chain-ladder method suitable for traditional triangle data",
            "total_reserves": float(results["total_reserves"]),
            "ultimate_claims": float(results["ultimates"].sum()),
            "reserve_ratio": float((results["total_reserves"] / results["ultimates"].sum()) * 100),
            "explanation": status.get("explanation", "Analysis completed successfully"),
            "plots": {
                "triangle": f"/static/runs/{run_id}/triangle.png",
                "reserves": f"/static/runs/{run_id}/reserves.png",
                "development_factors": f"/static/runs/{run_id}/development_factors.png",
                "summary_table": f"/static/runs/{run_id}/summary_table.png"
            },
            "metrics": {
                "accident_years": sorted(list(map(int, cum_triangle.index.tolist()))),
                "development_periods": list(range(cum_triangle.shape[1])),
                "development_factors": [float(f) for f in factors],
                "triangle_shape": {
                    "rows": cum_triangle.shape[0],
                    "columns": cum_triangle.shape[1]
                },
                "reserves_by_year": {
                    str(year): float(reserve) 
                    for year, reserve in zip(reserves.index, reserves.values)
                }
            }
        }
        
        results_path = os.path.join(run_dir, "results.json")
        with open(results_path, 'w') as f:
            json.dump(results_data, f, indent=2)
        
        append_log(run_id, f"✅ Analysis completed! Total reserves: ${results['total_reserves']:,.0f}")
        
        # Clean up temporary file
        if os.path.exists(temp_input):
            os.remove(temp_input)
            
    except Exception as e:
        # Handle errors in the pipeline
        error_msg = f"Analysis failed: {str(e)}"
        append_log(run_id, f"❌ {error_msg}")
        
        status = read_status(run_id)
        status["status"] = "failed"
        status["progress"] = "Analysis failed"
        status["error"] = error_msg
        status["finished_at"] = datetime.datetime.now().isoformat()
        write_status(run_id, status)
        
        # Update runs index
        update_runs_index(run_id, status)
        
        # Log full traceback for debugging
        import traceback
        append_log(run_id, f"🔍 Full error trace: {traceback.format_exc()}")
        
        print(f"Error in run {run_id}: {error_msg}")
        print(traceback.format_exc())

@app.get("/status/{run_id}")
async def get_run_status(run_id: str, tail_lines: int = 20):
    """
    Get the current status of a running analysis
    """
    try:
        status = read_status(run_id)
        
        # Add log tail if requested
        if tail_lines > 0:
            log_tail = read_log_tail(run_id, tail_lines)
            status["log_tail"] = log_tail
        
        return status
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading status: {str(e)}")

@app.get("/results/{run_id}")
async def get_results(run_id: str):
    """
    Get the complete results of a finished analysis
    """
    try:
        # Check if run exists and is completed
        status = read_status(run_id)
        
        if status["status"] != "completed":
            raise HTTPException(
                status_code=400, 
                detail=f"Analysis is not completed yet. Current status: {status['status']}"
            )
        
        # Read results.json
        results_path = os.path.join(RUNS_DIR, run_id, "results.json")
        if not os.path.exists(results_path):
            raise HTTPException(status_code=404, detail="Results not found")
        
        with open(results_path, 'r') as f:
            results = json.load(f)
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading results: {str(e)}")

@app.get("/download/{run_id}")
async def download_results(run_id: str):
    """
    Download a ZIP file containing all analysis results
    """
    try:
        # Check if run exists
        status = read_status(run_id)
        
        run_dir = os.path.join(RUNS_DIR, run_id)
        zip_filename = f"risian_{run_id}"
        zip_path = os.path.join(run_dir, f"{zip_filename}.zip")
        
        # Create ZIP file if it doesn't exist
        if not os.path.exists(zip_path):
            # Create ZIP archive of the run directory contents
            shutil.make_archive(
                zip_path.replace('.zip', ''), 
                'zip', 
                run_dir
            )
        
        if not os.path.exists(zip_path):
            raise HTTPException(status_code=404, detail="Could not create download package")
        
        return FileResponse(
            zip_path,
            media_type='application/zip',
            filename=f"{zip_filename}.zip",
            headers={"Content-Disposition": f"attachment; filename={zip_filename}.zip"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating download: {str(e)}")

@app.get("/history")
async def get_run_history():
    """
    Get the history of all analysis runs
    """
    try:
        index_path = get_runs_index_path()
        
        if not os.path.exists(index_path):
            return []
        
        with open(index_path, 'r') as f:
            runs_index = json.load(f)
        
        return runs_index
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading history: {str(e)}")

# =============================================================================
# GLOBAL ERROR HANDLERS
# =============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "path": str(request.url)
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors"""
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation error",
            "details": exc.errors(),
            "path": str(request.url)
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle all other exceptions"""
    error_trace = traceback.format_exc()
    print(f"Unhandled exception: {error_trace}")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc),
            "path": str(request.url),
            "trace": error_trace[:1000] if len(error_trace) > 1000 else error_trace
        }
    )