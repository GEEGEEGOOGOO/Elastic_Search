# Task Boundary

## In Scope
- `agent/**`
- `integrations/**`
- `indexer/**`
- `scripts/**`
- `tests/**`
- `.github/workflows/pr_analysis.yml`
- `Dockerfile`
- `docker-compose.yml`
- `requirements.txt`
- `.env.example`
- `README.md`
- `RULEBOOK.md`
- `docs/TASK_BOUNDARY.md`

## Out of Scope
- Any files outside the repository root.
- Any unrelated components not listed in the implementation plan.
- Destructive refactors or removal of existing assets.

## Boundary Guardrails
1. Additive-first changes only.
2. No deletion of files.
3. Keep module responsibilities aligned to the implementation plan.
