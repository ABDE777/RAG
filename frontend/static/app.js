class CVAnalyzerApp {
  constructor() {
    this.sessionId = this.generateSessionId();
    this.initializeElements();
    this.bindEvents();
  }

  generateSessionId() {
    return (
      "session_" + Date.now() + "_" + Math.random().toString(36).substr(2, 9)
    );
  }

  initializeElements() {
    this.cvFileInput = document.getElementById("cv-file");
    this.uploadCvBtn = document.getElementById("upload-cv-btn");
    this.jobDescriptionTextarea = document.getElementById("job-description");
    this.submitJobBtn = document.getElementById("submit-job-btn");
    this.generateReportBtn = document.getElementById("generate-report-btn");
    this.chatInput = document.getElementById("chat-input");
    this.sendChatBtn = document.getElementById("send-chat-btn");
    this.chatHistory = document.getElementById("chat-history");
    this.reportContent = document.getElementById("report-content");
    this.statusMessage = document.getElementById("status-message");
    this.uploadSection = document.getElementById("upload-section");
    this.reportSection = document.getElementById("report-section");
    this.chatSection = document.getElementById("chat-section");
  }

  bindEvents() {
    this.uploadCvBtn.addEventListener("click", () => this.uploadCV());
    this.submitJobBtn.addEventListener("click", () =>
      this.submitJobDescription()
    );
    this.generateReportBtn.addEventListener("click", () =>
      this.generateReport()
    );
    this.sendChatBtn.addEventListener("click", () => this.sendChatMessage());

    // Allow sending chat message with Enter key
    this.chatInput.addEventListener("keypress", (e) => {
      if (e.key === "Enter") {
        this.sendChatMessage();
      }
    });
  }

  async uploadCV() {
    const file = this.cvFileInput.files[0];
    if (!file) {
      this.showStatus("Please select a CV file first", "error");
      return;
    }

    // Check file type
    const allowedTypes = [
      "application/pdf",
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ];
    if (!allowedTypes.includes(file.type)) {
      this.showStatus("Please upload a PDF or DOCX file", "error");
      return;
    }

    // Check file size (5MB limit)
    if (file.size > 5 * 1024 * 1024) {
      this.showStatus("File size exceeds 5MB limit", "error");
      return;
    }

    this.showStatus("Uploading CV...", "info");

    const formData = new FormData();
    formData.append("file", file);
    formData.append("session_id", this.sessionId);

    try {
      const response = await fetch("/api/upload-cv", {
        method: "POST",
        body: formData,
      });

      const result = await response.json();

      if (response.ok) {
        this.showStatus("CV uploaded successfully!", "success");
        // Show report and chat sections after successful upload
        this.reportSection.classList.remove("hidden");
        this.chatSection.classList.remove("hidden");
      } else {
        this.showStatus(`Error: ${result.error || "Upload failed"}`, "error");
      }
    } catch (error) {
      this.showStatus(`Error: ${error.message}`, "error");
    }
  }

  async submitJobDescription() {
    const jobDescription = this.jobDescriptionTextarea.value.trim();
    if (!jobDescription) {
      this.showStatus("Please enter a job description", "error");
      return;
    }

    this.showStatus("Submitting job description...", "info");

    try {
      const response = await fetch("/api/submit-job", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          job_description: jobDescription,
          session_id: this.sessionId,
        }),
      });

      const result = await response.json();

      if (response.ok) {
        this.showStatus("Job description submitted successfully!", "success");
        // Show report and chat sections after successful submission
        this.reportSection.classList.remove("hidden");
        this.chatSection.classList.remove("hidden");
      } else {
        this.showStatus(
          `Error: ${result.error || "Submission failed"}`,
          "error"
        );
      }
    } catch (error) {
      this.showStatus(`Error: ${error.message}`, "error");
    }
  }

  async generateReport() {
    this.showStatus("Generating report...", "info");

    try {
      const response = await fetch("/api/generate-report", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          session_id: this.sessionId,
        }),
      });

      const result = await response.json();

      if (response.ok) {
        this.showStatus("Report generated successfully!", "success");
        this.displayReport(result.report);
      } else {
        this.showStatus(
          `Error: ${result.error || "Report generation failed"}`,
          "error"
        );
      }
    } catch (error) {
      this.showStatus(`Error: ${error.message}`, "error");
    }
  }

  async sendChatMessage() {
    const message = this.chatInput.value.trim();
    if (!message) {
      this.showStatus("Please enter a message", "error");
      return;
    }

    // Add user message to chat
    this.addChatMessage("user", message);
    this.chatInput.value = "";

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: message,
          session_id: this.sessionId,
        }),
      });

      const result = await response.json();

      if (response.ok) {
        this.addChatMessage("assistant", result.response);
      } else {
        this.addChatMessage(
          "assistant",
          `Error: ${result.error || "Chat request failed"}`
        );
      }
    } catch (error) {
      this.addChatMessage("assistant", `Error: ${error.message}`);
    }
  }

  displayReport(report) {
    // Convert the report object to a readable format
    let reportHtml = "<h3>CV Improvement Report</h3>";

    if (report.overall_match_score) {
      reportHtml += `<h4>Overall Match Score</h4>`;
      reportHtml += `<p><strong>${report.overall_match_score.percentage}%</strong> - ${report.overall_match_score.explanation}</p>`;
    }

    if (report.missing_weak_skills) {
      reportHtml += `<h4>Missing & Weak Skills</h4>`;
      reportHtml += `<h5>Hard Skills:</h5><p>${report.missing_weak_skills.hard_skills.join(
        ", "
      )}</p>`;
      reportHtml += `<h5>Soft Skills:</h5><p>${report.missing_weak_skills.soft_skills.join(
        ", "
      )}</p>`;
      reportHtml += `<h5>Tools & Technologies:</h5><p>${report.missing_weak_skills.tools_technologies.join(
        ", "
      )}</p>`;
    }

    if (report.ats_keyword_optimization) {
      reportHtml += `<h4>ATS Keyword Optimization</h4>`;
      reportHtml += `<h5>Missing Keywords:</h5><p>${report.ats_keyword_optimization.missing_keywords.join(
        ", "
      )}</p>`;
      reportHtml += `<h5>Weak Keyword Usage:</h5><p>${report.ats_keyword_optimization.weak_keyword_usage.join(
        ", "
      )}</p>`;
      reportHtml += `<h5>Section Naming Issues:</h5><p>${report.ats_keyword_optimization.section_naming_issues.join(
        ", "
      )}</p>`;
    }

    if (report.section_by_section_improvements) {
      reportHtml += `<h4>Section-by-Section Improvements</h4>`;
      reportHtml += `<h5>Summary Rewrite Suggestions:</h5><p>${report.section_by_section_improvements.summary_rewrite_suggestions.join(
        "<br>"
      )}</p>`;
      reportHtml += `<h5>Experience Bullet Improvements:</h5><p>${report.section_by_section_improvements.experience_bullet_improvements.join(
        "<br>"
      )}</p>`;
      reportHtml += `<h5>Skills Section Restructuring:</h5><p>${report.section_by_section_improvements.skills_section_restructuring.join(
        "<br>"
      )}</p>`;
    }

    if (report.role_alignment_issues) {
      reportHtml += `<h4>Role Alignment Issues</h4>`;
      reportHtml += `<h5>Seniority Mismatch:</h5><p>${report.role_alignment_issues.seniority_mismatch.join(
        ", "
      )}</p>`;
      reportHtml += `<h5>Domain Gaps:</h5><p>${report.role_alignment_issues.domain_gaps.join(
        ", "
      )}</p>`;
      reportHtml += `<h5>Tooling Gaps:</h5><p>${report.role_alignment_issues.tooling_gaps.join(
        ", "
      )}</p>`;
    }

    if (report.action_plan) {
      reportHtml += `<h4>Action Plan</h4>`;
      reportHtml += `<h5>High Priority Fixes:</h5><p>${report.action_plan.high_priority_fixes.join(
        "<br>"
      )}</p>`;
      reportHtml += `<h5>Medium Priority Fixes:</h5><p>${report.action_plan.medium_priority_fixes.join(
        "<br>"
      )}</p>`;
      reportHtml += `<h5>Optional Improvements:</h5><p>${report.action_plan.optional_improvements.join(
        "<br>"
      )}</p>`;
    }

    this.reportContent.innerHTML = reportHtml;
  }

  addChatMessage(role, content) {
    const messageDiv = document.createElement("div");
    messageDiv.classList.add("chat-message", role);
    messageDiv.innerHTML = `<strong>${
      role === "user" ? "You:" : "Advisor:"
    }</strong> ${content}`;
    this.chatHistory.appendChild(messageDiv);

    // Scroll to bottom
    this.chatHistory.scrollTop = this.chatHistory.scrollHeight;
  }

  showStatus(message, type) {
    this.statusMessage.textContent = message;
    this.statusMessage.className = `status-message ${type}`;
    this.statusMessage.classList.remove("hidden");

    // Auto-hide success messages after 3 seconds
    if (type === "success") {
      setTimeout(() => {
        this.statusMessage.classList.add("hidden");
      }, 3000);
    }
  }
}

// Initialize the app when the page loads
document.addEventListener("DOMContentLoaded", () => {
  new CVAnalyzerApp();
});
