"""Skills: markdown instruction files the agent loads on demand.

A skill is a folder with a SKILL.md. The first heading is its name, the
rest is instructions appended to the system prompt when the skill is
selected. Skills carry no code and cannot widen the tool boundaries.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class Skill:
    name: str
    path: Path
    body: str


def load_skills(directory: str | Path) -> list[Skill]:
    root = Path(directory)
    if not root.is_dir():
        return []
    skills: list[Skill] = []
    for skill_file in sorted(root.glob("*/SKILL.md")):
        text = skill_file.read_text(encoding="utf-8")
        name = skill_file.parent.name
        for line in text.splitlines():
            if line.startswith("# "):
                name = line[2:].strip() or name
                break
        skills.append(Skill(name=name, path=skill_file, body=text))
    return skills


def skills_prompt(skills: list[Skill]) -> str:
    if not skills:
        return ""
    parts = ["\n\nLoaded skills:"]
    for skill in skills:
        parts.append(f"\n--- skill: {skill.name} ---\n{skill.body}")
    return "\n".join(parts)
