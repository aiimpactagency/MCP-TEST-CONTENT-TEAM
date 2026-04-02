---
name: linkedin-post-drafter-v2
description: "Draft a complete LinkedIn post from a talking point — including hook, body, enrichment, and close — tailored to the audience profile and writing style. Use this skill when the user wants to write a LinkedIn post, draft LinkedIn content, create a post from a talking point, or produce a ready-to-publish LinkedIn post. Also trigger when the user mentions 'write me a LinkedIn post', 'draft a post for LinkedIn', 'turn this into a LinkedIn post', or 'create a LinkedIn post from this talking point'."
---

# LinkedIn Post Drafter v2

## Overview

This skill takes a talking point and produces a complete, ready-to-publish LinkedIn post. It handles everything internally — hook generation, enrichment selection, body writing, and closing — so the user goes from talking point to finished post in one step.

The skill automatically reads the audience profile and writing style card from `./profiles/`, and can pull talking points from `./content/`. After assembling the post, the user can iterate on any section until they're happy before saving.

## Prerequisites

### API Key

| Variable | Purpose |
|---|---|
| `PERPLEXITY_API_KEY` | Finding recent case studies and verified quotes for enrichment |

This key should already be in your project root `.env` file from other skills. The Perplexity script is in `scripts/perplexity_research.py`.

## Workflow

### Step 1: Get the Talking Point

Present the most recent talking points file from `./content/`:

1. Scan `./content/` for files with names starting with `talking-points-` or `viral-talking-points-`
2. Sort by date in filename (YYYY-MM-DD), most recent first
3. Open the most recent file and list the talking points

```
Your most recent talking points ([filename without date prefix]):

  1. [Educational] How to build an AI agent pipeline
  2. [Spicy Take] Most AI agent frameworks are overengineered
  3. [Data Nugget] 73% of AI agents fail in production
  4. [Story Spark] The day our AI agent went rogue

Pick a talking point (1/2/3/4) or paste your own:
```

**If the user picks a number:** use that talking point, the category is already known from the file.

**If the user pastes their own:** ask "What type of talking point is this? Educational, Spicy Take, Data Nugget, or Story Spark?" if the category isn't obvious from context.

**If no talking point files exist in `./content/`:** skip the menu and ask the user to paste or describe a talking point.

**If the user asks to see older files:** show the full dated list (same pattern as Hook Creator — grouped by date, most recent first) and let them browse.

### Step 2: Load Foundational Assets

**Audience profile:**

Scan `./profiles/` for `.md` files with "profile" in the filename.
- One found → read it silently
- Multiple found → ask which one to use
- None found → ask "Who is this post for?" and use their answer

Extract: pain points (P1/P2/P3), vocabulary library, emotional register, content triggers, anti-triggers, situational framings, trusted voices, proof types.

**Writing style card:**

Scan `./profiles/` for `.md` files with "style" in the filename.
- One found → read it silently
- Multiple found → ask which one to use
- None found → proceed with general LinkedIn best practices

Extract: hook patterns, close patterns, voice & tone, structure & formatting, sentence length, punctuation habits, devices & patterns, vocab lean-into/avoid, do/don't rules.

### Step 3: Generate the Hook

Generate the best hook for this talking point using the hook pattern logic. Do NOT run the Hook Creator as a separate skill — apply the same logic internally.

**Default hook pattern by talking point category:**
- Educational → Curiosity Gap
- Spicy Take → Contrarian Punch
- Data Nugget → Data Shock
- Story Spark → Scene Drop

**Hook rules for LinkedIn:**
- Must work in the first 2 lines before "see more" (~200 characters)
- Active voice only, no hedging
- No questions as hooks (statements outperform on LinkedIn)
- No hashtags, no emojis
- Specific numbers > round numbers
- Must pass the 3-second scroll test

Read `references/hook-patterns.md` for the full pattern definitions if needed.

If the style card has specific hook patterns, use those patterns as the primary guide and adapt the psychological triggers to fit.

