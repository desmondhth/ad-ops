# Life Reset — Business Bible

## Product

- **App:** Life Reset (formerly Rise) — 66-day gamified self-improvement program
- **Value prop:** Structured 66-day challenge with clear end date → perceived value + accountability
- **Core mechanic:** Daily quests, XP, levels, attributes (Confidence, Discipline, Wisdom, Focus), achievement badges, book summaries
- **Competitive advantage:** The 66-day structure makes it a challenge with a finish line, not an endless habit tracker. This drives urgency and commitment.

## Pricing

| Platform | Model | Price |
|---|---|---|
| iOS | 7-day free trial → subscription | $49.99/year or $14.99/month |
| iOS (downsell) | Shown on cancel attempt | $24.99/year |
| Android | Hard paywall, no free trial | Same pricing, must purchase to use |

- Users MUST start trial (iOS) or purchase monthly (Android) to access the app
- Monthly plan has no trial — direct purchase only

## Key Metrics (as of April 2026)

| Metric | Value |
|---|---|
| Paying subscribers | 50-60K |
| MRR | ~$150K USD |
| Trial-to-paid conversion | 20% |
| 7-day retention (trial users) | ~20% (80% churn in first week) |
| Post-month-1 retention | Drops further (exact number TBD — check Hex/analytics) |

## Ad Spend & Performance

| Metric | Value |
|---|---|
| Daily ad spend (Meta) | ~$2,500 USD |
| Monthly ad spend | ~$75K USD |
| Primary platform | Meta (Instagram Reels, Facebook) |
| Secondary | TikTok (Michelle manages) |
| Scale threshold | ROAS > 1.25x OR CPA/trial < target |
| Kill threshold | ROAS < 0.8x |
| Status | Profitable |

## Growth Strategy

- **Priority geo:** US — but running localized campaigns (Asia, LATAM, EU) to lower blended CAC
- **Android vs iOS:** Android campaigns dramatically outperform iOS (3.5x ROAS vs 0.16x) due to SKAdNetwork attribution loss on iOS
- **iOS reality:** Reported iOS ROAS is ~2-3x undercounted due to SKAN. True iOS performance is likely 0.3-0.5x — still tough but not as catastrophic as it looks
- **Budget allocation direction:** Scaling Android Asia aggressively (best ROAS), maintaining US, testing international iOS

## Team

| Person | Responsibilities |
|---|---|
| **Desmond** | Creative production + media buying (Meta mobile campaigns) |
| **Michelle** | TikTok ads + web-to-app campaigns, with Desmond helping on creative |

## Weekly Creative Workflow

### Schedule
| Day | Batch | Creatives |
|---|---|---|
| Monday | Batch 1 | 12 creatives |
| Wednesday | Batch 2 | 12 creatives |
| Friday | Batch 3 | 12 creatives |
| **Total** | | **36 creatives/week** |

### Format split per batch (12 creatives)
| Format | Count | Made by | Turnaround |
|---|---|---|---|
| UGC | 3 | External freelancer/agency | 5-7 days |
| Faceless edits | 3 | **AI (Stan pipeline)** | Same day |
| Static image | 3 | **AI (Gemini pipeline)** | Same day |
| Founder story | 2 | **Desmond (shoots + edits)** | Same day |
| Hi-fi edit | 1 | External freelancer/agency | 5-7 days |

### Who does what
- **AI makes 6/12 per batch:** 3 faceless edits (Stan) + 3 static (Gemini)
- **External freelancers make 4/12:** 3 UGC + 1 hi-fi (Desmond writes scripts with AI, sends assignments)
- **Desmond makes 2/12:** 2 founder stories (AI writes script, Desmond shoots + edits)

### Monday Planning Session (target: 10 minutes at 10am)

**Current flow:**
1. Decide how many creatives needed (usually 12 per batch, 3 batches/week)
2. Decide format split
3. Browse ad spy database (tryatria.com) for references
4. Attach a reference to each creative
5. For external: write scripts with AI, send assignments to freelancers
6. For AI: prompt Stan/Gemini to generate
7. For self: write scripts with AI, then shoot and edit

**Dream flow (what AI should automate):**
1. **BEFORE Monday 10am** — AI has already:
   - Analyzed last week's performance (which angles/formats won)
   - Suggested 12 angles for the week based on what's working
   - Found references from ad spy database for each
   - Pre-generated all AI creatives (6 faceless + 6 static ready to review)
   - Pre-written scripts for freelancer assignments (UGC + hi-fi)
   - Pre-written founder story scripts for Desmond
2. **Monday 10am (10 min)** — Desmond reviews:
   - Approves/tweaks the plan
   - Hits "go" on AI creatives
   - Sends freelancer assignments
3. **Rest of Monday** — Desmond only shoots his 2 founder stories

**Biggest bottleneck:** Creative production speed — need 36 creatives/week across 5 formats

### Angle Sourcing
- Existing concept angles (32 in config.py)
- New inspiration from: user feedback, competitor ads, online content, TikTok trends
- Performance data: which hooks/clips/audio drove best ROAS last week

## Competitive Landscape

| Competitor | Positioning | Difference from Life Reset |
|---|---|---|
| Habitica | Full RPG to-do list | More complex, less structured, no 66-day program |
| Fabulous | Science-based habit building | Not gamified, more clinical/adult |
| Finch | Virtual pet self-care | Cute/cozy, not RPG-flavored, skews female |
| BetterMe | Health/fitness | Not gamified, more workout/diet focused |
| BePresent | Screen time blocker | Single-purpose, not holistic self-improvement |

**Life Reset's moat:** 66-day structured program + RPG gamification + anime aesthetic. No competitor combines all three.

## Target Audience

**Primary:** Males 18-34, anime/gaming fans who want to build habits
**Marketing angle:** "Turn your life into a video game"
**Psychographic:** Can grind 8 hours in a game but can't stick to a habit app. Responds to RPG metaphors, anime references, "level up" language.

## What The AI System Should Become

**The dream:** An autonomous system that:
1. Produces 10 high-confidence ad creatives with deep strategic analysis behind each
2. Explains the thesis for each creative (why this angle, why this audience, why this format)
3. Sends to Desmond for review before publishing
4. Takes deep feedback on both the creative AND the strategy
5. Iterates and improves daily without needing to be told what to work on

**This means the system needs to:**
- Understand business context (this document)
- Track performance data (Meta API + RevenueCat/Hex)
- Research trends and competitors autonomously
- Generate creative concepts with strategic reasoning
- Accept and learn from feedback
- Self-improve over time

## External Data Access

| System | Access | What it provides |
|---|---|---|
| Meta Marketing API | Token in `~/Desktop/meta-ad-agent/.env` | Campaign performance, publishing |
| Hex | API key in `~/Desktop/ad-ops/.env` (HEX_API_KEY) | Analytics, cohort data, retention, LTV |
| Notion | API set up (see reference_figma_notion.md) | Strategy docs, campaign plans |
| Figma | API set up | App UI, design assets |
| Slack | MCP connected | Team communication context |
