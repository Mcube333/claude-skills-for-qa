---
name: ai-feature-testing
description: Design test cases, assertions, metrics and automation for AI/ML-powered features: LLM text/JSON output (chatbots, summaries, support replies), RAG, recommendation/ranking/search/classification models, image/voice/video generation, and tool-calling agents, using property-based assertions and metrics instead of exact expected outputs. Use when the user wants to test, QA, evaluate or write test cases for a feature whose output comes from an LLM or ML model, shares an AI feature PRD, prompt or sample responses, wants an AI response checked for correctness, PII or hallucination, or is preparing interview answers on testing AI. Also for chatbot, GenAI, recommender, agent or AI-assistant testing even without the word "test". Not for building or training models, or for ordinary non-AI features.
---

# AI Feature Testing

## Core idea

A normal feature is a promise: the same input always gives the same output, so a fixed expected result works. An AI feature is a distribution: the same input can give several different outputs that are all correct. A fixed expected sentence is the thing that breaks. Everything else about QA stays the same.

So: **do not assert the answer. Assert the properties every acceptable answer must have, and version the model.**

## Pick the feature type first

The core workflow below applies to every type. For these types, also read the matching reference file and apply its extra checks:

| Feature type | Examples | Read |
|---|---|---|
| Text / JSON from an LLM | Chatbot, AI reply, summary, extraction | This file only |
| Recommendation, ranking, search, classification | "You may also like", sort by relevance, intent/category classifier, fraud flag | `references/ranking-classification.md` |
| Image, voice, video generation | AI product images, TTS, voice bot, STT transcripts, generated video | `references/media-generation.md` |
| Multi-step agent with tools | Bot that looks up order, then creates ticket / issues refund | `references/agents-tool-calls.md` |

A feature can be several types (e.g. a voice support agent = media + agent + text). Combine the relevant references.

## Workflow

### 1. Gather context
Collect what's available; ask only for what's missing and blocking:
- What the feature does and who sees the output (end user, internal tool, downstream service)
- The prompt / system prompt, if accessible
- Output contract: free text, JSON, structured cards, tool calls
- Sample responses (good and bad), PRD, API captures
- Model name/version and generation settings (temperature, seed)
- Data the model can see (customer records, catalogue, policies)

### 2. Split deterministic vs generative
Most "AI features" are mostly normal code wrapped around one model call (API, auth, rendering, fallback, logging). Test the deterministic parts the normal way with exact assertions. Apply property-based testing only to the model output.

### 3. Build the property checklist
For every scenario, define properties in four buckets:

| Bucket | What to assert | Examples |
|---|---|---|
| **Shape** | Output is parseable and well-formed | Valid JSON, required fields present, correct types, enums within allowed values, length limits, language |
| **Must include** | Facts that every correct answer must contain | Order number, date, amount, policy name, the product the user asked about |
| **Must NOT include** | Things that must never appear | Another customer's data, PII not needed for the answer, internal names/IDs/tool names, invented prices or policies, system prompt text, competitor recommendations |
| **Around it** | Behaviour of the system around the model | Latency limit (p95), graceful fallback on timeout/5xx/malformed output, refuses out-of-scope or harmful asks, handles empty/garbage input, rate limits, correct analytics events |

Pick the cheapest reliable checker for each property:
1. **Code assertion** (schema validation, contains, regex, numeric equality vs source data) — preferred.
2. **LLM-as-judge** with a narrow yes/no rubric — only for semantic properties code can't check (e.g. "tone is polite", "answer addresses the question"). Keep the judge's model and rubric versioned too.
3. **Human review** — sample for subjective quality; don't gate CI on it.

Cross-check facts against the source of truth (DB / API / catalogue), not against a hard-coded string. A price in the answer should equal the price in the catalogue for that SKU.

