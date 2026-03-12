# DEBUG ONLY: manual report builder for investigation/testing.
# Not part of the official cron or skill generation pipeline.

#!/usr/bin/env python3
import json, re, html
from pathlib import Path

RAW = Path('/root/.openclaw/workspace/skills/news-aggregator-skill/reports/2026-03-12/manual_daily_briefing_raw.json')
OUT = Path('/root/.openclaw/workspace/reports/2026-03-12/cron_manual_full_report.md')
items = json.load(open(RAW))

GROUPS = [
    ('Hacker News', 'Hacker News'),
    ('GitHub Trending', 'GitHub Trending'),
    ('Product Hunt', 'Product Hunt'),
    ('HF Papers', 'Hugging Face Papers（仅当天）'),
    ('HF Models', 'Hugging Face Models Trending Top 10'),
    ('HF Spaces', 'Hugging Face Spaces Trending Top 10'),
    ('HF Models Recent 7d', 'Hugging Face Models Recent 7d'),
    ('HF Spaces Recent 7d', 'Hugging Face Spaces Recent 7d'),
]

# ---------- text helpers ----------

def clean(s):
    s = html.unescape(s or '')
    s = s.replace('\xa0', ' ')
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def first_sentence(text, max_len=220):
    text = clean(text)
    if not text:
        return ''
    parts = re.split(r'(?<=[.!?])\s+', text)
    s = parts[0] if parts else text
    if len(s) > max_len:
        s = s[:max_len].rsplit(' ',1)[0] + '.'
    return s

def abstract_from_content(content):
    c = clean(content)
    m = re.search(r'Abstract (.*?)(?: AI-generated summary | Comments |$)', c, re.I)
    if m:
        return clean(m.group(1))
    m = re.search(r'AI-generated summary (.*?)(?: Comments |$)', c, re.I)
    if m:
        return clean(m.group(1))
    return ''

def desc_from_github_title(title):
    t = clean(title)
    if ' - ' in t:
        repo, desc = t.split(' - ', 1)
        return repo, clean(desc)
    return t, ''

def repo_tail(title):
    t = clean(title)
    return t.split('/')[-1]

def slug_words(url):
    tail = url.rstrip('/').split('/')[-1]
    tail = re.sub(r'[-_]+', ' ', tail)
    return tail

# ---------- source-specific summary/analysis ----------

