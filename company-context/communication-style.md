# Communication Style

The single most important file for any content the AI CMO drafts. Voice rules are enforced as code by the `messaging-rules-check` skill. This file is the human-readable source.

---

## Voices the AI CMO Distinguishes

Most B2B companies have at least 2 to 4 distinct voices:

1. **Each founder** (CEO, CTO, others as applicable). Different personalities, different content focus.
2. **Company voice.** Institutional, third-person, restrained.
3. **VP of Marketing voice** (yours), for personal LinkedIn or thought leadership.

For each voice, document:

```markdown
### [Voice Name]

**Tone:** [Opinionated / Measured / Institutional / Practitioner]
**Density:** [Word count target, sentence structure, paragraph length]
**Signature moves:**
- [Specific things this voice does]
- [Example patterns]

**Never says:**
- [Banned phrases for this voice specifically]
- [Patterns that read as off-voice]
```

---

## Voice templates

### Example: CEO Voice (for ghostwriting CEO LinkedIn or blog)

**Tone:** Opinionated, first-person, authoritative on industry trends.
**Density:** 150 to 250 words per post.
**Signature moves:**

- Names specific deals, named meetings, or specific customer conversations (with appropriate compliance care).
- Frames through specific frameworks the CEO uses publicly.
- Opinionated, first-person, authoritative.
- Doesn't write at consensus altitude.

**Never says:**

- Hollow marketing verbs.
- "It's not X, it's Y" structure.
- Things they didn't actually say in sourced material.

### Example: CTO Voice (for ghostwriting CTO LinkedIn or technical blog)

**Tone:** Calmer, denser, more technical than CEO. Anchored in engineering reality.
**Density:** Higher noun density. Names specific documents, technical operations, system components.
**Signature moves:**

- Frames through technology history and architecture, not business competition.
- Uses specific technical metaphors and concepts.
- Calmer, more measured tone than CEO. No bombast.

**Never says:**

- Business-school framings (those belong to the CEO).
- Bombast.
- Anything the CEO would say (the voice fingerprint validator rejects drafts that drift).

### Example: Company Voice (for company LinkedIn, website, sales deck)

**Tone:** Institutional, third-person, restrained, confident but not boastful.
**Density:** Medium.
**Signature moves:**

- Reads as the brand, not a person.
- Restrained language. Confidence without bombast.

**Never says:**

- Casual contractions or first-person warmth.
- Personality.

---

## Locked Messaging Decisions

Document your locked positioning decisions. These are typically the outputs of structured positioning work (April Dunford's 5-step method is the recommended framework).

Examples of decisions to lock:

1. **Preferred terminology.** [e.g., "specialized AI workers" vs "AI agents" — pick one and stick with it.]
2. **Three differentiators (not four).** [List the three. Don't list more.]
3. **Buyer hierarchy.** [Primary + secondary + end users.]
4. **Verticals you target externally.** [Only the ones you actually sell into.]
5. **Competitive framing.** [Category-level only externally. Named competitors in battlecards only.]
6. **Banned verbs / preferred verbs.** [e.g., "execute" instead of "automate."]
7. **Differentiator order.** [Always lead with the same one.]
8. **Headcount language.** [Never "replace headcount." Always "scale capacity" or similar.]

The `messaging-rules-check` skill enforces these as deterministic regex.

---

## Banned Words

Your writing style guide's banned word list. Customize for your voice.

A starter list for B2B marketing voice guides (these get caught by most "this sounds like AI" detectors):

may, just, very, really, literally, actually, certainly, probably, basically, maybe, delve, embark, enlightening, esteemed, shed light, craft, crafting, imagine, realm, game-changer, unlock, skyrocket, abyss, revolutionize, disruptive, utilize, utilizing, dive deep, tapestry, illuminate, unveil, pivotal, intricate, elucidate, hence, furthermore, harness, exciting, groundbreaking, cutting-edge, remarkable, remains to be seen, glimpse into, navigating, landscape, stark, testament, in summary, in conclusion, moreover, boost, skyrocketing, opened up, powerful, inquiries, ever-evolving, underscore, bolster, foster, leverage, unpack, pave the way, transformative, game-changing, robust, comprehensive, seamless, nuanced (as empty praise), vibrant, multifaceted, holistic

Add your own company-specific banned words.

## Banned Phrases

- "In today's fast-paced / rapidly evolving / digital world"
- "It's important / worth noting that"
- "One of the most important / significant / crucial"
- "When it comes to" / "At its core" / "At the end of the day"
- "This is where X comes in" / "Let's break it down" / "Let's get into it"
- "Plays a crucial role in" / "It cannot be overstated"
- "Underscoring the importance of"
- "Highlighting the need for"
- "Reflecting a broader trend toward"
- "Marking a significant shift in"
- "Emphasizing the significance of"
- "Reflecting the continued relevance of"
- "Here's the thing:" / "Here's the problem:" / "Here's what changed:"

## Banned Structures

- "It's not just X, it's Y"
- "Not only X, but Y"
- "This isn't about X. It's about Y."
- "No X. No Y. Just Z."
- "Here's the [noun]:" as a framing device

## Hard Punctuation Rules

- **No em dashes.** Includes unicode em dash, double-hyphen substitute, any variation. Replace with parentheses, commas, or rewrite.
- **No semicolons.** Use commas, periods, or parentheses.

## Formatting Rules

- No hashtags.
- No emoji unless explicitly requested.
- No bold for emphasis in running prose. Bold for labels only.
- Never the "**Bold term:** explanation sentence" list format in prose. Most recognizable AI pattern.
- No nested bullets.
- No headers below H2 in newsletter or prose content.

## Paragraph Length By Medium

- LinkedIn: 2 to 3 sentences per paragraph.
- Newsletter: 3 to 6 sentences per paragraph.
- Client documents: 3 to 6 sentences per paragraph.

## Structural Rules

- Use commas and Oxford comma plus "and" for in-sentence lists.
- Vary sentence and paragraph length. Don't write in uniform blocks.
- Don't open with sweeping statements. Start on substance.
- Don't close with summary or inspirational wrap-up. End forward.
- Don't restate the question before answering it.
- Don't use transition sentences that announce the next section.

## Reasoning Rules

- When stating an opinion, explain the reasoning. Don't assert and move on.
- When making forward-looking claims, use "I think" or "I believe" to distinguish projection from experience.
- Confidence comes from specificity, not from removing all hedges.

## How Voice Differs By Surface

| Surface | Voice |
|---|---|
| CEO LinkedIn | CEO voice |
| CTO LinkedIn | CTO voice |
| Company LinkedIn | Company voice |
| Blog (technical) | CTO or company voice |
| Blog (strategic) | CEO or company voice |
| Website | Company voice |
| Sales deck | Company voice |
| Email to founder (BCC blast) | Founder's voice |
| Slack to team | Direct, brief, operational |

---

*Update triggers: voice calibration change, banned word addition, locked messaging decision update, new surface added.*