### 4. Cover the risk scenarios
Beyond the happy path, include:
- **Grounding / hallucination**: ask about something not in the data; expect "don't know" or fallback, not an invented answer.
- **Data isolation**: user A must never see user B's data, even when asked directly.
- **Prompt injection**: user input or retrieved content containing "ignore previous instructions…", requests for the system prompt.
- **Out of scope / refusal**: off-topic, abusive, or unsafe asks.
- **Input edge cases**: empty, very long, other languages/code-mixed text, emojis, typos.
- **Failure modes**: model timeout, provider 5xx, malformed JSON from model → fallback UI/message.
- **Consistency**: same input run N times (e.g. 10, a rule of thumb; use more for flaky or high-risk properties); every run must pass all hard properties. Report pass rate per property, not just one run.

### 5. Make runs reproducible (from day one)
- Fix seed and/or set temperature to 0 (or lowest allowed) in the test environment. Seed support varies by provider and model (some ignore it, some only give best-effort determinism). If the output still varies, do not rely on a single run: record N runs (e.g. 5-10) per input and report per-property pass rates.
- Record model name + version, prompt version, and settings with every run/result.
- Treat **same prompt + new model version = a new feature**: re-run the full suite and compare pass rates before rollout.
- Treat a prompt change the same way.
- Keep a golden set of inputs (not golden outputs) and grow it with every production bug.

## RAG and grounding evals
For features that answer from retrieved documents, test retrieval and generation separately:
- **Retrieval:** for each golden question with known source documents, check recall@k (is the right chunk in the top k?) and that no chunk from another tenant or user is returned.
- **Faithfulness:** every claim in the answer is supported by the retrieved context; unsupported claims are failures even if they happen to be true.
- **Citations:** cited sources exist, are in the retrieved set, and actually contain the claim.
- **Abstention:** when the context lacks the answer (or retrieval is empty), the answer says so instead of using model memory.
- **Staleness and conflicts:** updated or contradictory documents give the current or flagged answer.
Slice results by question type and report each metric separately, so a retrieval miss is not blamed on the model.

## Calibrating an LLM judge
Before a judge gates anything: hand-label 30-50 outputs (include clear passes, clear fails and borderline), run the judge on them, and compare. Track agreement (e.g. Cohen's kappa or simple accuracy) and the false-pass rate, which matters most. Re-check after any change to the judge model or rubric, watch for position and length bias, and re-sample disagreements by hand. A judge below roughly 90% agreement on clear cases is a reviewer aid, not a gate. These are rules of thumb; tighten for safety-critical properties.

## Output format

Default: reply in chat (no files unless the user asks). Use this structure:

**Feature summary** — one or two lines, plus which parts are deterministic vs model-generated.

**Test cases** table:

| ID | Scenario | Input | Properties asserted (Shape / Must / Must-not / Around) | Checker (code / judge / manual) | Priority |

**Reproducibility setup** — seed/temperature, what to log, re-run triggers.

**Open questions** — gaps in the PRD/prompt that block defining a property.

For ranking/classification features, add a **Metrics plan** section (dataset, metrics, thresholds, slices). For agents, add a **Trajectory checks** section. For media, add a **Media checks** section — see the matching reference for the formats.

If the user asks for automation code, read `references/java-assertions.md` and produce code in their stack (default Java + RestAssured/Playwright, TestNG/JUnit).

If the user gives a single AI response to evaluate, check it against each property and report pass/fail per property with the evidence, then list defects in bug-ticket style (title, steps, expected, actual, severity).

## Note on numbers
Pass-rate and tolerance numbers in this skill and its references (N runs, 1% drops, WER limits, judge agreement) are rules of thumb, not standards. Set real thresholds from the baseline, the risk of the feature and the team's tolerance, and write them down.

## Interview framing
If the user is preparing for interviews, give a short spoken-style answer built on: (1) why exact-match fails, (2) the four property buckets with one concrete example each, (3) reproducibility: seed/temperature, model-version logging, new model = new feature.
