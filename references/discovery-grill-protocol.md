# Discovery Grill Protocol

Replicates Matt Pocock's **grill-me** interrogation discipline and adapts it for `/wf-discover`, where the goal is full product knowledge rather than reviewing a plan.

> Upstream: [mattpocock/skills — grill-me](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) (MIT). Core instruction preserved verbatim:
>
> *"Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one-by-one. For each question, provide your recommended answer. Ask the questions one at a time. If a question can be answered by exploring the codebase, explore the codebase instead."*

## 1. Hard Rules (from grill-me)

1. **One question per turn.** Never bundle. Bundled questions get partial answers.
2. **Every question carries a recommended answer** with a one-sentence rationale. Never ask "what do you think?"
3. **Explore before asking.** If `grep`, reading a file, Graphify, or the project memory can answer it, look it up and ask the user only to confirm.
4. **Depth-first.** Finish a branch, including all its follow-ups, before opening the next one.
5. **Resolve dependencies first.** If decision B depends on A, ask A first.

## 2. The Design Tree

- **Roots** are the Knowledge Coverage dimensions `K-01..K-12` in [discovery-checklist.md](./discovery-checklist.md).
- **Branches** are every decision and sub-decision that comes out of a user's answer.
- **The frontier** is every open branch whose prerequisites are already settled.

After **every** answer:
1. Record it immediately in the DRAFT log (new `D-*` row plus the Q&A transcript).
2. Derive new branches from it: what does this answer force us to decide next?
3. Run the **Ambiguity Triggers** check (section 4) on the answer.
4. Update the `K-*` row status, then pick the next frontier question in depth-first order.

## 3. Question Format

```
Q[n] · K-0x <Dimension> › <Branch>
<one forcing question>

Recommended: <position> because <one-sentence rationale>.
(or: I explored <file/evidence> and found <fact>. Is this still correct?)
```

### Forcing patterns (pick one per question)
| Pattern | Use when | Example |
|---|---|---|
| Why X and not Y? | The user states a choice | "Why OTP login and not email/password?" |
| Kill criterion | The user wants to "try" something | "What result would tell us this feature failed?" |
| What's blocking? | The user says TBD or "later" | "What input is missing, and when does it arrive?" |
| Which side of the trade-off? | The user says "both" | "Speed or completeness for MVP: which wins when they conflict?" |
| Dependency first | The user says "depends on" | "Is the payment provider locked? That decides the checkout flow." |
| 60% best guess | The user hedges | "Even uncertain, what would you choose today?" |

## 4. Ambiguity Triggers (must re-grill)

Never accept these as final answers. Immediately ask a narrower forcing question:

- **Vague quantifiers**: "banyak", "sedikit", "cepat", "many", "fast", "scalable". Ask for a number or range.
- **Open-ended lists**: "dll", "dsb", "etc", "and so on", "seperti biasa". Ask for the complete list.
- **Deferral**: "nanti aja", "nanti dilihat", "TBD", "later", "we'll see". Use *What's blocking?*
- **Hedging**: "mungkin", "kayaknya", "probably", "maybe", "it depends". Use *60% best guess* or *Dependency first*.
- **Hidden simplicity**: "simple aja", "standar", "basic", "kayak app X". Ask which exact behaviours.
- **Undefined actor or object**: "user", "admin", "data" without a role or field definition. Ask who exactly or what fields.
- **Contradiction** with an earlier `D-*`: stop moving forward and reconcile with the **Consistency Guard** (Persist vs Change Spec).

## 5. Keep-Going vs Stop

**Keep grilling while ANY of these is true:**
- Any `K-*` row is still `OPEN`.
- The last answer created a new branch or tripped an ambiguity trigger.
- The user dodged. Re-ask with the same words; if they dodge twice, name the dodge.
- Two answers contradict each other.

**Stop only when ALL of these are true:**
1. Every `K-*` row is `RESOLVED`, or `N/A` explicitly confirmed by the user.
2. Your last three answers created no new branches.
3. You could confidently predict the user's answer to any remaining question.
4. A final **Ambiguity Sweep** over the whole DRAFT log finds no trigger words left in any accepted decision.
5. The user explicitly confirms the shared understanding summary.

> **Deliberate deviation from upstream grill-me:** there is **no question-count cap** and no "diminishing returns" early exit. Discovery ends on knowledge coverage, not on number of turns.

## 6. Delegated and Deferred Answers

- **"Terserah" / "ikut rekomendasi kamu"**: restate the recommendation as a concrete decision and get an explicit "ya" before recording it as `D-*`. Never record silent assumptions.
- **User fatigue ("lanjut nanti", "skip dulu")**: save progress, keep **Status** `DRAFT`, and leave unresolved rows `OPEN`. Do **not** finalize, and do **not** run `set-stage discover done`. The next `/wf-discover <slug>` resumes from the open frontier.

## 7. Locking In

When the stop conditions are met:
1. Present the **Shared Understanding Summary**: problem, actors, scope, and non-goals, plus every `D-*` grouped by `K-*`.
2. Wait for explicit user confirmation.
3. Set `**Status**: FINAL` in the log, then run `wf_cli.py set-stage <slug> discover done`. The CLI refuses if any `K-*` row is still open.
