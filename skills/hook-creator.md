---
name: hook-creator-v2
description: "Generate 5 scroll-stopping hooks for any talking point, stack-ranked by talking point type (Educational, Spicy Take, Data Nugget, Story Spark) and adapted for the target platform (LinkedIn, X, Substack, YouTube). Use this skill when the user wants hook options, attention-grabbing openers, first lines for posts, subject lines, video titles, or scroll-stopping intros. Also trigger when the user mentions 'write me some hooks', 'give me opening line options', 'how should I open this post', 'hook ideas for my content', or 'create hooks for this talking point'."
---

# Hook Creator v2

## Overview

This skill generates 5 psychologically distinct hooks for a given talking point. Each hook triggers a different reason someone stops scrolling. The hooks are stack-ranked based on the talking point category and adapted for the target platform.

The skill automatically reads the audience profile and writing style card from `./profiles/` to tailor hooks to the right voice and vocabulary. It can also read talking points directly from `./content/`.

This is a component skill — the user picks their favourite hook and feeds it (along with the talking point) into a platform content creation skill like the LinkedIn Post Drafter.

## Inputs

### 1. Talking Point (Required)

The user can provide a talking point in three ways:

**Option A: Paste or describe it directly.** The user pastes a talking point or describes an idea. If the category isn't clear, ask: "What type of talking point is this? Educational, Spicy Take, Data Nugget, or Story Spark?"

**Option B: Point to a talking points file.** The user says something like "use the AI agents talking points" or "hooks for my latest talking points." Search `./content/` for a matching file, open it, and present the talking points to pick from:

```
Here are the talking points in that file:

  1. [Educational] How to build an AI agent pipeline
  2. [Spicy Take] Most AI agent frameworks are overengineered
  3. [Data Nugget] 73% of AI agents fail in production

Which talking point do you want hooks for? (pick a number):
```

**Option C: Ask to see all talking points.** The user says "show me my talking points" or "what talking points do I have." Scan `./content/` for all talking point files (filenames starting with `talking-points-` or `viral-talking-points-`), group by date, show most recent first:

```
Talking points available:

  2026-03-01:
    1. talking-points-podcast-ep-42 (8 points)
    2. viral-talking-points-ai-agents-marketing (11 points)

  2026-02-28:
    3. talking-points-ahrefs-blog-post (6 points)

Which file? (1/2/3):
```

Then present the talking points within the chosen file to pick from.

Do NOT automatically scan and dump all talking points on the user unprompted. Only show the file list when they ask for it.

### 2. Platform (Required)

Where the hook will be used. Ask if not already provided:
- **LinkedIn** — must work in the first 2 lines before "see more" (~200 characters)
- **X** — must work as a standalone tweet or thread opener (~110 characters ideal, 280 max)
- **Substack** — email subject line (~50 characters) + opening line
- **YouTube** — video title (~50 characters) + opening line of script

### 3. Audience Profile (Automatic)

Scan `./profiles/` for `.md` files with "profile" in the filename.
- One found → read it silently
- Multiple found → ask which one to use
- None found → ask the user "Who is this content for?" and use their answer

Extract from the profile: pain points, vocabulary library, emotional register, content triggers. Use these to match language and reference outcomes the audience cares about.

### 4. Writing Style Card (Automatic)

Scan `./profiles/` for `.md` files with "style" in the filename.
- One found → read it silently
- Multiple found → ask which one to use
- None found → proceed without it

Extract from the style card: vocabulary lean-into/avoid, hook patterns, sentence length, tone, punctuation habits. Adapt hooks to match the creator's voice.

## The 5 Hook Patterns

Each pattern triggers a different psychological mechanism. This is what creates real variety — not different words, but different reasons someone stops scrolling.

Read `references/hook-patterns.md` for the full definition of each pattern including psychology, structure, platform adaptation, and best/weakest category fit.

The 5 patterns:
1. **Contrarian Punch** — cognitive dissonance, challenges what the audience believes
2. **Curiosity Gap** — open loop, states a result without explaining how
3. **Data Shock** — surprise via specificity, a concrete unexpected number
4. **Scene Drop** — narrative completion, drops reader into a vivid moment
5. **Status Threat** — loss aversion and FOMO, implies reader is falling behind

## Stack Ranking by Talking Point Type

When generating hooks, rank all 5 patterns in this order based on the talking point category. Mark the top recommendation with ⭐.

**Educational:**
1. ⭐ Curiosity Gap
2. Data Shock
3. Contrarian Punch
4. Status Threat
5. Scene Drop

**Spicy Take:**
1. ⭐ Contrarian Punch
2. Status Threat
3. Data Shock
4. Curiosity Gap
5. Scene Drop

**Data Nugget:**
1. ⭐ Data Shock
2. Curiosity Gap
3. Status Threat
4. Contrarian Punch
5. Scene Drop

