---
name: talking-point-extractor-v2
description: "Extract high-value talking points from content or trending conversations. Two modes: (1) give it a URL or upload content and it extracts the best angles, or (2) give it a topic and it researches what people are discussing across Reddit, X, and the web. Both modes output structured talking points in 4 categories: Educational, Spicy Take, Data Nugget, and Story Spark. Use this skill when the user wants to extract talking points, find content ideas, repurpose content, discover trending topics, research what their audience is buzzing about, find viral angles, or turn any source into post-ready material. Also trigger when the user mentions 'talking points', 'content ideas', 'what's trending', 'repurpose this', 'extract from this URL', or 'what are people saying about'."
---

# Talking Point Extractor v2

## Overview

This skill extracts structured talking points ready for content creation. It operates in two modes:

- **Mode 1: Extract from content** — user provides a URL or uploads a file. The skill scrapes/reads the content and extracts the best angles from it.
- **Mode 2: Research a topic** — user provides a topic. The skill researches what people are discussing across Reddit, X, and the web, then extracts talking points from the findings.

Both modes produce the same output: up to 12 talking points across 4 categories (Educational, Spicy Take, Data Nugget, Story Spark), tailored to the client's audience and written in their style vocabulary.

Both modes automatically read the audience profile from `./profiles/` — no manual audience description needed.

## Prerequisites

### API Keys

Both modes need keys stored in the project root `.env` file:

| Variable | Used by | Purpose |
|---|---|---|
| `FIRECRAWL_API_KEY` | Mode 1 | Scraping content from URLs |
| `OPENAI_API_KEY` | Mode 2 | Reddit research via OpenAI Responses API |
| `XAI_API_KEY` | Mode 2 | X/Twitter research via xAI |
| `PERPLEXITY_API_KEY` | Mode 2 | Web research supplementation |

Mode 1 only needs Firecrawl. Mode 2 needs OpenAI + xAI (at minimum one), with Perplexity for web supplementation.

### Foundational Assets

The skill reads from `./profiles/` at the project root:

- **Audience profile** (e.g., `./profiles/content-audience-profile.md`) — used to weight extraction toward the audience's pain points and use their vocabulary
- **Style card** (e.g., `./profiles/writing-style-card.md`) — used to apply vocabulary preferences (lean-into/avoid) to hooks and titles

Both are optional but significantly improve output quality. If not found, the skill still works — it just produces more generic talking points.

## Workflow

### Step 1: Mode Selection

When the skill triggers, present the two options:

```
Talking Point Extractor

What do you want to extract talking points from?

  1. A piece of content — give me a URL or upload a file
  2. A topic — I'll research what people are saying across Reddit, X, and the web

Pick a number (1/2):
```

If the user's message already implies a mode (e.g., "extract talking points from this URL" or "what are people saying about AI agents"), skip the menu and confirm the mode.

### Step 2: Collect Mode-Specific Input

**MODE 1: Extract from content**

```
Give me the source content. Options:
  - A URL (I'll scrape it automatically)
  - Upload a file (PDF, doc, transcript, markdown)
  - Paste the content directly
```

**MODE 2: Research a topic**

```
What topic do you want to research?

Optional:
  - Time range? (default: last 30 days) e.g., "last 7 days", "last 14 days"
  - Depth? Quick (faster, fewer sources) or Deep (comprehensive)
```

### Step 3: Load Foundational Assets

Before gathering source material, scan `./profiles/` for the audience profile and style card.

```bash
ls ./profiles/*.md
```

**Audience profile:**
- If one found → read it silently, extract: pain points (P1/P2/P3), vocabulary library, emotional register, content triggers
- If multiple found → ask which one to use
- If none found → proceed without it, note in output that talking points aren't audience-tailored

Do not announce that you're reading these files — just use them naturally to inform the extraction.

### Step 4: Gather Source Material

---

**MODE 1: Extract from content**

**If user provided a URL:**

Use the Firecrawl scraping script to fetch the content:

**CRITICAL — use this exact script. Do NOT create new scripts:**

```bash
python scripts/firecrawl_scrape.py --url "<the-url>"
```

This returns clean markdown content from the page. If the URL fails (404, paywall, etc.), tell the user and ask for an alternative.

**If user uploaded a file:**

Read it directly — PDF, docx, txt, md. No scraping needed.

**If user pasted content:**

Use the text directly. No scraping needed.

---

**MODE 2: Research a topic**

Run the research engine to gather content from Reddit and X:

**CRITICAL — use this exact script. Do NOT create new scripts:**

```bash
python scripts/viraltalkingpoints.py "<topic>" --emit=compact [--quick|--deep] [--days=N]
```

Options:
- `--quick` — faster, fewer sources
- `--deep` — comprehensive research
- `--days=N` — look back N days (1-30, default: 30)

Wait for the script to complete (typically 2-5 minutes). It saves structured research to `~/.local/share/viraltalkingpoints/out/research.md`.

Read the output:

```bash
cat ~/.local/share/viraltalkingpoints/out/research.md
```

**Then supplement with Perplexity** for web sources the API searches may have missed:

```bash
python scripts/perplexity_research.py --query "Latest articles, reports, and expert analysis about [topic] in the last [N] days. Focus on surprising findings, data points, and contrarian takes. Exclude Reddit and Twitter content."
```

You now have three layers of research:
1. Reddit discussions (with engagement data — upvotes, comments)
2. X posts (with engagement data — likes, reposts)
3. Web sources (articles, reports, blog posts)

---

### Step 5: Extract Talking Points

Scan all gathered content. For each passage or finding, ask: "Could this become a standalone, high-value post for this audience?"

**Extraction rules:**

