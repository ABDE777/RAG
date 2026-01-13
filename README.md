# CV Analyzer

A Retrieval-Augmented Generation (RAG) based system for processing and analyzing CVs (resumes) using vector databases and language models.

## Overview

This project is designed to analyze CV documents using advanced NLP techniques. It leverages:

- Vector embeddings for semantic search
- PDF document processing
- ChromaDB for vector storage
- LangChain for RAG implementation

## Features

- Processes CV PDF files for analysis
- Creates vector embeddings of CV content
- Allows semantic search and querying of CV information
- Uses local embedding models for privacy
- Implements text cleaning to fix common OCR/PDF extraction issues

## Components

- `populate_database.py`: Processes PDFs and stores them in the vector database
- `query_data.py`: Searches and retrieves relevant information from stored CVs
- `get_embedding_function.py`: Provides local embedding functionality
- `test_rag.py`: Contains tests for the RAG functionality

## Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

## Setup

1. Install dependencies: `pip install -r requirements.txt`

- Place CV PDF files in the `data/` directory
- Run `python populate_database.py` to process and store the CVs
- Query the database using `python query_data.py "your question here"`

## Usage

To reset and repopulate the database:

```bash
python populate_database.py --reset
```

To query the database:

```bash
python query_data.py "What skills does the candidate have?"
```

Additional query options:

```bash
# Specify number of results to return
python query_data.py "What programming languages are mentioned?" --top-k 3

# Show similarity scores for each result
python query_data.py "What work experience is described?" --show-scores
```

## Testing

Run the test suite to verify the system works correctly:

```bash
python test_rag.py
```

## Purpose

This system is part of a larger recruitment platform (Chebka) and serves as an AI-powered CV analysis component that can extract and process information from resumes for automated matching and evaluation.
