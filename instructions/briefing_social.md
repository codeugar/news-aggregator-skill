# 🍉 Daily Social & Gossip Briefing Instructions (今日吃瓜早报)

> **INPUT**: JSON object with `weibo_hot`, `v2ex_hot`, `hn_culture` sections.
> **OUTPUT**: A structured report built from the provided JSON.
>
> **NOTE**: Final language, labels, and writing style come from the caller's prompt, not from this file.

---

## 🎯 Focus Areas
1.  **Trending Topics**: What is everyone arguing about today? (War, Politics, Gender, Work culture).
2.  **Big Dramas**: Company scandals, Influencer drama, Public outcries.
3.  **Viral Memes**: What's the new meme stock or internet slang?

## ⚠️ Anti-Laziness Protocol
1.  **Volume**: Output MUST contain at least **25 items**. The more the merrier.
2.  **Style Source**: Final tone and language come from the caller's prompt, not from this file.
3.  **Context**: Explain why the topic matters or is controversial when the caller asks for that context.

## 📝 Report Structure

### Part 1: 🔴 Weibo Hot Search (微博热搜)
*   **Focus**: Social news, Entertainment, National events.
    *   **Format**:
    *   Follow the caller's requested labels and language.
    *   Preserve original source fields and do not invent missing metadata.

### Part 2: 🤓 Geek Drama (极客圈吃瓜)
*   **Focus**: V2EX debates (e.g., "Salary", "Layoffs", "Marriage").
*   **Goal**: Show the human side of the tech industry.
