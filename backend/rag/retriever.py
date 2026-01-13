from typing import List, Dict, Any
from .embedding_store import CVEmbedder


class RAGRetriever:
    def __init__(self):
        """Initialize the RAG retriever"""
        self.cv_embedder = CVEmbedder()
        self.job_description_embedding = None
        self.job_description_text = ""

    def index_cv(self, chunks: List[Dict[str, Any]]):
        """
        Index CV chunks for retrieval

        Args:
            chunks: List of CV chunks to index
        """
        self.cv_embedder.embed_cv_chunks(chunks)

    def set_job_description(self, job_description: str):
        """
        Set the job description for comparison

        Args:
            job_description: Job description text
        """
        self.job_description_text = job_description
        self.job_description_embedding = self.cv_embedder.embedding_generator.embed_single_text(
            job_description)

    def retrieve_relevant_chunks(self, query: str = None, k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant CV chunks based on the job description or a specific query

        Args:
            query: Optional specific query (if None, uses job description)
            k: Number of relevant chunks to return

        Returns:
            List of relevant chunks with metadata
        """
        if query is None:
            query = self.job_description_text

        return self.cv_embedder.search_relevant_chunks(query, k=k)

    def retrieve_for_report_generation(self) -> List[Dict[str, Any]]:
        """
        Retrieve chunks specifically for report generation using the job description

        Returns:
            List of relevant chunks for report generation
        """
        return self.retrieve_relevant_chunks(self.job_description_text, k=10)

    def retrieve_for_chat(self, user_query: str) -> List[Dict[str, Any]]:
        """
        Retrieve chunks specifically for chat responses using user query

        Args:
            user_query: User's chat query

        Returns:
            List of relevant chunks for chat response
        """
        # Combine job description with user query for better context
        combined_query = f"{self.job_description_text} {user_query}"
        return self.retrieve_relevant_chunks(combined_query, k=5)


def create_rag_pipeline():
    """
    Factory function to create a complete RAG pipeline

    Returns:
        RAGRetriever instance
    """
    return RAGRetriever()
