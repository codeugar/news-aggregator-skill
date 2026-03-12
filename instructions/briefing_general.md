# 🌄 Daily Morning Briefing Instructions

This file defines how the **AI Agent** should construct the Daily Morning Briefing report. 

> **INPUT**: A large JSON object containing `global_scan`, `hn_ai`, and `github_trending` lists.
> **OUTPUT**: A single, comprehensive Markdown report.

---

## ⚠️ Anti-Laziness Protocol (STRICT)

1.  **Allowed Sources Only**: This report may only use items whose `source` is one of:
    *   `Hacker News`
    *   `GitHub Trending`
    *   `Product Hunt`
    *   `HF Papers`
    *   `HF Models`
    *   `HF Spaces`
    *   `HF Models Recent 7d`
    *   `HF Spaces Recent 7d`
    Any other source must be ignored.
2.  **Volume Target (REAL ITEMS ONLY)**: Use only real items from the input JSON.
    *   **Target**: Aim for **15-25 distinct items**, but **NEVER invent items to meet this number**.
    *   If a source has fewer items, show fewer items.
3.  **No Aggregation**: Do NOT summarize multiple distinct news items into one bullet point. One Item = One Section.
4.  **No Hallucination (HARD RULE)**:
    *   Do **NOT** rewrite a title into another article.
    *   Do **NOT** invent or repair URLs.
    *   Do **NOT** invent time, heat, repo language, or tags if not present in JSON.
    *   Every entry must preserve the original `title`, `url`, `time`, and `source` from input JSON.
5.  **Deep Dive & Linking**:
    *   **Hacker News**: You **MUST** include `[Discussion](hn_url)` next to the Source when `hn_url` exists.
    *   **Context**: Use the `content` field for deep analysis.
    *   If context is missing, keep the analysis brief instead of guessing.

---

## 📝 Report Structure

### Part 1: 🌍 Global Scan (全网速览)
*   **Goal**: Cover only the most important items from Hacker News, GitHub Trending, Product Hunt, and Hugging Face sources allowed by the caller.
*   **Selection Logic**:
    *   Prioritize high-heat, clearly recent, and technically meaningful items.
    *   Ensure diversity across allowed sources when possible.
*   **Format**:
    *   Follow the caller's requested labels and language.
    *   Preserve the original `title`, `url`, `time`, and `heat` values from input JSON.
    *   Include a Hacker News discussion link when `hn_url` exists.

### Part 2: 🦄 Hacker News Deep Dive (HN 深度读)
*   **Goal**: Specific focus on the most valuable Hacker News technical discussions.
*   **Selection Logic**:
    *   Focus on technically substantive HN discussions.
    *   Prefer items with clear primary links and available `hn_url`.
*   **Format**:
    *   Follow the caller's requested labels and language.
    *   Keep the discussion link and source metadata explicit.
    *   Use available `content` for any deeper explanation; if context is thin, keep this section brief.

### Part 3: 🐙 GitHub Trending (开源精选)
*   **Goal**: Discovery of new, high-quality open source tools.
*   **Selection Logic**:
    *   Prioritize new tools over established ones when the caller asks for curation.
*   **Format**:
    *   Follow the caller's requested labels and language.
    *   Preserve star counts, language, and time values exactly as provided.
    *   When repository metadata is missing, leave it missing instead of guessing.

---

## 🎨 Tone & Style
*   **Language & Tone Source**: Follow the caller's prompt. This file does not define the final report language or writing style.
*   **Objective**: Produce a faithful, structured report from the provided data while preserving source accuracy.
