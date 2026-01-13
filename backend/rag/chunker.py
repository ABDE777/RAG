import uuid
from typing import List, Dict, Any
from transformers import AutoTokenizer


class SemanticChunker:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
                 chunk_size: int = 300, overlap: int = 50):
        """
        Initialize the semantic chunker

        Args:
            model_name: Name of the sentence transformer model to use for tokenization
            chunk_size: Target chunk size in tokens
            overlap: Overlap between chunks in tokens
        """
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.chunk_size = chunk_size
        self.overlap = overlap

    def _tokenize(self, text: str) -> List[int]:
        """Tokenize text using the specified tokenizer"""
        return self.tokenizer.encode(text, truncation=False, padding=False)

    def _detokenize(self, tokens: List[int]) -> str:
        """Convert tokens back to text"""
        return self.tokenizer.decode(tokens, skip_special_tokens=True)

    def chunk_text(self, text: str, section: str = "unknown") -> List[Dict[str, Any]]:
        """
        Chunk text into segments of approximately chunk_size tokens with overlap

        Args:
            text: Text to be chunked
            section: Section identifier for the text

        Returns:
            List of dictionaries containing chunk information
        """
        if not text.strip():
            return []

        tokens = self._tokenize(text)
        chunks = []

        start_idx = 0
        while start_idx < len(tokens):
            # Calculate end index for the chunk
            end_idx = min(start_idx + self.chunk_size, len(tokens))

            # Get the tokens for this chunk
            chunk_tokens = tokens[start_idx:end_idx]

            # Convert tokens back to text
            chunk_text = self._detokenize(chunk_tokens)

            # Create chunk with metadata
            chunk = {
                "chunk_id": str(uuid.uuid4()),
                "text": chunk_text,
                "section": section,
                "start_token": start_idx,
                "end_token": end_idx,
                "total_tokens": len(chunk_tokens)
            }

            chunks.append(chunk)

            # Move start index forward by chunk_size minus overlap
            start_idx = end_idx - self.overlap

            # Prevent infinite loop if overlap is too large
            if start_idx >= end_idx:
                start_idx = end_idx

        return chunks

    def chunk_cv_sections(self, cv_sections: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Chunk all sections of a CV

        Args:
            cv_sections: Dictionary with CV sections

        Returns:
            List of all chunks from all sections
        """
        all_chunks = []

        for section_name, section_text in cv_sections.items():
            if section_text.strip():  # Only chunk non-empty sections
                section_chunks = self.chunk_text(
                    section_text, section=section_name)
                all_chunks.extend(section_chunks)

        return all_chunks


def chunk_cv_data(cv_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Main function to chunk CV data

    Args:
        cv_data: Dictionary containing CV sections

    Returns:
        List of chunk dictionaries
    """
    chunker = SemanticChunker()

    # Extract sections from CV data
    cv_sections = cv_data.get('sections', {})

    # Chunk the CV sections
    chunks = chunker.chunk_cv_sections(cv_sections)

    return chunks