def summarize_hn(it):
    title = it['title']
    t = title.lower()
    if 'temporal' in t:
        return (
            'This article explains Temporal, a new way to handle date and time in JavaScript. '
            'It tries to fix many old problems in the language, like timezone confusion and hard-to-read date math. '
            'It is useful for web developers who work with calendars, logs, or global apps.',
            'Time handling has been a long pain point in JavaScript, so this work matters beyond one small library. '
            f"The {it['heat']} show strong interest because many developers have fought these bugs for years. "
            'What makes it important is that it aims to become part of the web platform itself, not just a third-party tool. '
            'Developers, framework authors, and product teams with international users should pay attention.'
        )
    if 'webassembly' in t:
        return (
            'This piece is about making WebAssembly a more natural language on the web. '
            'It looks at how code outside JavaScript can run better inside browsers. '
            'That can help teams build faster apps and bring more languages to the web.',
            'WebAssembly has been growing for years, but it often still feels like an extra layer beside normal web code. '
            f"The {it['heat']} suggest developers care because better integration can unlock new tools, games, and heavy apps. "
            'The key difference is the push to treat it as a first-class part of the platform, not a niche add-on. '
            'Frontend engineers, browser teams, and performance-focused builders should follow it.'
        )
    if 'ai-edited comments' in t or 'hn is for conversation between humans' in t:
        return (
            'This post is a community rule update about AI-written or AI-edited comments on Hacker News. '
            'It says the site wants real human conversation, not polished machine output. '
            'The message is simple: think for yourself and write in your own voice.',
            'This matters because AI writing tools are now common in developer communities. '
            f"The very high {it['heat']} show that people see this as a big social issue, not only a moderation note. "
            'The main point is trust: readers want to know if they are talking to a person with real judgment. '
            'Anyone building online communities, forums, or AI products should watch this reaction closely.'
        )
    if 'interviewed by an ai bot' in t:
        return (
            'This story shows a job interview done by an AI bot instead of a human. '
            'It reflects how hiring tools are changing and how strange the process can feel for candidates. '
            'It is about work, trust, and the growing role of automation.',
            'Hiring is a very sensitive moment, so AI in interviews gets strong emotional and ethical attention. '
            f"The {it['heat']} suggest the community is curious but also uneasy about where this trend may go. "
            'The real question is not only efficiency, but also fairness, transparency, and candidate experience. '
            'Recruiters, founders, HR product teams, and job seekers should care about this one.'
        )
    if 'wiz' in t and 'google' in t:
        return (
            'This news is about Google finishing its deal to buy Wiz, a cloud security company. '
            'The deal shows how important cloud security has become in the AI and data era. '
            'It also signals that big platforms still want to buy strong security products.',
            'Large cloud providers are racing to offer safer infrastructure as more companies move critical work online. '
            f"The {it['heat']} show solid interest because this deal affects both security strategy and cloud competition. "
            'The important difference is that Wiz is known for cloud-native security, not old on-premise tools. '
            'Security leaders, cloud architects, and investors should pay attention.'
        )
    if 'bitnet' in t:
        return (
            'BitNet is a very large 1-bit model project built for local CPUs. '
            'The main idea is to make big AI models lighter and cheaper to run. '
            'This can help people use AI on normal machines, not only expensive GPU servers.',
            'Efficient local AI is a major theme because cost and hardware limits still block many users. '
            f"The {it['heat']} show people care about any path that makes large models more practical. "
            'What stands out is the 1-bit direction, which is much more aggressive than common compression steps. '
            'Model engineers, edge AI developers, and cost-sensitive teams should watch this.'
        )
    if 'swe-bench' in t:
        return (
            'This article questions how well SWE-bench results match real software work. '
            'It argues that many pull requests that pass the benchmark would still not be merged in practice. '
            'That makes it a useful warning about AI coding evaluation.',
            'Benchmarks shape headlines, funding, and product claims, so weak benchmarks can mislead the market. '
            f"The {it['heat']} show strong interest because AI coding tools are moving fast and people want honest measurement. "
            'The key insight is that real engineering includes review quality, maintainability, and team judgment, not only passing tests. '
            'Researchers, coding-agent builders, and engineering managers should read it.'
        )
    if 'decentralized social networking' in t or 's@:' in t:
        return (
            'This project builds social networking on top of simple static sites. '
            'It tries to make social publishing more self-owned and less dependent on one platform. '
            'People who like open protocols and personal websites may find it interesting.',
            'Decentralized social tools keep returning because many users want more control over identity and hosting. '
            f"The {it['heat']} suggest a healthy niche interest from builders who like simple web architecture. "
            'The unusual part is the static-site approach, which is lighter than many full social networks. '
            'Indie hackers, protocol designers, and open web fans are the main audience.'
        )
    if 'watches webpages and exposes changes as rss' in t:
        return (
            'This tool watches web pages and turns changes into RSS feeds. '
            'It helps users follow pages that do not offer a feed by default. '
            'That is useful for monitoring updates, pricing, docs, and product pages.',
            'A lot of web information is still hard to track because many sites removed open feed support. '
            f"The {it['heat']} show people still value simple monitoring tools that fit old, open workflows. "
            'The strength here is practical utility: it solves a real daily problem with a familiar format. '
            'Researchers, operators, journalists, and power users should care.'
        )
    if 'permission guard for claude code' in t:
        return (
            'This project adds a context-aware permission guard for Claude Code. '
            'It aims to make coding-agent actions safer by checking what the agent is trying to do. '
            'That can reduce risky commands and unwanted changes.',
            'As coding agents gain more access, safety controls are becoming a real product need. '
            f"The {it['heat']} are modest, but the idea matters because trust and guardrails will decide real adoption. "
            'Its main value is targeted control around action permission, not just better model output. '
            'Developers using agentic coding tools and teams with strict review rules should look at it.'
        )
    if 'contracts explorer' in t or 'office of industry partnership' in t:
        return (
            'This project is an explorer for leaked or hacked DHS contract data. '
            'It helps people search and inspect government contract information. '
            'The tool is useful for transparency, reporting, and public-interest research.',
            'Public data projects often become important when they turn messy records into searchable systems. '
            f"The {it['heat']} show strong interest because government spending, enforcement, and transparency are sensitive topics. "
            'The value is not only the data itself, but also the interface that makes investigation easier. '
            'Journalists, policy researchers, and civic-tech builders should watch this.'
        )
    if 'macbook neo' in t:
        return (
            'This article talks about the idea of a MacBook Neo, likely a new lower-cost or rethought Apple laptop direction. '
            'It is about hardware strategy, product positioning, and what users really want from Macs. '
            'Apple fans and laptop buyers will read it with interest.',
            'Hardware design stories matter when the PC market is shifting around AI features, price pressure, and longer upgrade cycles. '
            f"The {it['heat']} show this topic has broad appeal beyond pure developers. "
            'The reason it matters is that product strategy at Apple often shapes the wider market. '
            'Consumers, product watchers, and hardware teams should care.'
        )
    if 'dvd' in t and 'rewritten' in t:
        return (
            'This test looks at how many times a DVD±RW can really be rewritten. '
            'It is a practical hardware experiment with clear results and method notes. '
            'The article is useful for people who like storage reliability and hands-on testing.',
            'Old hardware questions still matter because real-world durability often differs from marketing claims. '
            f"The {it['heat']} are not huge, but they show a loyal audience for careful measurement work. "
            'What makes it good is the methodology focus, not only the final number. '
            'Hardware hobbyists, archivists, and engineers who value empirical testing should read it.'
        )
    if 'single-responsibility principle' in t:
        return (
            'This essay challenges the Single-Responsibility Principle in software design. '
            'It asks whether the rule is always helpful or sometimes too simple. '
            'The goal is to think more clearly about design trade-offs.',
            'Software principles often turn into slogans, so essays that question them can be healthy. '
            f"The low {it['heat']} mean this is more of a niche discussion, but it still matters for real code design. "
            'Its value is in pushing developers to think about context instead of copying rules blindly. '
            'Senior engineers, reviewers, and learners of software architecture may enjoy it.'
        )
    if 'memory pressure' in t or 'data-oriented design' in t:
        return (
            'This article discusses memory pressure, lock contention, and data-oriented design. '
            'It focuses on low-level performance problems in software systems. '
            'The topic is useful for people building fast programs or game-style systems.',
            'Performance work often depends on memory layout and contention, not only faster CPUs. '
            f"The {it['heat']} are small, but the readers who care are usually very technical and serious. "
            'The main strength is attention to system behavior under load, which many higher-level articles ignore. '
            'Systems programmers, engine developers, and performance engineers should care.'
        )
    return (
        'This item is a notable discussion from Hacker News. It points to a project, essay, or product that caught developer attention today. The link is the best place to get the full details.',
        f"The {it['heat']} show how much discussion energy the topic is getting right now. Hacker News heat often signals what developers think is timely, useful, or controversial. Builders and researchers can use it as a fast market signal."
    )


