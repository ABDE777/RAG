from langchain_community.embeddings.sentence_transformer import SentenceTransformerEmbeddings


def get_embedding_function():
    # For local embeddings without external dependencies
    embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    return embeddings