### Step 4: Generate the Enrichment

Pick the best enrichment type based on the talking point category:

| Category | Default enrichment | Why |
|---|---|---|
| Educational | Case Study | Proves the lesson is real with a concrete example |
| Spicy Take | Authority Quote | Gives the bold opinion credibility from a respected voice |
| Data Nugget | Case Study | Grounds the number in a real-world example |
| Story Spark | Story Integration | Doubles down on narrative to deepen emotional connection |

**For Case Studies and Authority Quotes — use Perplexity:**

**CRITICAL — use this exact script. Do NOT create new scripts:**

```bash
python scripts/perplexity_research.py --query "[query]"
```

Case study query: "Find a recent real-world example or case study about [topic from talking point]. Must include specific company or person name, specific numbers or outcomes, and be from the last 24 months. Cite the source."

Authority quote query: "Find a verified quote from a respected [industry] leader about [topic from talking point]. Must be correctly attributed with source. Focus on people that [audience role from profile] would respect."

If the audience profile has a "Trusted Voices" section, reference those voices in the query.

**For Story Integration:** use Claude's knowledge. Prioritise lesser-known stories from domains the audience respects. Avoid overused stories (Steve Jobs' Stanford speech, the marshmallow test, etc.).

**Enrichment rules:**
- Case studies: 40-80 words, must include a specific number or outcome, must be verifiable
- Authority quotes: 1-2 sentences max, must be correctly attributed
- Stories: 60-120 words, must have a clear arc (situation → tension → resolution), must connect back to the reader
- If the enrichment is weak, skip it rather than force a bad one. Note this to the user.

### Step 5: Write the Body

The body connects the hook to the enrichment and delivers the core insight. It's the argument of the post.

**Body structure:**
1. Bridge from the hook — expand on the opening, set up the problem or context
2. Deliver the core insight — the main point from the talking point
3. Support with specifics — bullets, examples, or the enrichment woven in naturally
4. The enrichment should feel organic, not dropped in as a separate block

