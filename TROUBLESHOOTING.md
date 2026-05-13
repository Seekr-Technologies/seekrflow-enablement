# Troubleshooting

## Authentication

- **401 Unauthorized**: Confirm `SEEKR_API_KEY` is set and active (in `.env` or shell).
- If your environment requires a custom endpoint, set `SEEKR_BASE_URL` (default: `https://flow.seekr.com/v1`).

## Connectivity

- **Connection reset / timeouts**: Retry the cell. Ingestion, alignment, and fine-tuning jobs can be long-running.
- If you were offline, rerun the failed cell after reconnecting.

## Chat Completions

- `client.completions.create()` raises `NotImplementedError`. Use `client.chat.completions.create()` for all text generation.

## Vector Database

- Names must use English letters, numbers, and spaces only (no hyphens or special characters).
- `vector_database.create()` requires a `model` parameter (the embedding model name).
- Use `create_ingestion_job()` to load files — the old `add_file()` method no longer exists.

## Tools

- **Standalone tools**: Use `client.tools.create(CreateFileSearch(...))` and pass the returned `tool.id` to agents via `tool_ids=[]`.
- Five tool types: `FileSearch`, `RunPython`, `WebSearch`, `AgentAsTool`, `MCPConnector`.
- The `tools=[]` parameter on `CreateAgentRequest` is deprecated and will trigger warnings.
- Custom function uploads validate docstring formatting — include typed `Args` and `Returns` sections.

## MCP Connector

- `CreateMCPConnector(config=MCPConnectorConfig(url=...))` connects a remote MCP server to your agent.
- Three auth modes: no-auth (returns `Active`), DCR (returns `Pending_authorization` with `authorization_url`), pre-registered OAuth (`client_id` + `client_secret`).
- `client_id` and `client_secret` must be provided together or not at all.
- URL and credentials are immutable after creation — delete and recreate to change them.
- The connector gives the agent access to *all* tools on the MCP server; you cannot select individual tools.

## Data Jobs

- Choose the right `DataJobType`: `PRINCIPLE_FILES` for general Q&A, `CONTEXT_GROUNDED_FILES` for passage-grounded triples.
- Files must be uploaded with `purpose=FilePurpose.Alignment` before adding to a data job.

## Alignment

- `AlignmentType.CONTEXT_DATA` instructions must ask for passage-grounded Q&A (not generic questions).
- `AlignmentType.PRINCIPLE` is for general instruction-following Q&A pairs.

## Agents

- Agents must reach `ACTIVE` status before running. Poll `client.agents.retrieve(agent_id).status`.
- `reasoning_effort` options: `LOW`, `MEDIUM`, `HIGH`, `PERFORMANCE_OPTIMIZED`, `SPEED_OPTIMIZED`.

## Vision / Images

- Vision requires a VLM model (e.g., Qwen2-VL). Check availability via `client.models.list()`.
- A model appearing in the catalog does NOT guarantee it is deployed for inference. Notebook 03 validates models before using them.
- Image generation uses FLUX models. If you get a 404, list models and choose an available image model.

## Explainability

- Context attribution requires a `context`, `query`, and `response` string.
- From-run attribution requires a completed agent run with tool calls (FileSearch, WebSearch, etc.).
- `num_ablations` must be between 32 and 256 if specified.

## Fine-Tuning

- `experiment_name` is required in `TrainingConfig` — it becomes the suffix for the output model name (max 40 characters).
- Training files must have `purpose=fine-tune`. If you only have alignment-purpose files, re-upload with `purpose=FilePurpose.FineTune`.
- `FineTuneType.REINFORCEMENT` requires `RewardComponents` with at least one `Grader`.
- `RewardComponents`: when all weights are explicitly set, `format_reward_weight` + all grader weights must sum to 1.0.
- LoRA config validation: the base model must have `supports_lora=True`.

## Structured Output (Agents)

- `response_format` on agent runs expects a **JSON Schema** dict (e.g., `{"type": "object", "properties": {...}}`), NOT OpenAI-style `{"type": "json_object"}`.
- You can also pass a Pydantic model class — it is automatically converted to JSON Schema.

## Projects

- Duplicate project names cause 409 conflicts (`ConflictError`, not `APIError`). Use timestamp-based names or catch `ConflictError` specifically.

## Python Version

- Use `datetime.now(datetime.UTC)` instead of `datetime.utcnow()` (deprecated in Python 3.12+).