def summarize_github(it):
    repo, desc = desc_from_github_title(it['title'])
    subject = repo_tail(repo)
    desc = desc or 'This is an open-source developer project.'
    summary = (
        f'This GitHub project is about {desc[0].lower()+desc[1:] if desc and desc[0].isupper() else desc} '
        'It is open source and aimed at builders who want to use or study the code. '
        'The repository can be useful for developers looking for practical AI tooling.'
    )
    analysis = (
        f"GitHub trending often rewards tools that people can try right away, and {subject} fits that pattern. "
        f"The {it['heat']} show strong community pull, which usually means the idea is easy to share and reuse. "
        'The key value is practicality: users can inspect the code, fork it, and adapt it to their own workflow. '
        'Developers, startup teams, and agent builders are the most likely audience.'
    )
    return clean(summary), clean(analysis)


def summarize_ph(it):
    title = clean(it['title'])
    slug = slug_words(it['url']).lower()
    tl = title.lower()
    if 'gemini embedding' in tl:
        return (
            'This product is an embedding model tool from the Gemini line. It is likely made for search, matching, and retrieval tasks. Teams building AI search or RAG systems may find it useful.',
            f"Embedding tools matter because they sit under many AI apps, even when users never see them directly. The {it['heat']} tag shows Product Hunt still treats this as a notable launch. It is worth watching if you work on search, recommendation, or knowledge systems."
        )
    if 'claude code' in tl:
        return (
            'This product looks like a workbench for Claude Code. It likely helps users plan, manage, or review coding-agent work in one place. That makes it relevant for teams using AI in software development.',
            f"Coding-agent tools are moving from demos to workflow products, so a workbench layer is timely. The {it['heat']} label suggests launch-day attention from early adopters. Developers and product managers should care if they want more structure around AI coding."
        )
    if 'firecrawl' in tl:
        return (
            'This is a CLI tool related to Firecrawl. It likely helps users extract or crawl web content from the command line. That is useful for data collection, research, and agent workflows.',
            f"Web data tools stay popular because many AI pipelines still need clean, fresh web content. The {it['heat']} tag shows launch visibility, even if the raw feed gives few details. Developers building scraping, indexing, or agent systems should take a look."
        )
    if 'morphmind' in tl or 'steerable ai' in slug:
        return (
            'This product is a steerable AI platform. It appears to help users guide AI behavior more directly instead of accepting one default style. That can be useful for teams that need control, consistency, and safety.',
            f"Steerability is becoming more important as AI moves into real business workflows. The {it['heat']} tag suggests interest from users who want more control than simple chat offers. Product teams, operators, and enterprise buyers are the likely audience."
        )
    if 'codeyam' in tl or 'memory' in tl:
        return (
            'This product looks like a coding CLI with memory features. It likely helps developers keep project context and reuse it across sessions. That can make AI coding tools more useful over time.',
            f"Persistent memory is a key theme in agent products because context loss hurts real work. The {it['heat']} tag means the launch reached Product Hunt visibility. Developers and agent-tool builders should watch this space closely."
        )
    if 'nativeline' in tl:
        return (
            'This looks like an AI and cloud product. The raw feed does not include a feature description, but the name suggests a platform that mixes AI capability with cloud delivery. It is probably aimed at teams building or deploying AI systems.',
            f"Cloud-based AI platforms remain crowded, so launches need a clear angle to stand out. The {it['heat']} tag shows it earned launch-day attention, even if the source feed is thin. Infra teams and technical founders may want to inspect the link directly."
        )
    if 'screengeany' in tl:
        return (
            'This appears to be an AI tool related to the screen or desktop workflow. It may help users read, capture, or act on what is on screen. That kind of tool is useful for productivity and support work.',
            f"Screen-based AI is growing because many tasks still happen inside apps and websites, not plain text. The {it['heat']} label shows launch visibility on Product Hunt. Productivity users, operators, and desktop-tool builders may care."
        )
    if 'chatgpt interactive learning' in tl:
        return (
            'This product focuses on interactive learning with ChatGPT. It likely tries to make study sessions more active and guided, not just question-and-answer chat. That can help learners practice instead of only read.',
            f"Education tools keep using AI to move from passive content to active coaching. The {it['heat']} tag suggests there is still room for new learning experiences. Students, teachers, and edtech builders should take note."
        )
    if title == 'TADA':
        return (
            'This product is called TADA. Based on the wider AI launches around the same time, it appears related to speech or audio generation. It is likely aimed at users who want a simple way to create or test voice AI.',
            f"Voice AI is still a strong product area because better models are making speech systems cheaper and more natural. The {it['heat']} tag shows Product Hunt attention on launch. Builders in media, assistants, and voice apps should check the page directly."
        )
    if 'openui' in tl:
        return (
            'This product is called OpenUI. The name suggests a tool for building interfaces with more openness or AI help. It is likely relevant to frontend teams and product builders.',
            f"UI generation and AI-assisted interface building remain very active themes. The {it['heat']} label shows launch visibility, even though the raw feed does not include more detail. Designers, frontend developers, and prototyping teams may care."
        )
    if 'teract' in tl:
        return (
            'This product is called Teract AI. The available source only gives the launch name, so the safest view is that it is a new AI product page for early adopters. Readers should open the link for the exact feature set.',
            f"Many AI launches compete on speed, workflow fit, and ease of use. The {it['heat']} tag shows it was surfaced as a notable Product Hunt launch. Founders and tool watchers may want to inspect it directly before judging value."
        )
    if 'insforge' in tl:
        return (
            'This product is called InsForge. The raw source does not include a clear description, but the name suggests a creation or growth tool. It is likely aimed at creators, marketers, or small teams.',
            f"Launch-day visibility on Product Hunt can signal early curiosity, even before a product has wide proof. The {it['heat']} tag means it reached the main launch stream. Growth teams and creators may want to open the page and judge the fit themselves."
        )
    if 'mindspase' in tl:
        return (
            'This product is called Mindspase. The name suggests a tool for notes, thinking, planning, or personal knowledge work. It is likely aimed at people who want a calmer or smarter workspace for ideas.',
            f"Personal knowledge and thinking tools keep growing because AI can now help structure messy ideas. The {it['heat']} label shows launch visibility, but readers should open the link for exact features. Knowledge workers, students, and creators may find it relevant."
        )
    if 'elves' in tl or 'vibe coding' in slug:
        return (
            'This product appears to target AI coding work and tries to remove the feeling of coding in the dark. It likely adds visibility, feedback, or control to agent-assisted development. That is useful for teams that want safer AI coding.',
            f"A lot of AI coding products now compete on trust and observability, not just raw generation speed. The {it['heat']} tag shows launch-day attention for this theme. Developers and engineering leads should care if they want more control over agent work."
        )
    if 'cardboard' in tl:
        return (
            'This product is called Cardboard. The raw source only provides the name and launch link, so the exact feature set is not visible here. It should be treated as a new Product Hunt launch that needs a direct click for full details.',
            f"Not every launch arrives with rich public metadata, and this is one of them. The {it['heat']} tag still means it was surfaced as a notable product in the feed. Product scouts and early adopters may want to inspect the page directly."
        )
    return (
        f'This is a new product launch called {title}. The raw feed gives only limited detail, so the safest reading is that it is a software or AI product presented to early adopters on Product Hunt. Readers should open the link for the exact feature set.',
        f"Product Hunt is useful as an early signal for what makers want attention on right now. The {it['heat']} tag shows this launch made the curated list. Founders, product managers, and tool watchers can use it as a discovery lead."
    )


