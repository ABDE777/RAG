import argparse
import os
import shutil
import logging
from pathlib import Path
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from get_embedding_function import get_embedding_function
from langchain_community.vectorstores import Chroma

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

CHROMA_PATH = "chroma"
DATA_PATH = "data"


def main():
    # Check if the database should be cleared (using the --clear flag).
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true",
                        help="Reset the database.")
    args = parser.parse_args()

    if args.reset:
        logger.info("Clearing Database")
        clear_database()

    # Verify data directory exists
    if not os.path.exists(DATA_PATH):
        logger.error(
            f"Data directory '{DATA_PATH}' does not exist. Please create it and add PDF files.")
        return

    # Create (or update) the data store.
    try:
        documents = load_documents()
        if not documents:
            logger.warning("No documents found in the data directory.")
            return

        logger.info(f"Loaded {len(documents)} documents")
        chunks = split_documents(documents)
        logger.info(f"Split into {len(chunks)} chunks")
        add_to_chroma(chunks)
    except Exception as e:
        logger.error(f"Error during database population: {str(e)}")
        raise


def load_documents():
    try:
        document_loader = PyPDFDirectoryLoader(DATA_PATH)
        documents = document_loader.load()
        return documents
    except Exception as e:
        logger.error(f"Error loading documents: {str(e)}")
        raise


def split_documents(documents: list[Document]):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=80,
        length_function=len,
        is_separator_regex=False,
    )
    return text_splitter.split_documents(documents)


def clean_text(text):
    # Remove extra spaces between letters that might have been introduced during PDF extraction
    import re

    # Handle common abbreviations first
    text = re.sub(r'\b([A-Z])\s+([A-Z])\s+([A-Z])\b',
                  r'\1\2\3', text)  # "C S S" -> "CSS"
    # "A I" -> "AI", "J S" -> "JS", etc.
    text = re.sub(r'\b([A-Z])\s+([A-Z])\b', r'\1\2', text)

    # Use a more targeted approach for the specific issue
    # This approach looks for patterns where single letters are separated by single spaces
    # but appear to be parts of actual words

    # First, fix the most common patterns found in CVs
    # Fix names and common words
    text = re.sub(r'\ba\s+b\s+d\s+e\s+l\s+m\s+o\s+n\s+i\s+m\b',
                  'abdelmonim', text)
    text = re.sub(r'\bm\s+a\s+z\s+g\s+o\s+u\s+r\s+a\b', 'mazgoura', text)

    # Fix common technical terms
    text = re.sub(r'\bH\s+T\s+M\s+L\b', 'HTML', text)
    text = re.sub(r'\bC\s+S\s+S\b', 'CSS', text)
    text = re.sub(r'\bJ\s+S\b', 'JS', text)
    text = re.sub(r'\bR\s+e\s+a\s+c\s+t\b', 'React', text)
    text = re.sub(r'\bN\s+o\s+d\s+e\b', 'Node', text)
    text = re.sub(r'\bP\s+H\s+P\b', 'PHP', text)
    text = re.sub(r'\bJ\s+a\s+v\s+a\b', 'Java', text)
    text = re.sub(r'\bP\s+y\s+t\s+h\s+o\s+n\b', 'Python', text)
    text = re.sub(r'\bM\s+y\s+S\s+Q\s+L\b', 'MySQL', text)
    text = re.sub(r'\bP\s+o\s+s\s+t\s+g\s+R\s+E\s+S\b', 'PostgreSQL', text)
    text = re.sub(r'\bD\s+j\s+a\s+n\s+g\s+o\b', 'Django', text)
    text = re.sub(r'\bF\s+l\s+a\s+s\s+k\b', 'Flask', text)
    text = re.sub(r'\bA\s+n\s+g\s+u\s+l\s+a\s+r\b', 'Angular', text)
    text = re.sub(r'\bV\s+u\s+e\b', 'Vue', text)
    text = re.sub(r'\bN\s+o\s+d\s+e\s+\.\s+j\s+s\b', 'Node.js', text)

    # More general pattern: fix sequences of 3 or more single letters that are separated by single spaces
    # This uses a more sophisticated regex that finds patterns of letter-space-letter sequences
    # but only applies it to sequences that look like actual words

    # Split by whitespace and process each token
    tokens = text.split(' ')
    processed_tokens = []

    for token in tokens:
        # Count how many single letters are separated by single spaces in this token
        letter_space_pairs = re.findall(r'[a-zA-Z]\s[a-zA-Z]', token)
        if len(letter_space_pairs) >= 2:  # If there are multiple letter-space-letter patterns
            # Remove single spaces between letters
            fixed_token = re.sub(r'([a-zA-Z])\s(?=[a-zA-Z])', r'\1', token)
            processed_tokens.append(fixed_token)
        else:
            processed_tokens.append(token)

    text = ' '.join(processed_tokens)

    # Final normalization of whitespace
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


