import logging
from langchain_community.embeddings.sentence_transformer import SentenceTransformerEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def get_embedding_function():
    """
    Returns an embedding function for use with the Chroma vector store.
    Tries multiple approaches to create embeddings.
    """
    try:
        # Primary approach: Use SentenceTransformerEmbeddings
        embeddings = SentenceTransformerEmbeddings(
            model_name="all-MiniLM-L6-v2")
        logger.info(
            "Using SentenceTransformer embeddings with all-MiniLM-L6-v2 model")
        return embeddings
    except Exception as e:
        logger.warning(
            f"Failed to initialize SentenceTransformer embeddings: {str(e)}")
        try:
            # Fallback approach: Use HuggingFace embeddings
            embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2")
            logger.info(
                "Using HuggingFace embeddings with all-MiniLM-L6-v2 model")
            return embeddings
        except Exception as e2:
            logger.error(
                f"Failed to initialize HuggingFace embeddings: {str(e2)}")
            raise RuntimeError(
                f"Could not initialize any embedding function. Original error: {str(e)}, Fallback error: {str(e2)}")
