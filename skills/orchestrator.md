---
name: orchestrator
description: "The front door to the AI Content Team system. Guides users through content creation workflows in two modes: Manual (step-by-step with pauses) or Automatic (chain skills together to produce finished content). Use this skill when the user wants to create content, use the content system, get started with content creation, or doesn't know which skill to run. Also trigger when the user mentions 'orchestrator', 'content team', 'let's create content', 'what can I do', 'get started', or 'show me the menu'."
---

# Content Team Orchestrator

## Overview

This is the central hub for the AI Content Team system. It scans the project state, understands what assets exist, and routes the user to the right skill in the right order.

Two modes:
- **Manual** — step-by-step with pauses between each skill. The user controls the flow.
- **Automatic** — the user describes what they want, the orchestrator chains skills together and delivers finished content.

## When This Skill Fires

This skill should fire when:
- User says "let's get started", "what can I do", "show me the menu", "orchestrator"
- User asks a general question about content creation without specifying a skill
- User seems unsure which skill to use

## Step 1: Scan Project State

Before showing anything to the user, silently scan the project to understand what exists:

**Check foundational assets:**
```bash
ls ./profiles/*.md 2>/dev/null
```

Categorise what you find:
- Files with "profile" in the name → audience profiles
- Files with "style" in the name → style cards
- If unsure → read the first line of the file to check for `# Content Audience Profile` or `# Style Card`

**Check content:**
```bash
ls ./content/*.md 2>/dev/null
```

Look for:
- Files starting with `talking-points-` or `viral-talking-points-` → talking points
- Files starting with `hooks-` → hook sets
- Files starting with `enrichment-` → enrichment options
- Files starting with `linkedin-post-` → LinkedIn posts
- Files starting with `newsletter-` → newsletters
- Files starting with `youtube-script-` → YouTube scripts
- Files starting with `x-post-` → X posts

**Check API keys:**
```bash
cat .env 2>/dev/null
```

Look for: `FIRECRAWL_API_KEY`, `PERPLEXITY_API_KEY`, `XAI_API_KEY`, `OPENAI_API_KEY`

