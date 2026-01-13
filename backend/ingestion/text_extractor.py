import pdfplumber
from docx import Document
from typing import Optional
import re


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF file using pdfplumber

    Args:
        file_path: Path to the PDF file

    Returns:
        Extracted text content
    """
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from DOCX file using python-docx

    Args:
        file_path: Path to the DOCX file

    Returns:
        Extracted text content
    """
    doc = Document(file_path)
    paragraphs = []
    for paragraph in doc.paragraphs:
        paragraphs.append(paragraph.text)
    return "\n".join(paragraphs)


def normalize_cv_text(text: str) -> dict:
    """
    Normalize extracted CV text into logical sections

    Args:
        text: Raw text extracted from CV

    Returns:
        Dictionary with normalized CV sections
    """
    # Clean up the text
    text = re.sub(r'\n+', '\n', text)  # Replace multiple newlines with single
    text = text.strip()

    # Define section patterns
    section_patterns = {
        'summary': r'(summary|profile|objective|about me|personal profile)',
        'experience': r'(work experience|professional experience|employment history|career history|work history)',
        'education': r'(education|academic background|qualifications|degrees)',
        'skills': r'(skills|technical skills|core competencies|competencies|expertise)',
        'certifications': r'(certifications|licenses|certificates|credentials)',
        'projects': r'(projects|portfolio|key projects)',
        'contact': r'(contact|contact information|phone|email|address)'
    }

    # Split text into lines for processing
    lines = text.split('\n')

    # Identify section headers
    sections = {}
    current_section = 'other'
    current_content = []

    for line in lines:
        line_clean = line.strip().lower()

        # Check if this line is a section header
        found_section = None
        for section_name, pattern in section_patterns.items():
            if re.search(pattern, line_clean):
                found_section = section_name
                break

        if found_section:
            # Save previous section if it had content
            if current_content and current_section != 'other':
                sections[current_section] = ' '.join(current_content).strip()

            # Start new section
            current_section = found_section
            current_content = []
        else:
            # Add content to current section if it's not empty
            if line.strip():
                current_content.append(line.strip())

    # Save the last section
    if current_content and current_section != 'other':
        sections[current_section] = ' '.join(current_content).strip()

    # If no sections were identified, put everything in 'other' section
    if not sections:
        sections['other'] = text

    # Ensure we have all required sections
    for section_name in ['summary', 'experience', 'education', 'skills', 'certifications']:
        if section_name not in sections:
            sections[section_name] = ""

    return sections


def extract_and_normalize(file_path: str) -> dict:
    """
    Main function to extract text from file and normalize it into sections

    Args:
        file_path: Path to the CV file (PDF or DOCX)

    Returns:
        Dictionary with normalized CV sections
    """
    file_extension = file_path.lower().split('.')[-1]

    if file_extension == 'pdf':
        raw_text = extract_text_from_pdf(file_path)
    elif file_extension == 'docx':
        raw_text = extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_extension}")

    return normalize_cv_text(raw_text)
