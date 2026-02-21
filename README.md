# PR Risk Agent

Automated pull-request risk detection agent that combines:
- GitHub PR metadata and diff extraction
- Static analysis signals (Semgrep/Bandit when available)
- LLM risk reasoning (Anthropic/OpenAI)
- Similarity lookup from Elasticsearch embeddings
- Automated PR comment and optional Slack alert

## Project Layout

```text
.github/workflows/pr_analysis.yml
agent/
  graph.py
  state.py
  tools/
  prompts/
  models/
integrations/
indexer/
scripts/
tests/
```

## Quick Start

1. Create environment file:
```bash
cp .env.example .env
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start local Elasticsearch (optional for RAG):
```bash
docker compose up -d elasticsearch
```

4. Create vector index:
```bash
python scripts/setup_es_index.py
```

5. Run agent for one PR:
```bash
set REPO_NAME=owner/repo
set PR_NUMBER=123
python -m agent.graph
```

## Environment Variables

See `.env.example`. Minimum required for PR analysis:
- `GITHUB_TOKEN`
- `REPO_NAME`
- `PR_NUMBER`

Optional:
- `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`
- `ELASTICSEARCH_URL`
- `SLACK_WEBHOOK_URL`

## Historical Backfill

```bash
python scripts/seed_historical_prs.py --repo owner/repo --limit 100
```

## Tests

```bash
python -m unittest discover -s tests -p "test_*.py"
```