def summarize_hf_paper(it):
    title = clean(it['title']) or 'Untitled paper'
    ab = abstract_from_content(it.get('content',''))
    low = (title + ' ' + ab).lower()
    if 'k-means' in low:
        return (
            'This paper studies exact K-Means clustering and tries to make it faster while using less memory. It matters for large datasets, because clustering can be expensive at scale. The work is about better core data processing, not just another model trick.',
            f"Classic algorithms still matter because many AI and data systems depend on them under the hood. The {it['heat']} signal shows researchers noticed the practical value of speed and memory gains. Engineers working on large-scale data pipelines, vector search, or training systems should care."
        )
    if 'openclaw-rl' in low or 'agent simply by talking' in low:
        return (
            'This paper presents OpenClaw-RL, a way to train agents from normal interaction signals like user replies, tool output, and screen changes. The idea is to learn from what happens after each action, not only from fixed reward labels. That can make agent training more practical in real environments.',
            f"Agent RL is hot because people want systems that improve from real use, not only from offline demos. The {it['heat']} show strong interest, likely because the paper turns everyday interaction into a training signal. Researchers and agent builders should watch it if they care about online learning and practical feedback loops."
        )
    if 'egoqa' in low or 'egocentric videos' in low:
        return (
            'This paper studies question answering on egocentric video from more than one embodied agent. It focuses on understanding what happens from first-person views in a shared environment. That is useful for robotics and multi-agent systems.',
            f"Embodied AI needs better scene understanding from the point of view of real agents, not only clean benchmark images. The {it['heat']} are smaller, but the topic is still important for robotics research. Researchers in embodied AI, robotics, and video understanding should keep an eye on it."
        )
    if 'continual knowledge streams' in low or 'keep up' in low:
        return (
            'This paper asks whether large language models can keep adapting to new knowledge over time. It benchmarks online adaptation, which means learning from a stream of fresh information. The problem matters because static knowledge gets old very fast.',
            f"Fresh knowledge is a real weakness for many language models, so this benchmark hits an important pain point. The {it['heat']} are low now, but the topic will likely grow as people demand more up-to-date AI systems. Researchers working on retrieval, continual learning, and agent memory should care."
        )
    if 'retroagent' in low:
        return (
            'This paper presents RetroAgent, a method that uses retrospective feedback to help an agent improve. The idea is that looking back at past actions can create better learning signals. It aims to move from just solving tasks to evolving over time.',
            f"Many agent systems still fail because they do not learn much from their own history. The {it['heat']} trending label suggests the community likes methods that improve agents without huge new data collection. Agent researchers and developers interested in self-improvement loops should watch it."
        )
    if 'remix' in low and 'lora' in low:
        return (
            'This paper studies how to route between different LoRA modules during LLM fine-tuning. In simple terms, it tries to combine small expert adapters in a smarter way. That can help teams reuse specialized skills without training one full model every time.',
            f"LoRA is already common because it is cheaper than full fine-tuning, so better routing can have wide impact. The {it['heat']} trending label shows interest from practitioners who want efficiency and modularity. Model engineers and applied AI teams should care."
        )
    if 'group-level natural language feedback' in low:
        return (
            'This paper uses group-level natural language feedback to improve exploration in reinforcement learning. Instead of only numeric reward, the system learns from language hints about what a group of behaviors did well or badly. That can make exploration more directed and efficient.',
            f"Using language as feedback is attractive because it is closer to how humans teach. The {it['heat']} trending label suggests researchers see promise in richer supervision for RL. RL researchers and agent builders should pay attention."
        )
    if 'codepercept' in low:
        return (
            'This paper studies visual STEM perception for multimodal models using code-grounded tasks. It tries to connect image understanding with structured reasoning that can be checked in code. That may improve how models handle technical diagrams and science problems.',
            f"Multimodal systems still struggle when visual understanding needs exact reasoning, so this direction is useful. The {it['heat']} trending label shows solid interest in stronger technical perception. Researchers in MLLMs, education tech, and scientific AI should watch it."
        )
    if 'generalist value model' in low or 'sparse rl rollouts' in low:
        return (
            'This paper proposes a generalist value model as a prior for sparse reinforcement learning rollouts. In simple words, it tries to guide learning when rewards are rare. That can make hard RL tasks less wasteful and more stable.',
            f"Sparse reward problems remain one of the classic pain points in RL. The {it['heat']} trending label suggests the community still wants methods that improve sample efficiency. RL researchers and anyone working on long-horizon agents should care."
        )
    if 'just-in-time' in low and 'diffusion transformers' in low:
        return (
            'This paper offers a training-free way to speed up diffusion transformers in space. It focuses on acceleration, which means faster generation without retraining the model. That is attractive for practical deployment.',
            f"Inference cost is now a major business problem, so speedups can matter as much as quality gains. The {it['heat']} trending label suggests strong practical interest. Teams building image or video generation products should pay attention."
        )
    if 'clipo' in low:
        return (
            'This paper connects contrastive learning with policy optimization and says the result generalizes RLVR. It is a method paper about better learning signals for policy training. The goal is stronger generalization, not just one benchmark win.',
            f"RL methods are being revisited because agent training needs more stable and transferable approaches. The {it['heat']} trending tag suggests the idea hit a live discussion. Researchers in RL, alignment, and agent systems should inspect it."
        )
    if 'response oracles' in low or 'multi-agent policies' in low:
        return (
            'This paper uses large language models to generate interpretable multi-agent policies through code-space response oracles. The key idea is to make agent behavior both useful and easier to understand. That matters in settings where many agents must coordinate.',
            f"Interpretability becomes more important when several agents act together and mistakes can spread. The {it['heat']} trending label suggests this mix of multi-agent systems and readable policy design is getting attention. Researchers in coordination, planning, and trustworthy AI should care."
        )
    if 'emboalign' in low:
        return (
            'This paper aligns video generation with compositional constraints for zero-shot manipulation. It tries to use generated video plus language-vision checks to improve robot action planning without task-specific training data. That can help robotics systems reason about actions before doing them.',
            f"Robotics needs better planning under new conditions, and zero-shot methods are attractive because data collection is costly. The {it['heat']} trending tag is small, but the idea links video generation with embodied control in an interesting way. Robotics and embodied-AI researchers should take a look."
        )
    if 'benchmarking online adaptation' in low:
        return (
            'This paper benchmarks how well language models adapt to changing knowledge over time. It studies online adaptation, which is important when facts do not stay fixed. The work is useful for anyone who wants fresher AI systems.',
            f"Keeping models current is a hard real-world problem. The {it['heat']} show early but limited attention, yet the question is important for search, assistants, and enterprise AI. Researchers in continual learning and retrieval should watch it."
        )
    # generic fallback using abstract
    if ab:
        s1 = first_sentence(ab, 260)
        return (
            f'This paper studies the following problem: {s1} It is a research result that may matter for AI systems, data work, or model training.',
            f"The {it['heat']} signal shows how much attention it is getting on Hugging Face Papers today. Papers in this list are often early signals for methods that may move into real tools later. Researchers and advanced builders should open the link for the exact method and evidence."
        )
    return (
        'This is a new paper listed on Hugging Face Papers today. The exact abstract is not clear in the raw source, so the link is the safest place to get the full method and results. It should be treated as an early research signal.',
        f"The {it['heat']} tag shows its current paper-page attention. Even when detail is limited, same-day paper lists can be useful for spotting fresh directions early. Researchers and technical readers may want to inspect it directly."
    )


