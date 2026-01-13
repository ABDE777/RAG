import os
import tempfile
from typing import Dict, Any
from pathlib import Path
from .file_validator import validate_file
from .text_extractor import extract_and_normalize


def process_cv_upload(file_path: str) -> Dict[str, Any]:
    """
    Main function to process CV upload: validate file, extract text, and normalize sections

    Args:
        file_path: Path to the uploaded CV file

    Returns:
        Dictionary containing normalized CV sections and metadata
    """
    # Validate the file
    is_valid, error_msg = validate_file(file_path)
    if not is_valid:
        raise ValueError(error_msg)

    # Extract and normalize the CV content
    normalized_sections = extract_and_normalize(file_path)

    # Return the processed CV data
    return {
        'sections': normalized_sections,
        'file_path': file_path,
        'file_name': Path(file_path).name,
        'processed_at': __import__('datetime').datetime.now().isoformat()
    }


def save_uploaded_file(upload_file, upload_dir: str = "uploads") -> str:
    """
    Save uploaded file to a temporary location

    Args:
        upload_file: Uploaded file object
        upload_dir: Directory to save the file

    Returns:
        Path to the saved file
    """
    os.makedirs(upload_dir, exist_ok=True)

    # Create a temporary file with the original filename
    file_path = os.path.join(upload_dir, upload_file.filename)

    # Save the file
    with open(file_path, 'wb') as f:
        f.write(upload_file.file.read())

    return file_path
