import argparse
import sys
import asyncio
from typing import Optional

from app.connectors import git_log, ide_db, fallback
from app.core import generator, webhook, config


def create_parser():
    parser = argparse.ArgumentParser(prog="ai-standup", description="AI-Standup: The Universal Dev Sync Agent CLI")
    parser.add_argument("--since", type=int, default=24, help="Hours of history to scan")
    parser.add_argument("--slack", type=str, help="Slack webhook URL")
    parser.add_argument("--discord", type=str, help="Discord webhook URL")
    parser.add_argument("--dry-run", action="store_true", help="Print synthesized text instead of dispatching")
    parser.add_argument("--version", action="store_true", help="Show version")
    return parser


def main(argv=None):
    argv = argv or sys.argv[1:]
    parser = create_parser()
    args = parser.parse_args(argv)
    if args.version:
        print("AI-Standup 0.0.0")
        return

    settings = config.load_settings()

    # Collect local context asynchronously
    async def run():
        git_task = asyncio.create_task(git_log.get_git_history(args.since))
        ide_task = asyncio.create_task(ide_db.query_local_ide_databases())
        shell_task = asyncio.create_task(fallback.parse_shell_history())
        clip_task = asyncio.create_task(fallback.get_clipboard_history())

        git_commits, ide_prompts, shell_hits, clip = await asyncio.gather(
            git_task, ide_task, shell_task, clip_task
        )

        context = []
        context.extend(git_commits or [])
        context.extend(ide_prompts or [])
        context.extend(shell_hits or [])
        context.extend(clip or [])

        summary = await generator.synthesize(context)
        if args.dry_run:
            print(summary)
            return

        slack_url = args.slack or settings.slack_webhook
        discord_url = args.discord or settings.discord_webhook
        ok = await webhook.dispatch_standup(summary, slack_url, discord_url)
        if not ok:
            sys.exit(1)

    asyncio.run(run())


if __name__ == "__main__":
    main()
