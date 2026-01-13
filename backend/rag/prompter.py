from typing import List, Dict, Any
from jinja2 import Template
import json


class LLMPrompter:
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize the LLM prompter

        Args:
            api_key: OpenAI API key (if using OpenAI)
            model: Model name to use
        """
        # Store API key for later use if needed
        self.api_key = api_key
        self.model = model

        # Define the system prompt as specified
        self.system_prompt = """You are an expert ATS resume reviewer, recruiter, and career coach.
You deeply understand:

Applicant Tracking Systems (ATS)
Role-specific skill requirements
Resume keyword optimization
Hiring manager expectations

You must:

Base all feedback on the provided CV content
Compare strictly against the given job description
Never invent experience the candidate does not have
Focus on improving alignment, clarity, and ATS compatibility"""

    def generate_report_prompt(self, job_description: str, cv_chunks: List[Dict[str, Any]], cv_full: Dict[str, Any] = None) -> str:
        """
        Generate the prompt for creating a structured improvement report

        Args:
            job_description: The job description to compare against
            cv_chunks: Retrieved CV chunks relevant to the job
            cv_full: Full CV data (optional)

        Returns:
            Formatted prompt string
        """
        cv_content = "\n\n".join(
            [f"Section: {chunk['section']}\nContent: {chunk['text']}" for chunk in cv_chunks])

        if cv_full:
            # Include full CV sections if available
            full_cv_text = ""
            for section_name, section_content in cv_full.get('sections', {}).items():
                if section_content.strip():
                    full_cv_text += f"## {section_name.title()}\n{section_content}\n\n"
            cv_content = full_cv_text

        template = Template("""
Generate a detailed ATS-optimized CV improvement report comparing the provided CV to the job description.

JOB DESCRIPTION:
{{ job_description }}

CV CONTENT:
{{ cv_content }}

Based on the CV content and job description, generate a structured report with the following sections:

1. Overall Match Score
Percentage (0–100) and short explanation

2. Missing & Weak Skills
- Hard skills
- Soft skills
- Tools / technologies

3. ATS Keyword Optimization
- Missing keywords
- Weak keyword usage
- Section naming issues

4. Section-by-Section Improvements
- Summary rewrite suggestions
- Experience bullet improvements
- Skills section restructuring

5. Role Alignment Issues
- Seniority mismatch
- Domain gaps
- Tooling gaps

6. Action Plan
- High-priority fixes
- Medium-priority fixes
- Optional improvements

Be specific and actionable in your recommendations. Reference actual content from the CV when making suggestions.
""")

        return template.render(
            job_description=job_description,
            cv_content=cv_content
        )

    def generate_chat_response_prompt(self, job_description: str, cv_chunks: List[Dict[str, Any]],
                                      user_query: str, chat_history: List[Dict[str, str]] = None) -> str:
        """
        Generate the prompt for creating a chat response

        Args:
            job_description: The job description to compare against
            cv_chunks: Retrieved CV chunks relevant to the query
            user_query: User's specific question
            chat_history: Previous chat history (optional)

        Returns:
            Formatted prompt string
        """
        cv_content = "\n\n".join(
            [f"Section: {chunk['section']}\nContent: {chunk['text']}" for chunk in cv_chunks])

        chat_history_str = ""
        if chat_history:
            for msg in chat_history:
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                chat_history_str += f"{role.capitalize()}: {content}\n"

        template = Template("""
You are an expert ATS resume reviewer, recruiter, and career coach.
You deeply understand:

Applicant Tracking Systems (ATS)
Role-specific skill requirements
Resume keyword optimization
Hiring manager expectations

You must:

Base all feedback on the provided CV content
Compare strictly against the given job description
Never invent experience the candidate does not have
Focus on improving alignment, clarity, and ATS compatibility

JOB DESCRIPTION:
{{ job_description }}

RELEVANT CV CONTENT:
{{ cv_content }}

CHAT HISTORY:
{{ chat_history }}

USER QUERY:
{{ user_query }}

