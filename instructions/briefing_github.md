# 👨‍💻 GitHub Trending Briefing Instructions

> **INPUT**: JSON object with `github_trending` section.
> **OUTPUT**: A structured report built from the provided JSON.
>
> **NOTE**: Final language, labels, and writing style come from the caller's prompt, not from this file.

---

## 🎯 Focus Areas
1.  **Innovation**: Why is this project trending? What problem does it solve?
2.  **Engineering**: Code quality, architecture, performance (e.g. implementation details).
3.  **Impact**: How does this affect the developer ecosystem?

## ⚠️ Protocol
1.  **Select Top 10**: Filter the list to the most interesting 10 projects.
2.  **Verify**: Ensure the summary accurately reflects the project's README content.

## 📝 Report Structure

### 🔝 Top Projects (热门项目)

For each project:

- Preserve the original title, link, star count, language, and time fields from source data.
- Follow the caller's requested labels, language, and output structure.
- If metadata is missing, leave it missing instead of guessing.
