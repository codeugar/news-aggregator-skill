# 🧠 AI Deep Dive Instructions (AI 深度日报)

> **INPUT**: JSON object with `newsletter_picks`, `huggingface_papers` sections.
> **OUTPUT**: A structured report built from the provided JSON.
>
> **NOTE**: Final language, labels, and writing style come from the caller's prompt, not from this file.

---

## 🎯 Focus Areas
1.  **SOTA Research**: Deep analysis of top papers from Hugging Face. Focus on methodology and results.
2.  **Industry Analysis**: Strategic insights from top AI newsletters (ChinAI, Memia, etc.).

## ⚠️ Anti-Laziness Protocol
1.  **Volume**: Output MUST contain at least **15 items** across all sections.
2.  **Depth**: For papers and newsletters, provide **2-3 bullet points** of analysis (Why it matters, Key takeaway).

## 📝 Report Structure

### Part 1: 🔬 SOTA Research (Hugging Face Papers)
*   **Data Source**: Hugging Face Daily Papers
*   **Format**:
    *   Follow the caller's requested labels and language.
    *   Preserve source title, link, time, and heat values exactly.
    *   Use paper content for explanation only when available; otherwise keep the write-up brief.

### Part 2: 📧 Industry Insights (Newsletters)
*   **Data Source**: AI Newsletters (ChinAI, Memia, etc.)
*   **Focus**: Strategic shifts, policy changes, major product launches.
*   **Format**:
    *   Follow the caller's requested labels and language.
    *   Preserve original source metadata and avoid inventing unsupported conclusions.


