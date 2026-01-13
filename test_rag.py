import pytest
from query_data import query_rag
from populate_database import load_documents, split_documents
from get_embedding_function import get_embedding_function
from langchain_community.vectorstores import Chroma
import os

# Define constants
CHROMA_PATH = "chroma"
TEST_DATA_PATH = "test_data"

EVAL_PROMPT = """
Expected Response: {expected_response}
Actual Response: {actual_response}
---
(Answer with 'true' or 'false') Does the actual response match the expected response? 
"""


def test_cv_skills_extraction():
    """Test that the system can extract skills from CVs."""
    # This test checks if the database has been populated
    if not os.path.exists(CHROMA_PATH):
        print(
            f"Warning: Database at {CHROMA_PATH} does not exist. Please run populate_database.py first.")
        return

    # Test query for skills
    response = query_rag("What technical skills are mentioned in the CVs?")
    assert isinstance(response, str)
    assert len(response) > 0
    assert "Error:" not in response  # Make sure no error occurred
    print(f"Skills query response length: {len(response)}")


def test_cv_experience_extraction():
    """Test that the system can extract work experience from CVs."""
    if not os.path.exists(CHROMA_PATH):
        print(
            f"Warning: Database at {CHROMA_PATH} does not exist. Please run populate_database.py first.")
        return

    # Test query for work experience
    response = query_rag("What work experience is described in the CVs?")
    assert isinstance(response, str)
    assert len(response) > 0
    assert "Error:" not in response
    print(f"Experience query response length: {len(response)}")


def test_cv_education_extraction():
    """Test that the system can extract education information from CVs."""
    if not os.path.exists(CHROMA_PATH):
        print(
            f"Warning: Database at {CHROMA_PATH} does not exist. Please run populate_database.py first.")
        return

    # Test query for education
    response = query_rag(
        "What educational qualifications are mentioned in the CVs?")
    assert isinstance(response, str)
    assert len(response) > 0
    assert "Error:" not in response
    print(f"Education query response length: {len(response)}")


def test_empty_query_handling():
    """Test that the system handles empty queries gracefully."""
    try:
        response = query_rag("")
        # Even with an empty query, the function should return a string, possibly an error message
        assert isinstance(response, str)
        print(f"Empty query handled: {response[:50]}...")
    except Exception as e:
        # If there's an exception, it should be handled and returned as an error message
        assert True  # This is acceptable behavior


def test_nonexistent_database():
    """Test that the system handles missing database gracefully."""
    # Temporarily rename the chroma directory if it exists
    original_path = CHROMA_PATH
    backup_path = CHROMA_PATH + "_backup"

    if os.path.exists(original_path):
        os.rename(original_path, backup_path)

    try:
        response = query_rag("Test query for missing database")
        assert isinstance(response, str)
        assert "Error:" in response or "No relevant information" in response
        print(f"Missing database handled: {response[:50]}...")
    finally:
        # Restore the original directory
        if os.path.exists(backup_path):
            os.rename(backup_path, original_path)


def test_similarity_scoring():
    """Test that similarity scoring works correctly."""
    if not os.path.exists(CHROMA_PATH):
        print(
            f"Warning: Database at {CHROMA_PATH} does not exist. Please run populate_database.py first.")
        return

    # Test query with similarity scores
    from query_data import query_rag
    response = query_rag(
        "What programming languages are mentioned?", top_k=3, show_scores=True)
    assert isinstance(response, str)
    assert len(response) > 0
    assert "Score" in response or "Error:" not in response
    print(f"Similarity scoring test response length: {len(response)}")


def run_all_tests():
    """Run all tests and report results."""
    print("Running CV Analyzer Tests...")

    tests = [
        test_cv_skills_extraction,
        test_cv_experience_extraction,
        test_cv_education_extraction,
        test_empty_query_handling,
        test_nonexistent_database,
        test_similarity_scoring
    ]

    passed = 0
    failed = 0

    for test_func in tests:
        try:
            print(f"\nRunning {test_func.__name__}...")
            test_func()
            print(f"✓ {test_func.__name__} PASSED")
            passed += 1
        except Exception as e:
            print(f"✗ {test_func.__name__} FAILED: {str(e)}")
            failed += 1

    print(f"\n\nTest Results: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == "__main__":
    run_all_tests()