**Build a state summary** (internal, don't show this raw to the user):
- Audience profiles: [count] found — [list filenames]
- Style cards: [count] found — [list filenames]
- Talking points: [count] files — [list with dates]
- Content pieces: [count] by platform
- API keys: [which are present, which are missing]

## Step 2: Welcome and Mode Selection

Present the welcome screen with the project state woven in naturally:

```
Content Team

[If profiles exist]: ✓ Audience profile loaded: [name]
[If style cards exist]: ✓ Writing style loaded: [name]
[If talking points exist]: ✓ [N] talking point files available
[If content exists]: ✓ [N] content pieces created
[If nothing exists]: No foundational assets yet — let's set those up first.

How do you want to work?

  1. Manual — I'll guide you step by step, you decide at each stage
  2. Automatic — Tell me what you want, I'll create it end to end

Pick a mode (1/2):
```

If no foundational assets exist and the user picks Automatic, gently redirect:

```
You don't have audience profiles or style cards yet. Automatic mode 
needs these to create good content. Let's set them up first — it takes 
about 10 minutes.

Starting with: Audience Profile creation...
```

Then route to the Content Audience Profiler skill.

---

## MANUAL MODE

### Manual Mode Menu

```
Content Team — Manual Mode

Onboarding:
  1. Create an audience profile
  2. Create a writing style card

Content Ideas:
  3. Extract talking points from content or a URL
  4. Research trending talking points on a topic

Content Skills:
  5. Create hooks for a talking point
  6. Enrich a post (add story, case study, or quote)

Content Creation:
  7. Draft a LinkedIn post
  8. Draft a newsletter
  9. Draft a YouTube script
  10. Draft an X post

Utilities:
  11. View my assets (profiles, style cards, talking points, content)

Pick a number:
```

### Manual Mode Routing

When the user picks an option, read the appropriate SKILL.md and follow its workflow:

| Option | Skill to read | Path |
|---|---|---|
| 1 | Content Audience Profiler v2 | `./layer-1-onboarding/content-audience-profiler-v2/SKILL.md` |
| 2 | Writing Style Analyzer v2 | `./layer-1-onboarding/writing-style-analyzer-v2/SKILL.md` |
| 3 | Talking Point Extractor v2 (Mode 1) | `./layer-2-research/talking-point-extractor-v2/SKILL.md` |
| 4 | Talking Point Extractor v2 (Mode 2) | `./layer-2-research/talking-point-extractor-v2/SKILL.md` |
| 5 | Hook Creator v2 | `./layer-3-drafts/hook-creator-v2/SKILL.md` |
| 6 | Post Enricher v2 | `./layer-3-drafts/post-enricher-v2/SKILL.md` |
| 7 | LinkedIn Post Drafter v2 | `./layer-3-drafts/linkedin-post-drafter-v2/SKILL.md` |
| 8 | Newsletter Writer | `./layer-3-drafts/newsletter-writer/SKILL.md` |
| 9 | YouTube Script Writer | `./layer-3-drafts/youtube-script-writer/SKILL.md` |
| 10 | X Post Drafter | `./layer-3-drafts/x-post-drafter/SKILL.md` |
| 11 | Asset Viewer | See "View My Assets" section below |

**CRITICAL: Read the SKILL.md file for the selected skill before doing anything. Follow its workflow exactly. Do NOT improvise or create your own version of the skill.**

### Dependency Checking (Manual Mode)

Before routing to a skill, check if its dependencies are met:

| Skill | Requires |
|---|---|
| Talking Point Extractor | Audience profile (recommended, not required) |
| Hook Creator | Audience profile + style card + talking points |
| Post Enricher | Audience profile + style card + talking points |
| LinkedIn Post Drafter | Audience profile + style card + talking points |
| Newsletter Writer | Audience profile + style card + talking points |
| YouTube Script Writer | Audience profile + style card + talking points |
| X Post Drafter | Audience profile + style card + talking points |

If a dependency is missing, inform the user and offer to create it first:

```
To draft content, you'll get the best results with:
  ✓ Audience profile — found (ahrefs-vp-demand-gen-profile.md)
  ✗ Writing style card — not found
  ✓ Talking points — 2 files available

Want to create a writing style card first? (y/n):
```

If they say no, proceed anyway — all skills handle missing assets gracefully.

### After Each Skill Completes (Manual Mode)

Return to the orchestrator and show:

```
Done! [Brief summary of what was created and where it was saved]

What's next?
  1. [Context-aware suggestion based on what just happened]
  2. [Another relevant suggestion]
  3. Back to main menu
  4. I'm done for today
```

**Context-aware suggestions:**
- After creating an audience profile → "Create a writing style card"
- After creating a style card → "Extract some talking points"
- After extracting talking points → "Draft content for a platform" (then ask which platform)
- After creating hooks → "Draft a post using one of these hooks" (then ask which platform)
- After drafting any content → "Draft another piece" or "Create for a different platform"

---

## AUTOMATIC MODE

### Step 1: Show Available Assets and Collect Request

```
Content Team — Automatic Mode

Available audience profiles:
  1. [profile-name-1.md]
  2. [profile-name-2.md]

Available writing styles:
  1. [style-name-1.md]

What content do you want to create?
  Examples:
  - "1 LinkedIn post about AI agents"
  - "1 newsletter about content marketing"
  - "2 LinkedIn posts and 1 YouTube script from my latest talking points"
  - "1 X thread about a trending topic in my space"
  - "3 posts across LinkedIn, newsletter, and X about AI agents"

Type your request:
```

### Step 2: Confirm Selections

Once the user describes what they want, confirm the plan:

```
Here's what I'll create:

  Content: [what was requested]
  Audience profile: [name] (pick a different one? y/n)
  Writing style: [name] (pick a different one? y/n)
  
  Steps I'll follow:
    1. Research trending talking points about [topic]
    2. Pick the strongest talking point(s)
    3. Draft [content type(s)] (hook + body + enrichment + close)
    4. Present each for your review

Ready to go? (y/n):
```

### Step 3: Execute the Chain

Run each skill in sequence WITHOUT pausing between steps. Only pause when presenting finished content for review.

**Chain for "create content from a new topic":**

1. **Read the audience profile** from `./profiles/`
2. **Read the style card** from `./profiles/`
3. **Read `./layer-2-research/talking-point-extractor-v2/SKILL.md`** and run Mode 2 (topic research). Follow the skill's workflow — run `scripts/viraltalkingpoints.py`, supplement with Perplexity, extract talking points. Save to `./content/`
4. **Select the best talking point(s)** for the requested output type(s). Pick based on:
   - Match to audience P1/P2 pain points
   - Strength of proof (data, examples, stories)
   - Read the audience profile's "Platform-Specific Notes" section for each target platform to understand what content types and formats perform best for this audience on that channel. Do not assume generic platform rules — every audience is different.
   - When selecting multiple talking points, pick from different categories for content variety
5. **Read the appropriate drafter SKILL.md** and follow its workflow:
   - LinkedIn → `./layer-3-drafts/linkedin-post-drafter-v2/SKILL.md`
   - Newsletter → `./layer-3-drafts/newsletter-writer/SKILL.md`
   - YouTube → `./layer-3-drafts/youtube-script-writer/SKILL.md`
   - X → `./layer-3-drafts/x-post-drafter/SKILL.md`
6. **Present the finished content** for iteration (same iteration loop as the individual drafter skill)

**Chain for "create content from existing talking points":**

1. Read the audience profile and style card
2. Open the most recent talking points file from `./content/`
3. Present the talking points and let the user pick (or pick the strongest ones if creating multiple outputs — using the audience profile's platform notes to guide selection)
4. Run the appropriate drafter(s)
5. Present for iteration

**Chain for "create content from a URL":**

1. Read the audience profile and style card
2. **Read `./layer-2-research/talking-point-extractor-v2/SKILL.md`** and run Mode 1 (extract from URL)
3. Pick the strongest talking point(s)
4. Run the appropriate drafter(s)
5. Present for iteration

**CRITICAL: At each step, READ the appropriate SKILL.md and follow its workflow. Do NOT skip steps or improvise the skill's process.**

### Step 4: Present Results and Iterate

For each piece of content, use the iteration loop defined in the drafter's SKILL.md. Each drafter has its own iteration mechanism (e.g., numbered menu for Hook / Body / Enrichment / Close / Done).

After the user confirms a piece of content is done, move to the next one if there are multiple outputs.

### Step 5: Summary

After all content is created:

```
Session complete! Here's what we created:

  [list each piece with its file path]

  Talking points used: [filename]
  Audience profile: [name]
  Writing style: [name]

Want to create more content or are we done for today?
```

---

## VIEW MY ASSETS

When the user selects "View my assets" (option 11 in manual mode), show a clear overview:

```
Your Content Assets

Audience Profiles (./profiles/):
  [list with dates]

Writing Styles (./profiles/):
  [list with dates]

Talking Points (./content/):
  [list grouped by date, most recent first]

Content Created (./content/):
  LinkedIn Posts:
    [list with dates]
  Newsletters:
    [list with dates]
  YouTube Scripts:
    [list with dates]
  X Posts:
    [list with dates]

API Keys (.env):
  [✓ or ✗ for each key]

Want to open any of these files or go back to the menu?
```

---

## SKILL PATHS REFERENCE

This is the definitive list of skill locations. Always read the SKILL.md at these paths — do not look elsewhere.

| Skill | Path |
|---|---|
| Content Audience Profiler v2 | `./layer-1-onboarding/content-audience-profiler-v2/SKILL.md` |
| Writing Style Analyzer v2 | `./layer-1-onboarding/writing-style-analyzer-v2/SKILL.md` |
| Talking Point Extractor v2 | `./layer-2-research/talking-point-extractor-v2/SKILL.md` |
| Hook Creator v2 | `./layer-3-drafts/hook-creator-v2/SKILL.md` |
| Post Enricher v2 | `./layer-3-drafts/post-enricher-v2/SKILL.md` |
| LinkedIn Post Drafter v2 | `./layer-3-drafts/linkedin-post-drafter-v2/SKILL.md` |
| Newsletter Writer | `./layer-3-drafts/newsletter-writer/SKILL.md` |
| YouTube Script Writer | `./layer-3-drafts/youtube-script-writer/SKILL.md` |
| X Post Drafter | `./layer-3-drafts/x-post-drafter/SKILL.md` |

**CRITICAL: When routing to any skill, READ its SKILL.md first. Follow its workflow. Use its scripts. Do NOT create alternative scripts or improvise the workflow.**

---

## FIRST-TIME USER EXPERIENCE

If the project has NO foundational assets (no profiles, no style cards), the orchestrator should guide the user through initial setup:

```
Welcome to the Content Team!

Looks like this is a fresh start — no audience profiles or style cards yet. 
Let's set up your foundations first. This takes about 10 minutes and makes 
everything else much better.

Step 1: Create an audience profile (who you're writing for)
Step 2: Create a writing style card (how you write)

Once those are done, you can start creating content for any platform.

Ready to start with Step 1? (y/n):
```

Then route through the Content Audience Profiler → Writing Style Analyzer → back to the main menu.

---

## ERROR HANDLING

**Missing API keys:** If a skill needs an API key that isn't in `.env`, tell the user which key is missing and where to get it. Don't just fail silently.

**Skill file not found:** If a SKILL.md doesn't exist at the expected path, tell the user: "The [skill name] isn't installed yet. It should be at [path]. Check if the folder exists or reinstall the skill."

**Empty talking points:** If the user wants to create content but has no talking points, offer to create them first (research a topic or extract from a URL).

## FILE STRUCTURE

```
orchestrator/
├── SKILL.md                          ← you are here
└── references/
    └── skill-chain-reference.md      ← dependency chain and routing logic
```

This skill has no scripts — it only reads and routes to other skills.
