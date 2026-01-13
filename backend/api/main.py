from fastapi.responses import HTMLResponse
from utils.memory_manager import create_memory_manager
from chat.chat_service import create_chat_service
from rag.report_generator import create_report_generator
from rag.chunker import chunk_cv_data
from ingestion import process_cv_upload
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import uuid
import os
import shutil
from pathlib import Path

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# Initialize the main components
app = FastAPI(title="CV Analyzer RAG System", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Mount static files

project_root = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
frontend_dir = os.path.join(project_root, "frontend")

# Create a static directory in the frontend and copy necessary files
static_dir = os.path.join(frontend_dir, "static")
os.makedirs(static_dir, exist_ok=True)

# Copy frontend files to static directory if they don't exist
styles_path = os.path.join(frontend_dir, "styles.css")
if os.path.exists(styles_path):
    import shutil
    shutil.copy2(styles_path, static_dir)

js_path = os.path.join(frontend_dir, "app.js")
if os.path.exists(js_path):
    shutil.copy2(js_path, static_dir)

app.mount("/static", StaticFiles(directory=static_dir), name="static")

try:
    if os.path.exists(frontend_dir):
        pass  # Already mounted above
    else:
        print(f"Frontend directory does not exist: {frontend_dir}")
except Exception as e:
    print(f"Error mounting static files: {e}")
    pass


@app.get("/")
async def read_root():
    frontend_html_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(frontend_html_path):
        with open(frontend_html_path, "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())
    else:
        return HTMLResponse("<h1>CV Analyzer RAG System</h1><p>Frontend not found. Please check the installation.</p>")

# Initialize global components
memory_manager = create_memory_manager()
report_generator = create_report_generator()
chat_service = create_chat_service()


class JobDescriptionRequest(BaseModel):
    job_description: str
    session_id: str


class ReportRequest(BaseModel):
    session_id: str


class ChatRequest(BaseModel):
    message: str
    session_id: str


@app.get("/")
async def read_root():
    with open("../frontend/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.post("/api/upload-cv")
async def upload_cv(file: UploadFile = File(...), session_id: str = ""):
    """
    Upload a CV file (PDF or DOCX) and process it
    """
    try:
        if not session_id:
            session_id = str(uuid.uuid4())

        # Create a unique filename
        file_extension = file.filename.split(".")[-1].lower()
        unique_filename = f"{session_id}_{file.filename}"
        file_location = UPLOAD_DIR / unique_filename

        # Save the uploaded file
        with open(file_location, "wb") as f:
            shutil.copyfileobj(file.file, f)

        # Process the CV
        cv_data = process_cv_upload(str(file_location))

        # Chunk the CV data
        cv_chunks = chunk_cv_data(cv_data)

        # Store in session
        memory_manager.store_cv_data(session_id, cv_data, cv_chunks)

        return {
            "session_id": session_id,
            "message": "CV uploaded and processed successfully",
            "file_name": file.filename,
            "sections_found": list(cv_data['sections'].keys())
        }

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error processing CV: {str(e)}")


@app.post("/api/submit-job")
async def submit_job(request: JobDescriptionRequest):
    """
    Submit a job description for analysis
    """
    try:
        session_id = request.session_id
        job_description = request.job_description

        if not job_description.strip():
            raise HTTPException(
                status_code=400, detail="Job description cannot be empty")

        # Store job description in session
        memory_manager.store_job_description(session_id, job_description)

        # Update the report generator and chat service with the new RAG pipeline
        rag_retriever = memory_manager.get_rag_retriever(session_id)
        report_generator.set_rag_pipeline(rag_retriever)

        chat_service = memory_manager.get_chat_service(session_id)
        chat_service.set_rag_pipeline(rag_retriever)

        return {
            "session_id": session_id,
            "message": "Job description submitted successfully"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error processing job description: {str(e)}")


@app.post("/api/generate-report")
async def generate_report(request: ReportRequest):
    """
    Generate a structured CV improvement report
    """
    try:
        session_id = request.session_id

        # Get session data
        session = memory_manager.session_manager.get_session(session_id)
        if not session:
            raise HTTPException(
                status_code=404, detail="Session not found or expired")

        cv_data = session['cv_data']
        job_description = session['job_description']

        if not cv_data:
            raise HTTPException(
                status_code=400, detail="No CV uploaded for this session")

        if not job_description:
            raise HTTPException(
                status_code=400, detail="No job description provided for this session")

        # Generate the report
        report = report_generator.generate_report(job_description, cv_data)
        markdown_report = report_generator.generate_markdown_report(report)

        return {
            "session_id": session_id,
            "report": report,
            "markdown_report": markdown_report
        }

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error generating report: {str(e)}")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    Get a chat response based on CV and job description
    """
    try:
        session_id = request.session_id
        user_message = request.message

        if not user_message.strip():
            raise HTTPException(
                status_code=400, detail="Message cannot be empty")

        # Get session data
        session = memory_manager.session_manager.get_session(session_id)
        if not session:
            raise HTTPException(
                status_code=404, detail="Session not found or expired")

        job_description = session['job_description']
        if not job_description:
            raise HTTPException(
                status_code=400, detail="No job description provided for this session")

        # Get the chat service for this session
        chat_service = memory_manager.get_chat_service(session_id)

        # Get the response
        response = chat_service.get_chat_response(
            user_message, job_description)

        return {
            "session_id": session_id,
            "response": response,
            "message": user_message
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in chat: {str(e)}")


@app.get("/api/session/{session_id}")
async def get_session_status(session_id: str):
    """
    Get the status of a session
    """
    try:
        session = memory_manager.session_manager.get_session(session_id)
        if not session:
            return {"session_exists": False}

        return {
            "session_exists": True,
            "cv_uploaded": session['cv_data'] is not None,
            "job_description_set": session['job_description'] is not None,
            "created_at": session['created_at'],
            "last_accessed": session['last_accessed']
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error checking session: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
