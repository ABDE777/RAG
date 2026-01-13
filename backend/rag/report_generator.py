from typing import Dict, Any, List
import markdown
import json
from .retriever import RAGRetriever
from .prompter import get_prompter


class ReportGenerator:
    def __init__(self):
        """Initialize the report generator"""
        self.rag_retriever = None
        self.prompter = get_prompter(use_mock=True)  # Using mock for now

    def set_rag_pipeline(self, rag_retriever: RAGRetriever):
        """
        Set the RAG pipeline for report generation

        Args:
            rag_retriever: RAGRetriever instance
        """
        self.rag_retriever = rag_retriever

    def generate_report(self, job_description: str, cv_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a structured CV improvement report

        Args:
            job_description: The job description to compare against
            cv_data: Dictionary containing CV sections and metadata

        Returns:
            Dictionary containing the structured report
        """
        if not self.rag_retriever:
            raise ValueError(
                "RAG pipeline not set. Call set_rag_pipeline first.")

        # Retrieve relevant chunks for report generation
        relevant_chunks = self.rag_retriever.retrieve_for_report_generation()

        # Generate the prompt for the LLM
        user_prompt = self.prompter.generate_report_prompt(
            job_description=job_description,
            cv_chunks=relevant_chunks,
            cv_full=cv_data
        )

        # Get the LLM response
        llm_response = self.prompter.call_llm(
            system_prompt=self.prompter.system_prompt,
            user_prompt=user_prompt
        )

        # Parse the response into structured sections
        structured_report = self._parse_llm_response(
            llm_response, job_description, cv_data)

        return structured_report

    def _parse_llm_response(self, llm_response: str, job_description: str, cv_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse the LLM response into structured report sections

        Args:
            llm_response: Raw response from the LLM
            job_description: Original job description
            cv_data: Original CV data

        Returns:
            Dictionary with structured report sections
        """
        # For now, we'll create a mock structured report
        # In a real implementation, this would parse the actual LLM response

        # Calculate a mock match score based on keyword overlap
        match_score = self._calculate_match_score(job_description, cv_data)

        report = {
            "overall_match_score": {
                "percentage": match_score,
                "explanation": f"The CV has a {match_score}% match with the job requirements based on keyword overlap and skill alignment."
            },
            "missing_weak_skills": {
                "hard_skills": ["Specific hard skills that are missing"],
                "soft_skills": ["Communication, Leadership, etc."],
                "tools_technologies": ["Specific tools mentioned in job but not in CV"]
            },
            "ats_keyword_optimization": {
                "missing_keywords": ["Keywords from job description not in CV"],
                "weak_keyword_usage": ["Keywords present but not optimally used"],
                "section_naming_issues": ["Issues with section headers for ATS"]
            },
            "section_by_section_improvements": {
                "summary_rewrite_suggestions": ["Suggestions for summary section"],
                "experience_bullet_improvements": ["Suggestions for experience bullets"],
                "skills_section_restructuring": ["Suggestions for skills organization"]
            },
            "role_alignment_issues": {
                "seniority_mismatch": ["Issues with experience level"],
                "domain_gaps": ["Domain knowledge gaps"],
                "tooling_gaps": ["Technology gaps"]
            },
            "action_plan": {
                "high_priority_fixes": ["Critical issues to address first"],
                "medium_priority_fixes": ["Important but not critical changes"],
                "optional_improvements": ["Nice-to-have enhancements"]
            },
            "raw_llm_response": llm_response
        }

        return report

    def _calculate_match_score(self, job_description: str, cv_data: Dict[str, Any]) -> int:
        """
        Calculate a mock match score based on keyword overlap

        Args:
            job_description: Job description text
            cv_data: CV data dictionary

        Returns:
            Match score as percentage (0-100)
        """
        # Extract keywords from job description (simplified approach)
        job_keywords = set(job_description.lower().split())

        # Extract content from CV sections
        cv_content = ""
        for section_content in cv_data.get('sections', {}).values():
            cv_content += " " + section_content
        cv_keywords = set(cv_content.lower().split())

        # Calculate overlap
        if not job_keywords:
            return 0

        overlap = len(job_keywords.intersection(cv_keywords))
        match_score = int((overlap / len(job_keywords)) * 100)

        # Ensure score is between 0 and 100
        return min(100, max(0, match_score))

    def generate_markdown_report(self, structured_report: Dict[str, Any]) -> str:
        """
        Convert structured report to markdown format

        Args:
            structured_report: Dictionary with structured report data

        Returns:
            Markdown formatted report string
        """
        report = []

        # Overall Match Score
        score_data = structured_report.get("overall_match_score", {})
        report.append(f"# CV Improvement Report\n")
        report.append(f"## Overall Match Score\n")
        report.append(
            f"**{score_data.get('percentage', 0)}%** - {score_data.get('explanation', '')}\n")

        # Missing & Weak Skills
        skills_data = structured_report.get("missing_weak_skills", {})
        report.append(f"## Missing & Weak Skills\n")
        report.append(
            f"### Hard Skills\n- {format_list(skills_data.get('hard_skills', []))}\n")
        report.append(
            f"### Soft Skills\n- {format_list(skills_data.get('soft_skills', []))}\n")
        report.append(
            f"### Tools & Technologies\n- {format_list(skills_data.get('tools_technologies', []))}\n")

        # ATS Keyword Optimization
        ats_data = structured_report.get("ats_keyword_optimization", {})
        report.append(f"## ATS Keyword Optimization\n")
        report.append(
            f"### Missing Keywords\n- {format_list(ats_data.get('missing_keywords', []))}\n")
        report.append(
            f"### Weak Keyword Usage\n- {format_list(ats_data.get('weak_keyword_usage', []))}\n")
        report.append(
            f"### Section Naming Issues\n- {format_list(ats_data.get('section_naming_issues', []))}\n")

        # Section-by-Section Improvements
        section_data = structured_report.get(
            "section_by_section_improvements", {})
        report.append(f"## Section-by-Section Improvements\n")
        report.append(
            f"### Summary Rewrite Suggestions\n- {format_list(section_data.get('summary_rewrite_suggestions', []))}\n")
        report.append(
            f"### Experience Bullet Improvements\n- {format_list(section_data.get('experience_bullet_improvements', []))}\n")
        report.append(
            f"### Skills Section Restructuring\n- {format_list(section_data.get('skills_section_restructuring', []))}\n")

        # Role Alignment Issues
        alignment_data = structured_report.get("role_alignment_issues", {})
        report.append(f"## Role Alignment Issues\n")
        report.append(
            f"### Seniority Mismatch\n- {format_list(alignment_data.get('seniority_mismatch', []))}\n")
        report.append(
            f"### Domain Gaps\n- {format_list(alignment_data.get('domain_gaps', []))}\n")
        report.append(
            f"### Tooling Gaps\n- {format_list(alignment_data.get('tooling_gaps', []))}\n")

        # Action Plan
        action_data = structured_report.get("action_plan", {})
        report.append(f"## Action Plan\n")
        report.append(
            f"### High Priority Fixes\n- {format_list(action_data.get('high_priority_fixes', []))}\n")
        report.append(
            f"### Medium Priority Fixes\n- {format_list(action_data.get('medium_priority_fixes', []))}\n")
        report.append(
            f"### Optional Improvements\n- {format_list(action_data.get('optional_improvements', []))}\n")

        # Raw response (for debugging)
        raw_response = structured_report.get("raw_llm_response", "")
        if raw_response:
            report.append(f"## Raw LLM Response\n{raw_response}\n")

        return "\n".join(report)


def format_list(items: List[str]) -> str:
    """
    Format a list of items for markdown

    Args:
        items: List of strings to format

    Returns:
        Formatted string
    """
    if not items:
        return "None identified"
    return "\n- ".join(items)


def create_report_generator() -> ReportGenerator:
    """
    Factory function to create a report generator

    Returns:
        ReportGenerator instance
    """
    return ReportGenerator()
