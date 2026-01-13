import sys
import os

# Add the project root to the Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Add backend to the path so imports work correctly
backend_path = os.path.join(project_root, 'backend')
sys.path.insert(0, backend_path)

if __name__ == "__main__":
    # Import and run the app
    from backend.api.main import app
    import uvicorn

    print("Starting CV Analyzer RAG System...")
    print("Server will be available at: http://0.0.0.0:8002")
    print("API Documentation available at: http://0.0.0.0:8002/docs")

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8002,
        reload=False  # Set to False to avoid multiprocessing issues
    )
