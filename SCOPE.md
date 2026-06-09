AI-Standup: Scope

In-Scope:
- Local asynchronous Git logs parsing (discover recent commits and summaries).
- Cursor / VS Code SQLite parsing (local `state.vscdb` style DBs to extract AI prompt history).
- Shell history extraction (bash/zsh/fish history files) for recent command context.
- OS clipboard fallback history collection when other connectors are unavailable.
- Dispatch to Slack and Discord using incoming webhook URLs.

Out-of-Scope:
- No SaaS servers or managed backend services — the agent runs locally.
- No UI dashboards or web front-ends; CLI only.
- No persistent remote databases or telemetry collection.
- No user authentication flows for third-party services; webhooks only.
