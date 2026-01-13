import argparse
import logging
from typing import List, Tuple
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
# Using transformers for local LLM functionality
import torch
from transformers import pipeline

from get_embedding_function import get_embedding_function

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

CHROMA_PATH = "chroma"

PROMPT_TEMPLATE = """
Answer the question based only on the following context:

{context}

---

Answer the question based on the above context: {question}
"""


def main():
    # Create CLI.
    parser = argparse.ArgumentParser(description="Query the CV database.")
    parser.add_argument("query_text", type=str, help="The query text.")
    parser.add_argument("--top-k", type=int, default=5,
                        help="Number of top results to return (default: 5)")
    parser.add_argument("--show-scores", action="store_true",
                        help="Show similarity scores for each result")
    args = parser.parse_args()

    query_text = args.query_text
    top_k = args.top_k
    show_scores = args.show_scores

    result = query_rag(query_text, top_k=top_k, show_scores=show_scores)
    if result:
        print(result)
    else:
        logger.error("Query failed to return results")


def query_rag(query_text: str, top_k: int = 5, show_scores: bool = False) -> str:
    try:
        # Prepare the DB.
        embedding_function = get_embedding_function()

        # Check if Chroma DB exists
        import os
        if not os.path.exists(CHROMA_PATH):
            error_msg = f"Chroma database not found at {CHROMA_PATH}. Please populate the database first."
            logger.error(error_msg)
            return f"Error: {error_msg}"

        db = Chroma(persist_directory=CHROMA_PATH,
                    embedding_function=embedding_function)

        # Search the DB.
        results = db.similarity_search_with_score(query_text, k=top_k)

        if not results:
            logger.warning("No results found for the query.")
            return "No relevant information found in the CV database."

        context_parts = []
        sources = []
        scores_info = []

        for i, (doc, score) in enumerate(results):
            context_parts.append(doc.page_content)
            sources.append(doc.metadata.get("id", f"Unknown source {i}"))
            if show_scores:
                scores_info.append(f"Source {i+1}: Score = {score:.4f}")

        context_text = "\n\n---\n\n".join(context_parts)

        # Build response
        response_parts = [f"Based on the CVs:\n{context_text}"]

        if show_scores and scores_info:
            response_parts.append(
                f"\nSimilarity Scores:\n" + "\n".join(scores_info))

        response_parts.append(f"\nSources: {sources}")

        response_text = "\n\n".join(response_parts)

        logger.info(
            f"Query successful: '{query_text[:50]}...' -> Found {len(results)} relevant results")
        return response_text

    except FileNotFoundError:
        error_msg = f"Chroma database not found at {CHROMA_PATH}. Please populate the database first."
        logger.error(error_msg)
        return f"Error: {error_msg}"
    except Exception as e:
        error_msg = f"An error occurred during query: {str(e)}"
        logger.error(error_msg)
        return f"Error: {error_msg}"


if __name__ == "__main__":
    main()
