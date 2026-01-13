from rag.prompter import get_prompter
from rag.retriever import RAGRetriever
from typing import Dict, List, Any
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class ChatService:
    def __init__(self):
        """Initialize the chat service"""
        self.rag_retriever = None
        self.prompter = get_prompter(use_mock=True)  # Using mock for now
        self.chat_history = []

    def set_rag_pipeline(self, rag_retriever: RAGRetriever):
        """
        Set the RAG pipeline for chat functionality

        Args:
            rag_retriever: RAGRetriever instance
        """
        self.rag_retriever = rag_retriever

    def add_to_chat_history(self, role: str, content: str):
        """
        Add a message to the chat history

        Args:
            role: Role of the message sender ('user' or 'assistant')
            content: Content of the message
        """
        self.chat_history.append({
            "role": role,
            "content": content,
            "timestamp": __import__('datetime').datetime.now().isoformat()
        })

    def get_chat_response(self, user_query: str, job_description: str) -> str:
        """
        Get a chat response based on user query and job description

        Args:
            user_query: User's question or request
            job_description: Job description for context

        Returns:
            Chat response from the LLM
        """
        if not self.rag_retriever:
            raise ValueError(
                "RAG pipeline not set. Call set_rag_pipeline first.")

        # Retrieve relevant chunks for the chat query
        relevant_chunks = self.rag_retriever.retrieve_for_chat(user_query)

        # Generate the prompt for the LLM
        user_prompt = self.prompter.generate_chat_response_prompt(
            job_description=job_description,
            cv_chunks=relevant_chunks,
            user_query=user_query,
            chat_history=self.chat_history
        )

        # Get the LLM response
        llm_response = self.prompter.call_llm(
            system_prompt=self.prompter.system_prompt,
            user_prompt=user_prompt
        )

        # Add to chat history
        self.add_to_chat_history("user", user_query)
        self.add_to_chat_history("assistant", llm_response)

        return llm_response

    def reset_chat_history(self):
        """Reset the chat history"""
        self.chat_history = []

    def get_full_chat_history(self) -> List[Dict[str, Any]]:
        """
        Get the full chat history

        Returns:
            List of chat messages
        """
        return self.chat_history.copy()


def create_chat_service() -> ChatService:
    """
    Factory function to create a chat service

    Returns:
        ChatService instance
    """
    return ChatService()
