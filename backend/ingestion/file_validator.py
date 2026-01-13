import os
from typing import Tuple
from pathlib import Path


def validate_file(file_path: str, max_size: int = 5 * 1024 * 1024) -> Tuple[bool, str]:
    """
    Validate uploaded file based on extension and size

    Args:
        file_path: Path to the file to validate
        max_size: Maximum file size in bytes (default 5MB)

    Returns:
        Tuple of (is_valid, error_message)
    """
    file_path_obj = Path(file_path)

    # Check file extension
    allowed_extensions = {'.pdf', '.docx'}
    if file_path_obj.suffix.lower() not in allowed_extensions:
        return False, f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}"

    # Check file size
    if not file_path_obj.exists():
        return False, "File does not exist"

    file_size = file_path_obj.stat().st_size
    if file_size > max_size:
        return False, f"File size exceeds {max_size // (1024*1024)}MB limit"

    return True, ""
