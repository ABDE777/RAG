from chat.chat_service import ChatService
from rag.retriever import RAGRetriever
from typing import Dict, Any, Optional
import threading
import time
from datetime import datetime, timedelta
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class SessionManager:
    def __init__(self, session_timeout: int = 3600):  # 1 hour timeout
        """
        Initialize the session manager

        Args:
            session_timeout: Session timeout in seconds
        """
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.session_timeout = session_timeout
        self.lock = threading.Lock()

    def create_session(self, session_id: str) -> Dict[str, Any]:
        """
        Create a new session

        Args:
            session_id: Unique session identifier

        Returns:
            Session data dictionary
        """
        with self.lock:
            self.sessions[session_id] = {
                'cv_data': None,
                'cv_chunks': None,
                'job_description': None,
                'rag_retriever': RAGRetriever(),
                'chat_service': ChatService(),
                'created_at': datetime.now(),
                'last_accessed': datetime.now()
            }

            # Set up the RAG pipeline and chat service
            rag_retriever = self.sessions[session_id]['rag_retriever']
            chat_service = self.sessions[session_id]['chat_service']
            chat_service.set_rag_pipeline(rag_retriever)

            return self.sessions[session_id]

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session data if it exists and is not expired

        Args:
            session_id: Session identifier

        Returns:
            Session data or None if not found or expired
        """
        with self.lock:
            if session_id not in self.sessions:
                return None

            session = self.sessions[session_id]

            # Check if session has expired
            time_since_access = datetime.now() - session['last_accessed']
            if time_since_access > timedelta(seconds=self.session_timeout):
                self.delete_session(session_id)
                return None

            # Update last accessed time
            session['last_accessed'] = datetime.now()
            return session

    def update_session_cv(self, session_id: str, cv_data: Dict[str, Any], cv_chunks: list):
        """
        Update CV data in the session

        Args:
            session_id: Session identifier
            cv_data: CV data dictionary
            cv_chunks: List of CV chunks
        """
        with self.lock:
            session = self.get_session(session_id)
            if not session:
                raise ValueError(f"Session {session_id} not found or expired")

            # Store CV data
            session['cv_data'] = cv_data
            session['cv_chunks'] = cv_chunks

            # Index CV chunks in the RAG retriever
            session['rag_retriever'].index_cv(cv_chunks)

    def update_session_job_description(self, session_id: str, job_description: str):
        """
        Update job description in the session

        Args:
            session_id: Session identifier
            job_description: Job description text
        """
        with self.lock:
            session = self.get_session(session_id)
            if not session:
                raise ValueError(f"Session {session_id} not found or expired")

            # Store job description
            session['job_description'] = job_description

            # Update the job description in the RAG retriever
            session['rag_retriever'].set_job_description(job_description)

    def delete_session(self, session_id: str):
        """
        Delete a session

        Args:
            session_id: Session identifier
        """
        with self.lock:
            if session_id in self.sessions:
                del self.sessions[session_id]

    def cleanup_expired_sessions(self):
        """
        Remove all expired sessions
        """
        with self.lock:
            expired_sessions = []
            now = datetime.now()

            for session_id, session in self.sessions.items():
                time_since_access = now - session['last_accessed']
                if time_since_access > timedelta(seconds=self.session_timeout):
                    expired_sessions.append(session_id)

            for session_id in expired_sessions:
                del self.sessions[session_id]


class MemoryManager:
    def __init__(self, session_timeout: int = 3600):
        """
        Initialize the memory manager with session management

        Args:
            session_timeout: Session timeout in seconds
        """
        self.session_manager = SessionManager(session_timeout)

    def get_or_create_session(self, session_id: str) -> Dict[str, Any]:
        """
        Get an existing session or create a new one

        Args:
            session_id: Session identifier

        Returns:
            Session data dictionary
        """
        session = self.session_manager.get_session(session_id)
        if session is None:
            session = self.session_manager.create_session(session_id)
        return session

    def store_cv_data(self, session_id: str, cv_data: Dict[str, Any], cv_chunks: list):
        """
        Store CV data in the session

        Args:
            session_id: Session identifier
            cv_data: CV data dictionary
            cv_chunks: List of CV chunks
        """
        self.session_manager.update_session_cv(session_id, cv_data, cv_chunks)

    def store_job_description(self, session_id: str, job_description: str):
        """
        Store job description in the session

        Args:
            session_id: Session identifier
            job_description: Job description text
        """
        self.session_manager.update_session_job_description(
            session_id, job_description)

    def get_rag_retriever(self, session_id: str) -> RAGRetriever:
        """
        Get the RAG retriever for a session

        Args:
            session_id: Session identifier

        Returns:
            RAGRetriever instance
        """
        session = self.session_manager.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found or expired")
        return session['rag_retriever']

    def get_chat_service(self, session_id: str) -> ChatService:
        """
        Get the chat service for a session

        Args:
            session_id: Session identifier

        Returns:
            ChatService instance
        """
        session = self.session_manager.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found or expired")
        return session['chat_service']

    def clear_session_cv(self, session_id: str):
        """
        Clear CV data from a session (when CV is replaced)

        Args:
            session_id: Session identifier
        """
        session = self.session_manager.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found or expired")

        session['cv_data'] = None
        session['cv_chunks'] = None
        # The RAG retriever needs to be reset since CV is cleared
        session['rag_retriever'] = RAGRetriever()
        # Update the chat service to use the new retriever
        chat_service = session['chat_service']
        chat_service.set_rag_pipeline(session['rag_retriever'])
        # Keep job description and chat history but reset chat retriever
        if session['job_description']:
            session['rag_retriever'].set_job_description(
                session['job_description'])

    def clear_job_description(self, session_id: str):
        """
        Clear job description from a session

        Args:
            session_id: Session identifier
        """
        session = self.session_manager.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found or expired")

        session['job_description'] = None
        # Reset the job description in RAG retriever
        # We'll keep the CV indexed but without job description
        session['rag_retriever'] = RAGRetriever()
        # Update the chat service to use the new retriever
        chat_service = session['chat_service']
        chat_service.set_rag_pipeline(session['rag_retriever'])
        # Restore CV data if it exists
        if session['cv_data'] and session['cv_chunks']:
            session['rag_retriever'].index_cv(session['cv_chunks'])


def create_memory_manager() -> MemoryManager:
    """
    Factory function to create a memory manager

    Returns:
        MemoryManager instance
    """
    return MemoryManager()
