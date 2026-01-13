# CV Analyzer RAG System

A Retrieval-Augmented Generation (RAG) system that analyzes CVs against job descriptions and provides ATS-optimized improvement suggestions.

## 🎯 Features

- **CV Upload**: Accepts PDF and DOCX CV files (max 5MB)
- **Job Description Input**: Text input for job roles or full job descriptions
- **RAG Analysis**: Compares CV against job requirements using semantic search
- **Structured Reports**: Generates detailed improvement reports with 6 key sections
- **Interactive Chat**: Allows follow-up questions about CV improvements
- **Session Management**: Maintains context during user interactions

## 🏗️ Architecture

### Backend Components
- **Document Ingestion**: File validation, text extraction, CV normalization
- **Chunking**: Semantic chunking with section metadata preservation
- **Embeddings & Storage**: Vector embeddings using sentence transformers and FAISS
- **Retrieval**: Similarity search for relevant CV chunks
- **LLM Prompting**: Expert ATS resume reviewer with fixed system prompt
- **Report Generation**: Structured markdown reports with 6 required sections
- **Chat Service**: Context-aware follow-up conversations
- **Memory Management**: Session handling and data persistence

### Frontend Components
- **File Upload**: Drag-and-drop interface for CV files
- **Job Input**: Text area for job descriptions
- **Report Display**: Structured presentation of improvement suggestions
- **Chat Interface**: Real-time conversation with CV advisor

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **Vector Store**: FAISS
- **Text Processing**: pdfplumber, python-docx
- **Templating**: Jinja2

### Frontend
- **HTML/CSS/JavaScript**: Vanilla implementation
- **API Communication**: Fetch API

## 📋 Report Structure

The system generates reports with these exact sections:

1. **Overall Match Score** - Percentage and explanation
2. **Missing & Weak Skills** - Hard skills, soft skills, tools/technologies
3. **ATS Keyword Optimization** - Missing keywords, weak usage, section issues
4. **Section-by-Section Improvements** - Summary, experience, skills sections
5. **Role Alignment Issues** - Seniority, domain, tooling gaps
6. **Action Plan** - Prioritized improvement tasks

## 🚀 Setup Instructions

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd cv-analyzer
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables (optional):
   ```bash
   cp .env.example .env
   # Edit .env with your OpenAI API key if using real LLM
   ```

## ▶️ Running the Application

1. Start the backend server:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```
   
   Or directly:
   ```bash
   python main.py
   ```

2. Access the application:
   - Frontend: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 🔧 Usage

1. **Upload CV**: Select and upload your PDF or DOCX CV file
2. **Add Job Description**: Paste job description text or enter role title
3. **Generate Report**: Click to analyze CV against job requirements
4. **Chat**: Ask follow-up questions about improvement suggestions

## 🧠 System Behavior

- Uses semantic search to find most relevant CV sections for each query
- Maintains conversation context within sessions
- Preserves user privacy (no permanent CV storage)
- References actual CV content in all suggestions
- Does not fabricate experience candidates don't have

## 🛡️ Safety & Privacy

- CVs are not stored permanently
- No experience fabrication
- All suggestions based on actual CV content
- Session-based memory with automatic cleanup

## 📁 Project Structure

```
cv-analyzer/
├── backend/
│   ├── api/           # FastAPI endpoints
│   ├── ingestion/     # File validation and text extraction
│   ├── rag/          # Chunking, embeddings, retrieval, prompting
│   ├── chat/         # Chat functionality
│   ├── utils/        # Memory management
│   └── main.py       # Application entry point
├── frontend/
│   ├── index.html    # Main page
│   ├── styles.css    # Styling
│   └── app.js        # Client-side logic
├── requirements.txt  # Python dependencies
└── README.md
```

## 🤖 LLM Prompt

The system uses this fixed system prompt:

> You are an expert ATS resume reviewer, recruiter, and career coach. You deeply understand Applicant Tracking Systems (ATS), role-specific skill requirements, resume keyword optimization, and hiring manager expectations. You must base all feedback on the provided CV content, compare strictly against the given job description, never invent experience the candidate does not have, and focus on improving alignment, clarity, and ATS compatibility.

## 🧪 Testing

Run the application and test with:
- CV vs unrelated job role
- Junior CV vs senior role
- CV missing skills from job description
- Chat follow-up questions