def summarize_hf_model(it):
    title = clean(it['title'])
    low = (title + ' ' + clean(it.get('content',''))).lower()
    if 'ltx-2.3' in low:
        return (
            'LTX-2.3 is an open audio-video generation model. It tries to create video and matching sound in one system, with a focus on practical local use. That makes it interesting for creators and video-AI builders.',
            f"Open video models are still a major battleground, and combined audio-video generation is a strong feature. The {it['heat']} show both community interest and real usage. Developers building media tools, creative apps, or local AI workflows should pay attention."
        )
    if 'qwen3.5-9b' in low:
        return (
            'Qwen3.5-9B is a mid-size open model in the Qwen family. A model of this size is often used when teams want a good balance between quality, speed, and hardware cost. It can fit many local or private deployment needs.',
            f"Mid-size open models matter because not every team can run the biggest systems. The {it['heat']} show strong community demand for practical, reusable base models. Developers, platform teams, and open-model users should watch it."
        )
    if 's2-pro' in low or 'fish audio' in low:
        return (
            'Fish Audio S2 Pro is a text-to-speech model with strong emotion and style control. It supports many languages and tries to make voice generation both expressive and fast. That is useful for assistants, media, and voice products.',
            f"Voice AI keeps getting better, but control and latency are still key pain points. The {it['heat']} show healthy interest because this model mixes quality, streaming, and multilingual support. Builders of TTS products, avatars, and audio tools should care."
        )
    if 'sarvam-30b' in low:
        return (
            'Sarvam-30B is a multilingual MoE model with strong focus on Indian languages and practical deployment. It aims to offer good reasoning, coding, and conversation quality while staying efficient enough for real use. That gives it a clear market position.',
            f"Regional language strength is important because global AI demand is not only English. The {it['heat']} show large download interest, which suggests real deployment curiosity. Teams serving Indian users, multilingual products, or cost-aware inference should watch it."
        )
    if '35b-a3b' in low:
        return (
            'Qwen3.5-35B-A3B is a larger Qwen model with an architecture that aims to keep performance high while controlling active compute. It is likely designed for stronger reasoning and deployment efficiency together. That can be attractive for advanced open-model users.',
            f"Large open models now compete on both quality and serving cost, not only benchmark scores. The {it['heat']} suggest strong attention because users want bigger capability without impossible hardware bills. Infra teams, model evaluators, and serious local users should care."
        )
    if 'comfy' in low and 'ltx2.3' in low:
        return (
            'This model package brings LTX-2.3 into the ComfyUI ecosystem. In simple terms, it helps creators use the video model in a popular node-based workflow. That lowers the barrier for practical experimentation.',
            f"Tooling around a strong model can matter almost as much as the model itself. The {it['heat']} show there is real interest in creator-friendly integration. ComfyUI users, creators, and workflow builders should watch it."
        )
    if 'gguf' in low and 'unsloth' in low:
        return (
            'This is a GGUF release of Qwen3.5-35B-A3B from Unsloth. GGUF packaging usually aims at easier local inference in tools like llama.cpp. That helps more users run large models outside big cloud stacks.',
            f"Packaging and distribution matter because they decide who can actually use a model. The {it['heat']} show strong demand from the local-AI community. Developers running private, local, or edge inference should pay attention."
        )
    if 'qwen3.5-4b' in low:
        return (
            'Qwen3.5-4B is a smaller open model. Models in this size range are useful when speed, lower memory use, and easier deployment matter more than maximum performance. That makes it a practical option for many apps.',
            f"Small models stay relevant because many products need cheap inference and fast response. The {it['heat']} show that practical deployment still drives attention. Builders of on-device, embedded, or low-cost AI systems should care."
        )
    if 'firered-image-edit' in low:
        return (
            'FireRed-Image-Edit-1.1 is an image editing model. It appears designed to change images from text instructions, which is useful for creative workflows and fast visual iteration. That fits the growing AI image-edit market.',
            f"Image editing is attractive because users often want controlled changes, not brand-new random images. The {it['heat']} suggest meaningful community interest. Designers, creators, and visual-tool teams should keep an eye on it."
        )
    if 'tada-1b' in low:
        return (
            'TADA-1B is a speech-language model that aligns text and audio closely. It aims to generate speech more efficiently and naturally by matching text tokens and sound in a simple structure. That is useful for voice generation and speech interaction.',
            f"Speech models are moving toward tighter text-audio integration because it can improve control and reduce cost. The {it['heat']} show there is real attention on this design. Voice-AI researchers and product builders should care."
        )
    return (
        f'This is a trending Hugging Face model: {title}. It is getting attention from users who want new open weights, fresh capabilities, or better deployment options. The link is the best place to review the exact model card and license.',
        f"The {it['heat']} show current community interest on Hugging Face. Models that trend here often become test targets for builders very quickly. Developers, evaluators, and open-model users may want to inspect it."
    )