- Extract up to **3 talking points per category** (12 max total)
- Only keep points that meet ALL three bars:
  - **Clarity** — the idea is crisp and easy to grasp
  - **Novelty** — it's fresh or surprising for the target audience
  - **Proof** — it's grounded with a stat, quote, example, or story from the source
- If a category has zero qualifying points, omit it entirely

**Audience-aware extraction (when audience profile is available):**

- **Pain point weighting** — a talking point that maps to the audience's P1 or P2 pain point is more valuable than one that maps to a peripheral concern. Prioritise accordingly.
- **Vocabulary matching** — use the audience profile's vocabulary library. If the audience says "shelfware" not "underutilized technology," the talking point hooks and titles should reflect that.
- **Emotional register** — if the audience's default state is skeptical, Validation and Curiosity emotion tags probably resonate more than Urgency. Weight accordingly.
- **Anti-trigger filtering** — if the audience profile lists anti-triggers (e.g., "hype without substance"), filter out talking points that would hit those patterns.

**Mode 2 signal prioritisation (when research has engagement data):**

- High engagement (upvotes, likes, comments) = strong signal
- Debate/disagreement in comments = spicy take material
- Surprising statistics cited in discussions = data nugget material
- Personal stories shared in threads = story spark material
- Practical advice getting upvoted = educational material

### Step 6: Structure Each Talking Point

Read `references/category-definitions.md` for the exact field structure for each category.

**Voice & Style Rules (apply to ALL categories):**
- Active verbs only. No hedging words like "maybe", "I think", "perhaps", "could potentially"
- Maximum 22 words per sentence. If a sentence is longer, split or trim it
- Every Hook must use one of: an open loop, a contrast, or a surprising number
- All Titles, Hooks, and Value fields must speak directly to the target audience and reference outcomes they care about

### Step 7: Output

Save both markdown and HTML versions to the project `content/` directory:

```bash
mkdir -p ./content
```
**Mode 1 filenames:**
- `./content/talking-points-YYYY-MM-DD-[source-name].md`
- `./content/talking-points-YYYY-MM-DD-[source-name].html`

**Mode 2 filenames:**
- `./content/viral-talking-points-YYYY-MM-DD-[topic].md`
- `./content/viral-talking-points-YYYY-MM-DD-[topic].html`

Use today's date. Examples: `talking-points-2026-03-01-podcast-ep-42.md`, `viral-talking-points-2026-03-01-ai-agents-marketing.md`

Use the output format defined in `references/output-format.md` for the markdown version.

### Step 8: Generate the HTML Version

After writing the markdown file, generate a single-file HTML page with the same content. Read `references/html-talking-points-guide.md` for the HTML template structure and styling requirements.

The HTML version should be:
- **Single file** — all CSS inline, no external dependencies except a Google Font
- **Scannable** — each talking point as a distinct card, category headers visually clear
- **Colour-coded by category** — Educational, Spicy Take, Data Nugget, Story Spark each have a distinct accent colour
- **Emotion tags as visual pills/badges**
- **Source and engagement data clearly formatted**
- **Print-friendly**

### Step 9: Deliver

Present both files and provide a summary:
- How many talking points extracted per category
- Which categories had the strongest material
- Any notable gaps (e.g., "No Data Nuggets — the source didn't contain quantitative claims")
- Which audience pain points the talking points map to (if audience profile was used)
- For Mode 2: what the dominant themes/debates were in the research

## Edge Cases

**Short source content (Mode 1, under 500 words):** Extract what's there. Don't pad with weak material. Note the limitation.

**No audience profile available:** Proceed but note in the output header that talking points aren't audience-tailored. Still produce quality output — just more generic.

**URL fails to scrape (Mode 1):** Tell the user, suggest they paste the content directly or try a different URL.

**Very niche topic with few results (Mode 2):** Note this and suggest broadening the topic or extending the date range.

**No API keys for Mode 2:** If neither OpenAI nor xAI keys are available, fall back to Perplexity-only research. Results will be less engagement-weighted. Flag this.

**Topic too broad (Mode 2, e.g., "marketing"):** Push back — ask the user to narrow it. "AI for marketing" is better than "marketing."

**No stories in source:** Omit Story Spark entirely. Don't fabricate.

**No data/stats in source:** Omit Data Nugget entirely. Don't invent numbers.

**All research results from one platform (Mode 2):** Note the skew. Some topics are Reddit-heavy or X-heavy.

## File Structure

```
talking-point-extractor-v2/
├── SKILL.md                              ← you are here
├── scripts/
│   ├── firecrawl_scrape.py               ← URL scraping (Mode 1)
│   ├── viraltalkingpoints.py             ← Reddit + X research engine (Mode 2)
│   ├── lib/                              ← Research engine dependencies (Mode 2)
│   │   ├── bird_x.py
│   │   ├── dates.py
│   │   ├── dedupe.py
│   │   ├── entity_extract.py
│   │   ├── env.py
│   │   ├── http.py
│   │   ├── models.py
│   │   ├── normalize.py
│   │   ├── openai_reddit.py
│   │   ├── reddit_enrich.py
│   │   ├── render.py
│   │   ├── schema.py
│   │   ├── score.py
│   │   ├── ui.py
│   │   └── xai_x.py
│   └── perplexity_research.py            ← Web supplementation (Mode 2)
└── references/
    ├── category-definitions.md           ← Field structure for each talking point category
    ├── output-format.md                  ← Markdown output template
    └── html-talking-points-guide.md      ← HTML styling requirements
```

**CRITICAL: Use the scripts listed above. Do NOT create alternative scripts.** The `firecrawl_scrape.py` handles URL scraping, `viraltalkingpoints.py` handles Reddit + X research, and `perplexity_research.py` handles web supplementation. All authentication, retries, and error handling are built in.