**Story Spark:**
1. ⭐ Scene Drop
2. Curiosity Gap
3. Data Shock
4. Contrarian Punch
5. Status Threat

## Workflow

### Step 1: Load Inputs

1. Get the talking point (paste, file reference, or browse)
2. Confirm the talking point category
3. Get the platform
4. Load audience profile from `./profiles/` (files with "profile" in name)
5. Load style card from `./profiles/` (files with "style" in name)

### Step 2: Extract the Core Hook Material

Before writing hooks, identify:
- **The single most surprising or valuable element** in the talking point
- **Any specific numbers, stats, or data points** (use in Data Shock)
- **Any named examples, people, or companies** (use for credibility)
- **The core tension or conflict** (use for Scene Drop and Contrarian Punch)
- **What the audience would lose by not knowing this** (use for Status Threat and Curiosity Gap)

### Step 3: Generate 5 Hooks

Write one hook per pattern, in the stack-ranked order for this talking point type. Each hook must:

- Be adapted for the specified platform (length, format, tone)
- Use language from the audience profile (pain points, vocabulary library)
- Match the writing style card if available (sentence length, tone, vocab lean-into/avoid)
- Be distinct from every other hook — different psychological trigger, different angle
- Pass the 3-second test: would someone scrolling fast stop for this?

**Voice & Style Rules:**
- Active voice only. No hedging (maybe, perhaps, could potentially)
- No questions as hooks on LinkedIn (they underperform vs. statements)
- No hashtags, no emojis
- Maximum 22 words per sentence
- Specific numbers > round numbers (use 83%, not "most")
- If the talking point has a direct quote or stat, use it

### Step 4: Self-Check

Before presenting, verify each hook against:
- [ ] Does this stop the scroll in 3 seconds?
- [ ] Is it specific (numbers, names, timeframes)?
- [ ] Is it distinct from the other 4 hooks (different psychological trigger)?
- [ ] Does it match the platform constraints (character count, format)?
- [ ] Does it speak to this audience's pain points or aspirations?
- [ ] Could this hook ONLY work for this specific content? (If too generic, rewrite)
- [ ] Does it avoid clichés: "In today's world", "Let me tell you", "Have you ever"
- [ ] Does the vocabulary match the audience profile's vocabulary library?
- [ ] Does it follow the style card's lean-into/avoid lists?

### Step 5: Output

Save both markdown and HTML versions to the project `content/` directory:

```bash
mkdir -p ./content
```

**Filenames:**
- `./content/hooks-YYYY-MM-DD-[talking-point-name].md`
- `./content/hooks-YYYY-MM-DD-[talking-point-name].html`

Use today's date. Example: `hooks-2026-03-01-ai-agent-pipeline.md`

Read `references/html-hooks-guide.md` for the HTML styling requirements.

Use the markdown output format below:

```markdown
# Hook Options for [Platform]
## Talking Point: [Title]
## Type: [Educational / Spicy Take / Data Nugget / Story Spark]
## Audience: [Audience from profile or user description]
## Style: [Style card name, or "No style card"]

---

### 1. [Pattern Name] ⭐ Recommended
**Hook:** [The hook text]
**Why this works:** [1 sentence — which psychological trigger it uses and why it fits this talking point]

---

### 2. [Pattern Name]
**Hook:** [The hook text]
**Why this works:** [1 sentence]

---

### 3. [Pattern Name]
**Hook:** [The hook text]
**Why this works:** [1 sentence]

---

### 4. [Pattern Name]
**Hook:** [The hook text]
**Why this works:** [1 sentence]

---

### 5. [Pattern Name]
**Hook:** [The hook text]
**Why this works:** [1 sentence]

---

**Pick the hook that feels most "you" — or combine elements from multiple hooks.**
```

Present both files and ask the user which hook they want to go with — or if they want to tweak any of them.

## Edge Cases

- **No talking point category specified:** Ask. The ranking depends on it.
- **No platform specified:** Ask. Don't default — the hooks are meaningfully different per platform.
- **User provides raw text, not a structured talking point:** Extract the core insight and ask for the category.
- **Writing style card makes hooks too long for the platform:** Platform constraints override style. Compress while keeping the voice.
- **Talking point has no numbers or data:** Skip Data Shock or make it the weakest option. Don't invent numbers.
- **User wants more than 5:** Generate variations within the same 5 patterns rather than adding new patterns.
- **User wants hooks for multiple platforms at once:** Generate a separate set of 5 for each platform. The ranking stays the same but the format adapts.
- **No talking point files in `./content/`:** That's fine — the user can always paste or describe a talking point directly.

## File Structure

```
hook-creator-v2/
├── SKILL.md                          ← you are here
└── references/
    ├── hook-patterns.md              ← full definition of each hook pattern
    └── html-hooks-guide.md           ← HTML styling requirements
```
