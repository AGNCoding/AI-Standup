AI-Standup: Architecture

Folder layout

├── app/
│   ├── __init__.py
│   ├── main.py             # CLI Entrypoint (argparse)
│   ├── connectors/         # Local data discovery modules
│   │   ├── __init__.py
│   │   ├── git_log.py
│   │   ├── ide_db.py
   │   └── fallback.py
│   └── core/               # LLM integration & dispatchers
│       ├── __init__.py
│       ├── config.py
│       ├── generator.py
│       └── webhook.py
├── tests/                  # Integration and Unit Tests
│   ├── __init__.py
│   ├── test_connectors.py
│   └── test_core.py
├── SCOPE.md
├── ARCHITECTURE.md
└── requirements.txt

Data pipeline flow

1. Discovery: connectors scan local sources (git logs, IDE DBs, shell and clipboard) and emit structured prompt fragments.
2. Synthesis: `core.generator` accepts fragments and uses a local-configured LLM client to produce a concise standup summary.
3. Dispatch: `core.webhook` posts the synthesized payload to configured Slack and Discord webhook endpoints.

Error handling boundaries

- Connectors should attempt best-effort local discovery; failures in one connector must not stop the pipeline — fall back to other sources.
- Synthesis errors must be retried with exponential backoff where possible and recorded to local logs.
- Dispatch failures (HTTP errors) must be surfaced to the CLI with clear exit codes and should not block future dispatch attempts.
