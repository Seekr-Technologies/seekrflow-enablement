# Training Path Index

## Module 1: Foundations (30-40 min)

| # | Notebook | Time | Description |
|---|----------|------|-------------|
| 00 | `00-environment-check.ipynb` | 10 min | Validate API key, connectivity, feature availability |
| 01 | `01-foundations.ipynb` | 25 min | SDK client, resource structure, models, platform overview, async client |

## Module 2: Inference (40-60 min)

| # | Notebook | Time | Description |
|---|----------|------|-------------|
| 02 | `02-chat-completions.ipynb` | 25 min | Chat completions, streaming, structured output |
| 03 | `03-vision-multimodal.ipynb` | 20 min | Vision (VLM), image generation, multimodal messages |

## Module 3: Data Pipeline (90-180 min)

| # | Notebook | Time | Description |
|---|----------|------|-------------|
| 04 | `04-embeddings-vectordb.ipynb` | 25 min | Embeddings, vector DBs, custom chunking strategies |
| 05 | `05-files-ingestion-alignment.ipynb` | 30 min | File upload, ingestion, alignment (PRINCIPLE vs CoGFT) |
| 06 | `06-data-jobs.ipynb` | 30 min | Unified Data Jobs pipeline, system prompt generation |

## Module 4: Agents & Tools (90-120 min)

| # | Notebook | Time | Description |
|---|----------|------|-------------|
| 07 | `07-agent-basics.ipynb` | 25 min | Agent lifecycle, threads, runs, reasoning effort, structured output |
| 08 | `08-tools-and-rag.ipynb` | 35 min | Standalone tools (FileSearch, RunPython, WebSearch), full RAG |
| 09 | `09-multi-agent.ipynb` | 25 min | Agent-as-tool orchestration, planner routing, platform constraints |

## Module 5: Production (60-120 min)

| # | Notebook | Time | Description |
|---|----------|------|-------------|
| 10 | `10-fine-tuning.ipynb` | 30-120+ min | Standard, LoRA, training data flow |
| 11 | `11-deployments-observability.ipynb` | 25 min | Deployment lifecycle, span queries |
| 12 | `12-explainability.ipynb` | 30 min | Context attribution, highlight attribution, data attribution, contestability |

## Capstone

| # | Notebook | Time | Description |
|---|----------|------|-------------|
| 13 | `13-capstone.ipynb` | 90-120 min | End-to-end project integrating all modules |

## Advanced Track (in `advanced/`)

| # | Notebook | Description |
|---|----------|-------------|
| A1 | `A1-reinforcement-fine-tuning.ipynb` | Reinforcement FT with graders and reward components |
| A2 | `A2-advanced-tools.ipynb` | MCP Connector, SQL/Postgres RAG, custom functions |
| A3 | `A3-building-production-uis.ipynb` | FastAPI + SSE streaming + API proxy patterns |
| A4 | `A4-api-reference.ipynb` | Complete SDK API reference (all 18 resources) |

## Prerequisite Chains

```
00 → 01 (required for everything)
      ├── 02 → 03
      ├── 04 → 05 → 06
      ├── 07 → 08 → 09
      ├── 10 (needs 05 or 06 output)
      ├── 11 (needs 07+)
      ├── 12 (needs 08, 10 for data attribution)
      └── 13 (all prior modules)
```

## Role-Based Tracks

- **Inference & Agents**: 00 → 01 → 02 → 04 → 07 → 08 → 09
- **Data Pipeline**: 00 → 01 → 04 → 05 → 06 → 10
- **Operations & Trust**: 00 → 01 → 07 → 11 → 12
- **Full Platform**: All core (00-13), then advanced as needed

## Expected Outputs

- `artifacts/ingestion/` — ingested markdown downloads
- `artifacts/outputs/` — alignment JSONL, generated images
- `artifacts/agent_tools/` — custom Python function scripts