def summarize_hf_space(it):
    title = clean(it['title'])
    low = title.lower()
    if 'omni-video-factory' in low:
        return (
            'This Space looks like a video creation app. The name suggests an all-in-one workflow for making videos with AI. It is likely aimed at creators who want a simple web demo instead of local setup.',
            f"Spaces trend when people can try a capability quickly, and video generation is still a high-interest area. The {it['heat']} show strong user curiosity. Creators, demo hunters, and product teams exploring video AI should click in."
        )
    if 'finephrase' in low:
        return (
            'This Space is called finephrase and comes from Hugging Face. The raw page text is limited, but the name suggests a focused language or phrase-level demo. Readers should open the demo for the exact behavior.',
            f"Official Hugging Face demos often surface new interaction ideas early. The {it['heat']} show there is still interest even with limited public detail. Researchers and demo watchers may want to inspect it directly."
        )
    if 'firered-image-edit' in low:
        return (
            'This Space is a fast demo for FireRed image editing. It likely lets users change images from prompts in a simple web UI. That makes image editing easier to test without installing a model locally.',
            f"Fast public demos help image tools spread because users can judge quality in minutes. The {it['heat']} show solid community attention. Designers, creators, and visual-AI builders should try it."
        )
    if 'qwen-image-edit' in low:
        return (
            'This Space appears to be a Qwen-based image editing demo with LoRAs. It likely lets users apply edits or styles through a web interface. That can be useful for quick creative experiments.',
            f"Image editing Spaces stay popular because they make strong models accessible to non-technical users. The {it['heat']} show this one has broad appeal. Creators and UI-focused AI builders should pay attention."
        )
    if 'z-image-turbo' in low:
        return (
            'This Space is called Z-Image-Turbo. The name suggests a fast image generation or editing demo. Speed is likely one of its main selling points.',
            f"Fast image demos often gain traction because users can test many ideas quickly. The {it['heat']} show very strong attention, likely helped by ease of use. Creators and product teams exploring visual AI should inspect it."
        )
    if 'faster-qwen3-tts-demo' in low:
        return (
            'This Space looks like a faster text-to-speech demo for Qwen3. It likely lets users test voice generation directly in the browser. That is useful for quickly judging quality and latency.',
            f"TTS demos matter because hearing the result is better than reading a model card. The {it['heat']} show a meaningful niche audience. Voice-AI builders and anyone comparing TTS systems may care."
        )
    if 'qwen3-tts' in low:
        return (
            'This Space is a Qwen3-TTS demo. It likely showcases speech generation with the Qwen model family. Users can probably test voices and prompts without local setup.',
            f"Easy demos help voice models spread into real products and hobby use. The {it['heat']} show large interest relative to many Spaces. Builders of assistants, dubbing tools, and speech apps should check it."
        )
    if 'veo-3' in low:
        return (
            'This Space appears to offer access to Google Veo 3 style video generation. It is likely a demo or wrapper that lets users try video output more easily. That makes it attractive to creators and curious users.',
            f"Anything linked to modern video generation gets attention because quality gains are visible and easy to share. The {it['heat']} are smaller than the biggest Spaces, but the theme is still hot. Creators and demo explorers may want to click through."
        )
    if 'humeai/tada' in low:
        return (
            'This Space is the demo for HumeAI TADA. It likely lets users test speech or audio generation from the TADA model in a web interface. That is useful for hearing the model before deeper adoption.',
            f"Model demos help users move from theory to practical judgment very quickly. The {it['heat']} show smaller but real interest. Voice-AI developers and product teams should use it to evaluate the experience."
        )
    if 'leaderboard' in low or 'bench' in low:
        return (
            'This Space is a benchmark leaderboard. It likely collects scores from one evaluation suite into a public interface. That helps users compare systems more easily.',
            f"Leaderboards stay useful because they turn scattered results into a visible market signal. The {it['heat']} are modest, but the value is high for researchers and evaluators. People comparing models or agents should keep an eye on it."
        )
    return (
        f'This is a Hugging Face Space called {title}. It is a public web demo, so the main value is hands-on testing rather than reading documentation. Users should open the link for the exact experience.',
        f"The {it['heat']} show how much community attention the demo is getting. Spaces often trend when they make a hard model easy to try. Builders, creators, and evaluators may want to inspect it."
    )