Based on the CV content, job description, and user's query, provide a helpful response. Be specific and reference actual content from the CV when making suggestions. Address the user's question directly while maintaining focus on CV improvement and ATS optimization.
""")

        return template.render(
            job_description=job_description,
            cv_content=cv_content,
            chat_history=chat_history_str,
            user_query=user_query
        )

    def call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """
        Placeholder for calling the LLM with the given prompts

        Args:
            system_prompt: System role prompt
            user_prompt: User query prompt

        Returns:
            LLM response
        """
        # In a real implementation, this would connect to an LLM API
        # For now, we'll return a structured response indicating what would be sent
        request_data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 2048
        }
        return f"LLM Request would be sent with: {json.dumps(request_data, indent=2)[:500]}..."


class MockLLMPrompter:
    """
    A mock version of the LLM prompter for testing without an API key
    """

    def __init__(self, model: str = "mock-model"):
        self.model = model
        self.system_prompt = """You are an expert ATS resume reviewer, recruiter, and career coach.
You deeply understand:

Applicant Tracking Systems (ATS)
Role-specific skill requirements
Resume keyword optimization
Hiring manager expectations

You must:

Base all feedback on the provided CV content
Compare strictly against the given job description
Never invent experience the candidate does not have
Focus on improving alignment, clarity, and ATS compatibility"""

    def generate_report_prompt(self, job_description: str, cv_chunks: List[Dict[str, Any]], cv_full: Dict[str, Any] = None) -> str:
        cv_content = "\n\n".join(
            [f"Section: {chunk['section']}\nContent: {chunk['text']}" for chunk in cv_chunks])

        if cv_full:
            full_cv_text = ""
            for section_name, section_content in cv_full.get('sections', {}).items():
                if section_content.strip():
                    full_cv_text += f"## {section_name.title()}\n{section_content}\n\n"
            cv_content = full_cv_text

        template = Template("""
Generate a detailed ATS-optimized CV improvement report comparing the provided CV to the job description.

JOB DESCRIPTION:
{{ job_description }}

CV CONTENT:
{{ cv_content }}

Based on the CV content and job description, generate a structured report with the following sections:

1. Overall Match Score
Percentage (0–100) and short explanation

2. Missing & Weak Skills
- Hard skills
- Soft skills
- Tools / technologies

3. ATS Keyword Optimization
- Missing keywords
- Weak keyword usage
- Section naming issues

4. Section-by-Section Improvements
- Summary rewrite suggestions
- Experience bullet improvements
- Skills section restructuring

5. Role Alignment Issues
- Seniority mismatch
- Domain gaps
- Tooling gaps

6. Action Plan
- High-priority fixes
- Medium-priority fixes
- Optional improvements

Be specific and actionable in your recommendations. Reference actual content from the CV when making suggestions.
""")

        return template.render(
            job_description=job_description,
            cv_content=cv_content
        )

    def generate_chat_response_prompt(self, job_description: str, cv_chunks: List[Dict[str, Any]],
                                      user_query: str, chat_history: List[Dict[str, str]] = None) -> str:
        cv_content = "\n\n".join(
            [f"Section: {chunk['section']}\nContent: {chunk['text']}" for chunk in cv_chunks])

        chat_history_str = ""
        if chat_history:
            for msg in chat_history:
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                chat_history_str += f"{role.capitalize()}: {content}\n"

        template = Template("""
You are an expert ATS resume reviewer, recruiter, and career coach.
You deeply understand:

Applicant Tracking Systems (ATS)
Role-specific skill requirements
Resume keyword optimization
Hiring manager expectations

You must:

Base all feedback on the provided CV content
Compare strictly against the given job description
Never invent experience the candidate does not have
Focus on improving alignment, clarity, and ATS compatibility

JOB DESCRIPTION:
{{ job_description }}

RELEVANT CV CONTENT:
{{ cv_content }}

CHAT HISTORY:
{{ chat_history }}

USER QUERY:
{{ user_query }}

Based on the CV content, job description, and user's query, provide a helpful response. Be specific and reference actual content from the CV when making suggestions. Address the user's question directly while maintaining focus on CV improvement and ATS optimization.
""")

        return template.render(
            job_description=job_description,
            cv_content=cv_content,
            chat_history=chat_history_str,
            user_query=user_query
        )

    def call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """
        Mock implementation of LLM call
        """
        return f"Mock LLM Response:\nSystem: {system_prompt[:100]}...\nUser: {user_prompt[:100]}..."


def get_prompter(use_mock: bool = True, api_key: str = None):
    """
    Factory function to get appropriate prompter instance

    Args:
        use_mock: Whether to use mock prompter for testing
        api_key: API key for real LLM (if not using mock)

    Returns:
        Appropriate prompter instance
    """
    if use_mock:
        return MockLLMPrompter()
    else:
        return LLMPrompter(api_key=api_key)