**Body rules:**
- Use the audience profile's vocabulary library — write in their language, not yours
- Match the style card's structure preferences (paragraph length, line breaks, formatting)
- Follow the style card's voice & tone (formality, energy, POV)
- Apply the style card's devices & patterns (rhetorical moves the creator uses)
- Keep sentences under 22 words
- Active voice only, no hedging
- Acknowledge difficulty before offering solutions (validation before persuasion, from the audience profile's emotional register)
- Reference the audience's situational framings where relevant
- Avoid the audience profile's anti-triggers

**LinkedIn-specific formatting:**
- Short paragraphs (1-3 sentences each)
- Line breaks between paragraphs for scannability
- Bold or caps for emphasis sparingly
- No hashtags in the body
- Total post length: 150-300 words (LinkedIn sweet spot for engagement)

### Step 6: Write the Close

The close is the last impression. It should drive action, provoke thought, or land the emotional beat.

**Close patterns by category:**
- Educational → clear takeaway + action step ("Next time you [situation], try [specific action]")
- Spicy Take → restate the bold claim + invitation to disagree ("Agree? Or am I wrong?")
- Data Nugget → "so what" implication + question ("What does this mean for your [specific context]?")
- Story Spark → lesson + emotional resonance ("The lesson I took from this...")

If the style card has specific close patterns, use those instead.

**Close rules:**
- 1-3 sentences max
- No generic CTAs ("like and share if you agree")
- No hashtag dumps at the end
- The close should feel like a natural ending, not a bolted-on CTA
- If the style card says the creator uses a specific sign-off or recurring device, apply it

### Step 7: Assemble and Present for Iteration

Assemble all four sections into the full post. Present it with labelled sections so the user can identify what to iterate on:

```
Here's your LinkedIn post:

---
[1. HOOK]
83% of AI agents fail within 6 months of deployment.

[2. BODY]
The problem isn't the technology. It's the assumption that you can skip the boring
parts — data quality, workflow mapping, edge case handling — and go straight to
"AI-powered."

I've watched this pattern repeat across dozens of teams. The ones who succeed
spend 80% of their time on preparation and 20% on the actual agent build.

[3. ENRICHMENT]
Gong found this the hard way. Their first AI agent for call scoring in 2024
had a 34% error rate. After rebuilding with clean training data and explicit
edge case rules, accuracy hit 94%. The difference wasn't better AI — it was
better preparation. (Source: Gong Engineering Blog, 2025)

[4. CLOSE]
Before you build your next AI agent, ask: have I actually done the prep work?
Or am I just hoping the model will figure it out?

---

Want to iterate on any section?
  1. Hook
  2. Body
  3. Enrichment
  4. Close
  5. Done — save it

Pick a number:
```

### Step 8: Iteration Loop

**If the user picks 1 (Hook):** Generate 3 alternative hooks using different patterns from the hook pattern rankings for this category. Present them and let the user pick one or ask for more.

**If the user picks 2 (Body):** Ask what they want to change — tone, length, more/fewer examples, different framing, stronger argument, simpler language. Regenerate the body and present the updated post.

**If the user picks 3 (Enrichment):** Offer the other two enrichment types as alternatives. Generate them and let the user pick. Or ask if they want to skip enrichment entirely.

**If the user picks 4 (Close):** Generate 3 alternative closes using different close patterns. Present them and let the user pick.

**After any iteration:** show the full updated post again with the same numbered menu. The user can keep iterating on different sections until they pick 5 (Done).

### Step 9: Output

Once the user confirms they're done, save both markdown and HTML versions:

```bash
mkdir -p ./content
```

**Filenames:**
- `./content/linkedin-post-YYYY-MM-DD-[talking-point-name].md`
- `./content/linkedin-post-YYYY-MM-DD-[talking-point-name].html`

Use today's date. Example: `linkedin-post-2026-03-07-ai-agent-pipeline.md`

Read `references/html-linkedin-post-guide.md` for the HTML styling requirements.

**Markdown output format:**

```markdown
# LinkedIn Post: [Talking point title]
## Type: [Educational / Spicy Take / Data Nugget / Story Spark]
## Audience: [Audience from profile]
## Style: [Style card name]
## Date: [Today's date]

---

[The complete post as it would appear on LinkedIn — no section labels, just the finished text]

---

## Post Details

**Hook pattern used:** [Pattern name]
**Enrichment type:** [Story / Case Study / Quote / None]
**Enrichment source:** [Source attribution if applicable]
**Word count:** [Number]
**Talking point source:** [Filename or "user-provided"]
```

The HTML version should show the post as a LinkedIn-style card (see the HTML guide).

Present both files.

## Edge Cases

- **No talking point files in `./content/`:** Ask the user to paste or describe a talking point.
- **Talking point is very thin (1-2 sentences):** Work with what's there. The hook and enrichment will carry the post. Note if the body feels thin.
- **Perplexity returns no good case studies or quotes:** Fall back to Claude's knowledge. Flag that the enrichment may not be the most current.
- **Style card conflicts with LinkedIn best practices:** Style card wins for voice and tone. LinkedIn constraints win for formatting (line breaks, length, no hashtags in body).
- **User wants to iterate more than 5 times on the same section:** That's fine — keep the loop going. No limit.
- **User wants to start over with a different talking point:** Reset and go back to Step 1.
- **User wants to draft multiple posts in one session:** After saving, ask "Want to draft another post?" and loop back to Step 1 with the talking point selection.

## File Structure

```
linkedin-post-drafter-v2/
├── SKILL.md                              ← you are here
├── scripts/
│   └── perplexity_research.py            ← for finding recent case studies and quotes
└── references/
    ├── hook-patterns.md                  ← hook pattern definitions (same as Hook Creator)
    └── html-linkedin-post-guide.md       ← HTML styling requirements
```

**CRITICAL: Use the script listed above. Do NOT create alternative scripts.**