def add_to_chroma(chunks: list[Document]):
    # Clean the text content of chunks
    cleaned_chunks = []
    for chunk in chunks:
        try:
            cleaned_content = clean_text(chunk.page_content)
            chunk.page_content = cleaned_content
            cleaned_chunks.append(chunk)
        except Exception as e:
            logger.warning(
                f"Error cleaning chunk from {chunk.metadata.get('source', 'unknown')}: {str(e)}")
            continue  # Skip problematic chunks

    if not cleaned_chunks:
        logger.warning(
            "No chunks were successfully cleaned. Aborting database update.")
        return

    # Load the existing database.
    try:
        db = Chroma(
            persist_directory=CHROMA_PATH, embedding_function=get_embedding_function()
        )
    except Exception as e:
        logger.error(f"Error initializing Chroma database: {str(e)}")
        raise

    # Calculate Page IDs.
    chunks_with_ids = calculate_chunk_ids(cleaned_chunks)

    # Add or Update the documents.
    try:
        # IDs are always included by default
        existing_items = db.get(include=[])
        existing_ids = set(existing_items["ids"])
        logger.info(f"Number of existing documents in DB: {len(existing_ids)}")
    except Exception as e:
        logger.warning(
            f"Could not retrieve existing items from DB: {str(e)}. Assuming empty database.")
        existing_ids = set()

    # Only add documents that don't exist in the DB.
    new_chunks = []
    for chunk in chunks_with_ids:
        if chunk.metadata["id"] not in existing_ids:
            new_chunks.append(chunk)

    if len(new_chunks):
        logger.info(f"Adding new documents: {len(new_chunks)}")
        new_chunk_ids = [chunk.metadata["id"] for chunk in new_chunks]
        try:
            db.add_documents(new_chunks, ids=new_chunk_ids)
            db.persist()
            logger.info(
                f"Successfully added {len(new_chunks)} new chunks to database")
        except Exception as e:
            logger.error(f"Error adding documents to database: {str(e)}")
            raise
    else:
        logger.info("No new documents to add")


def calculate_chunk_ids(chunks):

    # This will create IDs like "data/candidate_cv.pdf:6:2"
    # Page Source : Page Number : Chunk Index

    last_page_id = None
    current_chunk_index = 0

    for chunk in chunks:
        source = chunk.metadata.get("source")
        page = chunk.metadata.get("page")
        current_page_id = f"{source}:{page}"

        # If the page ID is the same as the last one, increment the index.
        if current_page_id == last_page_id:
            current_chunk_index += 1
        else:
            current_chunk_index = 0

        # Calculate the chunk ID.
        chunk_id = f"{current_page_id}:{current_chunk_index}"
        last_page_id = current_page_id

        # Add it to the page meta-data.
        chunk.metadata["id"] = chunk_id

    return chunks


def clear_database():
    if os.path.exists(CHROMA_PATH):
        try:
            shutil.rmtree(CHROMA_PATH)
            logger.info(f"Database at {CHROMA_PATH} cleared successfully")
        except Exception as e:
            logger.error(f"Error clearing database: {str(e)}")
            raise
    else:
        logger.info(
            f"Database directory {CHROMA_PATH} does not exist, nothing to clear")


if __name__ == "__main__":
    main()