def get_summary_analysis(it):
    src = it['source']
    if src == 'Hacker News':
        return summarize_hn(it)
    if src == 'GitHub Trending':
        return summarize_github(it)
    if src == 'Product Hunt':
        return summarize_ph(it)
    if src == 'HF Papers':
        return summarize_hf_paper(it)
    if src in ('HF Models','HF Models Recent 7d'):
        return summarize_hf_model(it)
    if src in ('HF Spaces','HF Spaces Recent 7d'):
        return summarize_hf_space(it)
    return ('This is a notable item from the source list. Please open the link for full details.', 'The item appears in the current source list, so it is at least worth a quick scan if the topic fits your work.')

# ---------- build markdown ----------

def title_for_item(it):
    title = clean(it.get('title',''))
    if not title and it['source']=='HF Papers':
        c = clean(it.get('content',''))
        m = re.search(r'Paper page - (.*?) Papers', c)
        if m:
            title = clean(m.group(1))
    return title or '(无标题)'

source_to_items = {src:[it for it in items if it['source']==src] for src,_ in GROUPS}

lines = []
lines.append('# 每日综合早报')
lines.append('')
lines.append('- 日期：2026-03-12')
lines.append('- 范围：Hacker News、GitHub Trending、Product Hunt、HF Papers、HF Models、HF Spaces、HF Models Recent 7d、HF Spaces Recent 7d')
lines.append('- 说明：调试脚本输出；最终语言与写作风格不应作为正式链路依据。')
lines.append('')
num = 1
for src, zh in GROUPS:
    arr = source_to_items.get(src, [])
    lines.append(f'## {zh}')
    lines.append('')
    if not arr:
        lines.append('本组无数据。')
        lines.append('')
        continue
    for it in arr:
        title = title_for_item(it)
        summary, analysis = get_summary_analysis(it)
        lines.append(f'{num}. {title}')
        lines.append(f"链接：{it.get('url','')}")
        lines.append(f"来源：{src}")
        lines.append(f"时间：{it.get('time','Unknown Time')}")
        lines.append(f"热度：{it.get('heat','')}")
        lines.append(f"摘要：{clean(summary)}")
        lines.append(f"深度分析：{clean(analysis)}")
        lines.append('')
        num += 1

OUT.parent.mkdir(parents=True, exist_ok=True)
text='\n'.join(lines).strip()+'\n'
OUT.write_text(text, encoding='utf-8')
print(f'wrote {OUT} ({len(text)} chars)')
