# AI-Standup: The Universal Dev Sync Agent

AI-Standup is a lightweight, zero-overhead Python CLI that automatically synthesizes daily standup reports from local Git history, IDE chat sessions (Cursor / VS Code), and clipboard history. It then posts the report directly to Slack or Discord, or prints it locally for safe dry-run validation.

## Prerequisites

- Python 3.9 or later
- A free Google Gemini API Key, or any LiteLLM-supported key

## Installation

From the unzipped project directory, install the package globally:

```bash
pip install .
```

This installs the `ai-standup` CLI into your active Python environment.

## Configuration

Set your API key as an environment variable for your shell.

### macOS / Linux

```bash
export GEMINI_API_KEY="your-api-key-here"
```

### Windows (Command Prompt)

```cmd
set GEMINI_API_KEY=your-api-key-here
```

### Windows (PowerShell)

```powershell
$env:GEMINI_API_KEY = "your-api-key-here"
```

## Quick Start & Testing Guide

### Step 1: Local Dry-Run

Run a safe offline test that queries local Git and IDE databases asynchronously and prints the synthesized standup to the terminal:

```bash
ai-standup --since 24 --dry-run
```

This produces a local report with the standard "Yesterday, Today, Blockers" synthesis without sending anything to external services.

### Step 2: Slack / Discord Webhook Dispatching

Send the generated standup directly to Slack or Discord using a webhook URL.

```bash
ai-standup --since 24 --slack "YOUR_SLACK_WEBHOOK_URL"
```

Or:

```bash
ai-standup --since 24 --discord "YOUR_DISCORD_WEBHOOK_URL"
```

## CLI Argument Reference

| Flag | Description |
|------|-------------|
| `--since` | Number of hours of history to scan (default: 24) |
| `--slack` | Slack webhook URL |
| `--discord` | Discord webhook URL |
| `--dry-run` | Prints synthesized text to terminal instead of dispatching |
| `--version` | Shows version |

## Notes

- The tool is designed for local use, keeping workspace data private while synthesizing standup content.
- Use `--dry-run` first to verify output before enabling webhook dispatch.
