import numpy as np
import faiss
import pickle
import os
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
import uuid


class EmbeddingGenerator:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the embedding generator

        Args:
            model_name: Name of the sentence transformer model to use
        """
        self.model = SentenceTransformer(model_name)

    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for a list of texts

        Args:
            texts: List of texts to embed

        Returns:
            Numpy array of embeddings
        """
        embeddings = self.model.encode(texts)
        return embeddings.astype('float32')  # FAISS works best with float32

    def embed_single_text(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text

        Args:
            text: Text to embed

        Returns:
            Single embedding vector
        """
        return self.generate_embeddings([text])[0]


class VectorStore:
    def __init__(self, dimension: int = 384):
        """
        Initialize the vector store using FAISS

        Args:
            dimension: Dimension of the embeddings (depends on the model used)
        """
        self.dimension = dimension
        # Inner product for cosine similarity
        self.index = faiss.IndexFlatIP(dimension)
        self.chunks = {}  # Store chunk metadata by ID
        self.chunk_ids = []  # Store the order of chunks

    def add_embeddings(self, embeddings: np.ndarray, chunks: List[Dict[str, Any]]):
        """
        Add embeddings and corresponding chunk metadata to the store

        Args:
            embeddings: Array of embeddings to add
            chunks: List of chunk dictionaries containing metadata
        """
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)

        # Add embeddings to the FAISS index
        self.index.add(embeddings)

        # Store chunk metadata
        for i, chunk in enumerate(chunks):
            chunk_id = chunk.get("chunk_id", str(uuid.uuid4()))
            chunk_with_id = {**chunk, "chunk_id": chunk_id}
            self.chunks[chunk_id] = chunk_with_id
            self.chunk_ids.append(chunk_id)

    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for the most similar chunks to the query embedding

        Args:
            query_embedding: Query embedding vector
            k: Number of results to return

        Returns:
            List of the most similar chunks with metadata
        """
        # Normalize query embedding
        faiss.normalize_L2(query_embedding.reshape(1, -1))

        # Perform similarity search
        similarities, indices = self.index.search(
            query_embedding.reshape(1, -1), k)

        # Retrieve the actual chunks
        results = []
        for idx in indices[0]:
            if idx < len(self.chunk_ids):
                chunk_id = self.chunk_ids[idx]
                chunk = self.chunks[chunk_id].copy()
                chunk['similarity_score'] = float(
                    similarities[0][len(results)])
                results.append(chunk)

        return results

    def save(self, filepath: str):
        """
        Save the vector store to disk

        Args:
            filepath: Path to save the vector store
        """
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        # Prepare data to save
        data = {
            'index': self.index,
            'chunks': self.chunks,
            'chunk_ids': self.chunk_ids,
            'dimension': self.dimension
        }

        with open(filepath, 'wb') as f:
            pickle.dump(data, f)

    @classmethod
    def load(cls, filepath: str):
        """
        Load a vector store from disk

        Args:
            filepath: Path to load the vector store from

        Returns:
            Loaded VectorStore instance
        """
        with open(filepath, 'rb') as f:
            data = pickle.load(f)

        # Create a new instance
        store = cls(dimension=data['dimension'])
        store.index = data['index']
        store.chunks = data['chunks']
        store.chunk_ids = data['chunk_ids']

        return store


class CVEmbedder:
    def __init__(self):
        """Initialize the CV embedder with both embedding generator and vector store"""
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = None

    def embed_cv_chunks(self, chunks: List[Dict[str, Any]]) -> VectorStore:
        """
        Embed CV chunks and store them in a vector store

        Args:
            chunks: List of CV chunks to embed

        Returns:
            VectorStore containing embedded chunks
        """
        if not chunks:
            raise ValueError("No chunks provided for embedding")

        # Extract text from chunks
        texts = [chunk['text'] for chunk in chunks]

        # Generate embeddings
        embeddings = self.embedding_generator.generate_embeddings(texts)

        # Create and populate vector store
        self.vector_store = VectorStore(dimension=embeddings.shape[1])
        self.vector_store.add_embeddings(embeddings, chunks)

        return self.vector_store

    def embed_job_description(self, job_description: str) -> np.ndarray:
        """
        Embed a job description

        Args:
            job_description: Job description text

        Returns:
            Embedding vector for the job description
        """
        return self.embedding_generator.embed_single_text(job_description)

    def search_relevant_chunks(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for relevant CV chunks based on a query (job description or user question)

        Args:
            query: Query text to search for
            k: Number of relevant chunks to return

        Returns:
            List of relevant chunks with metadata
        """
        if self.vector_store is None:
            raise ValueError(
                "Vector store not initialized. Please embed CV chunks first.")

        # Generate embedding for the query
        query_embedding = self.embedding_generator.embed_single_text(query)

        # Search for relevant chunks
        return self.vector_store.search(query_embedding, k=k)
