# PR Risk Agent Rulebook

## Operating Rules
1. Use deterministic behavior (`TEMPERATURE=0`) for prompts and decision logic.
2. Do not delete existing files or components.
3. Keep changes inside a defined task boundary.
4. Work step by step: design, validate assumptions, implement, test, then summarize gaps.
5. Prefer safe fallbacks when external services or binaries are unavailable.

## Task List
1. Analyze `PR_Risk_Agent_Implementation_Plan.md` and extract build targets.
2. Define architecture and create bounded project structure.
3. Implement core agent modules and integrations.
4. Add orchestration, automation scripts, CI workflow, and runtime assets.
5. Add unit tests for critical functions.
6. Run local verification (tests + basic static checks) and report blockers.

## Functions To Implement
- PR fetching and diff chunking
- Static analysis execution and heuristic risk signals
- Embedding generation and vector similarity search
- LLM risk analysis and structured JSON parsing
- PR comment formatting/posting and Slack alerts
- Graph orchestration for end-to-end agent execution
- Historical PR indexing helpers
