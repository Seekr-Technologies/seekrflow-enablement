# SeekrFlow SDK Training

Hands-on training for Solutions Architects and Engineers building on SeekrFlow. Covers the full platform surface — from first API call through multi-agent orchestration, fine-tuning, explainability, contestability, and production patterns.

## Quick Start

```bash
# 1. Clone
git clone https://github.com/Seekr-Technologies/seekrflow-enablement.git
cd seekrflow-enablement

# 2. Environment
cp configs/env.template .env
# Edit .env — add your SEEKR_API_KEY

# 3. Install
pip install -r requirements.txt

# 4. Launch
jupyter notebook
```

## Curriculum Overview

| Module | Notebooks | Topics | Time |
|--------|-----------|--------|------|
| **1. Foundations** | 00-01 | Environment check, SDK client, models, platform overview | 30-40 min |
| **2. Inference** | 02-03 | Chat completions, streaming, vision, image generation | 40-60 min |
| **3. Data Pipeline** | 04-06 | Embeddings, vector DBs, custom chunking, files, ingestion, alignment, Data Jobs | 90-180 min |
| **4. Agents & Tools** | 07-09 | Agent lifecycle, standalone tools, RAG, multi-agent orchestration, platform constraints | 90-120 min |
| **5. Production** | 10-12 | Fine-tuning, deployments, observability, explainability, contestability | 60-120 min |
| **Capstone** | 13 | End-to-end project integrating all modules | 90-120 min |
| **Advanced** | A1-A4 | Reinforcement fine-tuning, MCP/SQL tools, production UIs, API reference | Self-paced |

**Total core track: ~7-10 hours** (varies by pacing and exercise depth).

### Notebook Sequence

| # | Notebook | Time | Prerequisites |
|---|----------|------|---------------|
| 00 | `00-environment-check.ipynb` | 10 min | API key configured |
| 01 | `01-foundations.ipynb` | 25 min | Module 00 |
| 02 | `02-chat-completions.ipynb` | 25 min | Module 01 |
| 03 | `03-vision-multimodal.ipynb` | 20 min | Module 01 |
| 04 | `04-embeddings-vectordb.ipynb` | 25 min | Module 01 |
| 05 | `05-files-ingestion-alignment.ipynb` | 30 min | Module 04 |
| 06 | `06-data-jobs.ipynb` | 30 min | Module 05 |
| 07 | `07-agent-basics.ipynb` | 25 min | Module 02 |
| 08 | `08-tools-and-rag.ipynb` | 35 min | Modules 04, 07 |
| 09 | `09-multi-agent.ipynb` | 25 min | Module 08 |
| 10 | `10-fine-tuning.ipynb` | 30-120 min | Module 05 or 06 |
| 11 | `11-deployments-observability.ipynb` | 25 min | Module 07 |
| 12 | `12-explainability.ipynb` | 30 min | Modules 08, 10 |
| 13 | `13-capstone.ipynb` | 90-120 min | All prior modules |

### Role-Based Tracks

**Inference & Agents:** 00 → 01 → 02 → 04 → 07 → 08 → 09
**Data Pipeline:** 00 → 01 → 04 → 05 → 06 → 10
**Operations & Trust:** 00 → 01 → 07 → 11 → 12

## Data Files

| File | Used In | Description |
|------|---------|-------------|
| `data/NIST.IR.8312.pdf` | 05, 06, 08 | NIST AI explainability principles |
| `data/NIST.SP.800-207.pdf` | 04, 08 | NIST Zero Trust Architecture |
| `data/NIST.SP.800-207.md` | 04 | Pre-ingested markdown (reference) |

## Running Notebooks Headlessly

```bash
# All core notebooks
./run_notebooks.sh --core

# All advanced notebooks
./run_notebooks.sh --advanced

# Specific notebooks
./run_notebooks.sh 02-chat-completions.ipynb 03-vision-multimodal.ipynb
```

## Key SDK Patterns

This training teaches the **current** SeekrFlow SDK patterns:

- **Standalone tools** via `client.tools.create()` with `tool_ids=[]` on agents — five types: FileSearch, RunPython, WebSearch, AgentAsTool, MCPConnector
- **Vector DB ingestion** via `client.vector_database.create_ingestion_job()` with custom chunking parameters
- **Data Jobs** as the unified pipeline for training data generation
- **Agent-as-tool** for multi-agent orchestration
- **Context attribution** for explainability and auditability

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SEEKR_API_KEY` | Yes | Your SeekrFlow API key |
| `SEEKR_BASE_URL` | No | Defaults to `https://flow.seekr.com/v1` |

## Outputs and Artifacts

- `artifacts/ingestion/` — downloaded ingested markdown
- `artifacts/outputs/` — alignment JSONL, generated images
- `artifacts/agent_tools/` — custom Python function scripts

## Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common issues and solutions.
