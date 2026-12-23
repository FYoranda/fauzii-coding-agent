"""Command line entry point: fauzii "fix the failing test" --workspace ."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .agent import Agent
from .config import Config
from .tools import Workspace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fauzii", description="Fauzii coding agent")
    parser.add_argument("task", nargs="?", help="what the agent should do")
    parser.add_argument("--workspace", default=".", help="workspace root (default: current directory)")
    parser.add_argument("--model", default=None, help="model name (default: FAUZII_MODEL env)")
    parser.add_argument("--base-url", default=None, help="OpenAI-compatible base URL (default: FAUZII_BASE_URL env)")
    parser.add_argument("--max-steps", type=int, default=None)
    parser.add_argument("--config", default=None, help="path to a JSON config file")
    parser.add_argument("--transcript-dir", default=None,
                        help="save a redacted JSONL transcript of the run here")
    parser.add_argument("--show-config", action="store_true",
                        help="print the effective config (secrets redacted) and exit")
    parser.add_argument("--provider", default=None,
                        help="provider preset: malibu, openai, openrouter, ollama, lmstudio")
    parser.add_argument("--fallback", default=None,
                        help="comma-separated provider presets tried in order on transient failure")
    parser.add_argument("--skills-dir", default=None,
                        help="directory of skill folders (each with SKILL.md)")
    parser.add_argument("--interactive", action="store_true",
                        help="read tasks from stdin, one per line, until EOF or 'exit'")
    parser.add_argument("--stream", action="store_true",
                        help="stream the model response token by token")
    parser.add_argument("--approve", action="store_true",
                        help="ask before write and command tools run")
    parser.add_argument("--resume", default=None,
                        help="resume from a saved transcript JSONL file")
    args = parser.parse_args(argv)

    import os

    from .client import ChatClient
    from .providers import FallbackClient, config_for
    from .skills import load_skills

    if args.provider:
        config = config_for(args.provider, os.environ, model=args.model)
        if args.max_steps:
            config.max_steps = args.max_steps
    else:
        config = Config.load(args.config, base_url=args.base_url,
                             model=args.model, max_steps=args.max_steps)
    if args.show_config:
        print(json.dumps(config.redacted(), indent=2))
        return 0
    if not args.task and not args.interactive:
        parser.error("task is required unless --show-config or --interactive is used")

    client = None
    if args.fallback:
        names = [n.strip() for n in args.fallback.split(",") if n.strip()]
        client = FallbackClient([ChatClient(config_for(n, os.environ)) for n in names])
    elif args.stream:
        from .streaming import StreamingClient

        client = StreamingClient(config)

    from .approval import ApprovalGate
    from .resume import load_transcript

    agent = Agent(Workspace(args.workspace), config=config, client=client,
                  transcript_dir=Path(args.transcript_dir) if args.transcript_dir else None,
                  skills=load_skills(args.skills_dir) if args.skills_dir else [],
                  approval=ApprovalGate(enabled=True) if args.approve else None,
                  history=load_transcript(args.resume) if args.resume else None)
    if args.interactive:
        for line in sys.stdin:
            task = line.strip()
            if not task or task.lower() in {"exit", "quit"}:
                break
            print(agent.run(task))
        return 0
    print(agent.run(args.task))
    return 0


if __name__ == "__main__":
    sys.exit(main())
