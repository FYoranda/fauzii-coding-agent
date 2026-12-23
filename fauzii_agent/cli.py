"""Command line entry point: fauzii "fix the failing test" --workspace ."""
from __future__ import annotations

import argparse
import sys

from .agent import Agent
from .tools import Workspace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fauzii", description="Fauzii coding agent")
    parser.add_argument("task", help="what the agent should do")
    parser.add_argument("--workspace", default=".", help="workspace root (default: current directory)")
    parser.add_argument("--model", default=None, help="model name (default: FAUZII_MODEL env)")
    parser.add_argument("--base-url", default=None, help="OpenAI-compatible base URL (default: FAUZII_BASE_URL env)")
    parser.add_argument("--max-steps", type=int, default=40)
    args = parser.parse_args(argv)

    agent = Agent(Workspace(args.workspace), base_url=args.base_url,
                  model=args.model, max_steps=args.max_steps)
    print(agent.run(args.task))
    return 0


if __name__ == "__main__":
    sys.exit(main())
