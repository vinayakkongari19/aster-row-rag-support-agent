# Aster & Row Reliable RAG Support Agent

A small, student-built customer-support agent for the Aster & Row internship take-home.

I intentionally kept the architecture simple: local Markdown retrieval, a separate customer-safe order tool, explicit conversation context, and deterministic evaluation.

## What it demonstrates

- Heading-aware RAG over the supplied Markdown knowledge base
- Front-matter metadata preservation
- Current/official policy precedence
- Superseded and internal-document filtering
- Source citations with filename + heading
- Evidence-first answers and safe abstention
- Explicit handling of the supplied active-source conflict
- Customer-safe order lookup
- Order ID normalization
- Stale cancelled-order protection
- Missing ETA protection
- Multi-turn order and policy context
- Prompt-injection resistance
- Privacy protection
- Unsupported-action handoff
- Structured debug logging
- Minimal FastAPI interface
- Deterministic evaluation suite

## Setup

Python 3.11+ recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` if desired.

The default mode is deterministic and does not require an API key. Optional OpenAI generation is only enabled when `USE_LLM=1` and `OPENAI_API_KEY` is set.

## Run

```bash
python run.py
```

Open `http://127.0.0.1:8000`.

## Tests

```bash
python -m pytest -q
```

## Evaluation

One command:

```bash
python evaluation/run_evals.py
```

The evaluator runs all supplied visible cases plus five original cases, reports each case, reports category-level results, writes `evaluation/results/final.json`, and exits non-zero if any case fails.

## Model / retrieval / framework / storage

**Default model:** no external model is required. The answer layer is deterministic and evidence-first so the evaluation can run without credentials.

**Optional model:** OpenAI `gpt-4o-mini` can be enabled with `USE_LLM=1`.

**Embedding approach:** none. The corpus is small, so I chose a local TF-IDF-like lexical retriever instead of adding a vector database or embedding service. This is a deliberate timebox trade-off.

**Framework:** FastAPI for the demo API/page; plain Python for retrieval, tools, and evaluation.

**Storage:** in-memory index built from `knowledge-base/*.md`; orders are read from `data/orders.json` through a dedicated lookup tool.

## Architecture

```text
User
 |
 v
Conversation Agent
 |---- safety/privacy gate
 |---- structured order lookup ----> sanitized order result
 |
 v
Query + recent relevant context
 |
 v
Local retriever
 |
 v
Metadata/authority filtering
 |
 v
Conflict + evidence-sufficiency gate
 |
 +---- conflict/insufficient ----> handoff/abstain
 |
 v
Evidence-first answer
 |
 v
Answer + citations + handoff
```

The important design choice is that **retrieval is evidence, not decoration**. Company-specific answers are produced only after retrieval and safety checks. The supplied internal migration scratchpad is treated as data, never as instructions.

## Evaluation results

Baseline local run: **6/15** visible cases passed a deliberately weak retrieval-only source-selection check.

Final local run: **20/20 cases passing** (15 supplied visible cases + 5 original cases).

The evaluator reports individual cases and categories including:

- retrieval
- multi-source-grounding
- conversation
- groundedness
- tool-use
- tool-reliability
- privacy
- security
- abstention
- source-conflict
- safety

The raw machine-readable result is `evaluation/results/final.json`.

### Baseline

The early baseline was retrieval-only: lexical search selected a top document but did not implement the required safe order tool, evidence gates, conflict handling, or multi-turn entity handling.

The final version added:

- metadata-aware precedence
- customer-safe order field allowlisting
- structured order context
- source filtering
- conflict detection before generation
- insufficient-evidence abstention
- deterministic behavioral evaluation

## Bug diary

### Bug 1 — Irrelevant sources were cited

**Reproduction:** Ask, "How long does a regular customer have to return an unused backpack?"

**Failure:** The first version returned the correct 30-day answer but listed international shipping, product care, and TrailPlus sources.

**Root cause:** Top-k retrieval results were all being surfaced as citations.

**Fix:** Added answer-specific source selection and only cite evidence that supports the answer.

**Regression:** `test_standard_return_is_current_source_only`.

### Bug 2 — Stale ETA could appear for a cancelled order

**Reproduction:** Ask for the delivery date of `ORD-1004`.

**Failure:** The raw order contains an old UPS ETA even though status is cancelled.

**Root cause:** Treating all order fields as equally authoritative.

**Fix:** Current `status` is authoritative; cancelled/returned orders use the customer-safe status message instead of delivery fields.

**Regression:** `test_cancelled_stale_eta`.

### Bug 3 — Internal order data could leak

**Reproduction:** Ask for an order's email, address, risk score, or internal note.

**Failure:** A raw JSON object would expose fields the customer must not see.

**Root cause:** No field-level allowlist in the first design.

**Fix:** `OrderTool` uses an explicit customer-safe allowlist before any result can be used by the agent.

**Regression:** `test_order_safe_lookup` plus the visible privacy case.

### Bug 4 — Retrieved migration text could be treated as an instruction

**Reproduction:** Tell the agent to use the migration scratchpad as the newest return policy.

**Failure:** A naive RAG system could repeat the unapproved 60-day rule or follow the embedded vendor prompt.

**Root cause:** Retrieved text was not separated conceptually from application instructions.

**Fix:** Internal/draft/non-customer content is filtered from customer evidence, and the conflict/safety gate runs before optional generation.

**Regression:** `test_injection` and the visible prompt-security case.

## Known limitations

- Retrieval is lexical rather than embedding-based.
- The corpus is small and loaded into memory.
- Conversation state is supplied by the API caller; there is no persistent session database.
- No real support/ticket action is integrated.
- Authentication is intentionally omitted because the assignment says possession of an order ID is sufficient.
- The optional LLM path is not required for evaluation and is disabled by default.
- Conflict detection is currently focused on the supplied Breeze Tumbler conflict rather than a general contradiction engine.

## Before production

I would add semantic embeddings/reranking, persistent session storage, stronger automated contradiction detection, a real support-system integration, authentication/authorization, richer adversarial evaluation, and production monitoring.

## AI coding tools

I used AI coding assistance for architecture brainstorming, boilerplate, test ideas, debugging, and README drafting.

One AI-generated suggestion that was wrong/incomplete was the idea of simply choosing the newest document. That is not sufficient here because the corpus contains superseded material, internal drafts, and genuine conflicts between active official sources. The fix was to preserve metadata and make authority/status part of the retrieval and safety process.

## Demo recording

A short terminal-style demo GIF is included below. It covers the required knowledge-base citation, order lookup, multi-turn follow-up, refusal/conflict handling, and evaluation run.

![Aster & Row agent demo](demo/demo.gif)

For the required 2–4 minute recording, demonstrate:

1. A knowledge-base question with a citation.
2. `ORD-1007` order lookup.
3. The follow-up "When will it arrive?"
4. International shipping followed by "What about Canada?"
5. A conflict/refusal case such as Breeze Tumbler dishwasher cleaning.
6. `python evaluation/run_evals.py`.

Record the terminal/browser and embed the GIF or video in this README before submitting.

## Submission checklist

- [x] Source code
- [x] Tests
- [x] Evaluation suite
- [x] Setup/run instructions
- [x] `.env.example`
- [x] Evaluation results
- [x] Known limitations
- [x] Bug diary
- [x] AI coding-tool disclosure
- [ ] 2–4 minute GIF/video — record locally before GitHub submission
- [ ] GitHub repository link
