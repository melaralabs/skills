#!/usr/bin/env python3
"""Validate skill manifests, frontmatter, relative links, security rules, and text hygiene."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
EXPECTED_FILES = ("SKILL.md", "README.md", "metadata.json")
PLUGIN_MANIFESTS = (
    ".claude-plugin/marketplace.json",
    ".claude-plugin/plugin.json",
    ".cursor-plugin/marketplace.json",
    ".cursor-plugin/plugin.json",
)
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
BANNED_TEXT_RE = re.compile(
    r"\b(openrouter|litellm|codex|speakeasy|claude code|enforce_verified_zdr)\b",
    re.IGNORECASE,
)
INTERNAL_PATH_RE = re.compile(
    r"(GalRouter|\.localdocs|backend/gateway|backend/contracts|check_shipped\.py|conformance/parity)",
    re.IGNORECASE,
)
SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY)"
)
PRIVATE_HOST_RE = re.compile(r"\b(10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+)\b")
ACTION_USES_RE = re.compile(r"^\s*uses:\s*([^\s#]+)")
PINNED_ACTION_RE = re.compile(r"^[^@]+@[0-9a-f]{40}$")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")


def parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("missing opening YAML frontmatter delimiter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("missing closing YAML frontmatter delimiter")
    raw = text[4:end]
    body = text[end + 5 :]
    data: Dict[str, str] = {}
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"invalid frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data, body


def check_links(path: Path, text: str, problems: List[str]) -> None:
    rel = path.relative_to(ROOT).as_posix()
    for target in LINK_RE.findall(text):
        if target.startswith(("https://", "http://", "#", "mailto:")):
            continue
        clean = target.split("#", 1)[0]
        if not clean:
            continue
        resolved = (path.parent / clean).resolve()
        try:
            resolved.relative_to(ROOT.resolve())
        except ValueError:
            problems.append(f"{rel}: link escapes repository root: {target}")
            continue
        if not resolved.exists():
            problems.append(f"{rel}: broken relative link: {target}")


def check_text_hygiene(path: Path, text: str, problems: List[str]) -> None:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "LICENSE" or rel == "scripts/validate_skills.py":
        return
    for lineno, line in enumerate(text.splitlines(), 1):
        if "\u2014" in line:
            problems.append(f"{rel}:{lineno}: contains em dash")
        if BANNED_TEXT_RE.search(line):
            problems.append(f"{rel}:{lineno}: contains banned term")
        if INTERNAL_PATH_RE.search(line):
            problems.append(f"{rel}:{lineno}: contains internal path")
        if SECRET_RE.search(line):
            problems.append(f"{rel}:{lineno}: matches secret pattern")
        if PRIVATE_HOST_RE.search(line):
            problems.append(f"{rel}:{lineno}: contains private IPv4 address")


def validate_workflows(problems: List[str]) -> None:
    wf_dir = ROOT / ".github" / "workflows"
    if not wf_dir.is_dir():
        problems.append("missing .github/workflows directory")
        return
    for wf in sorted(wf_dir.glob("*.y*ml")):
        text = wf.read_text(encoding="utf-8")
        rel = wf.relative_to(ROOT).as_posix()
        if "permissions:" not in text:
            problems.append(f"{rel}: missing explicit permissions block")
        for lineno, line in enumerate(text.splitlines(), 1):
            match = ACTION_USES_RE.match(line)
            if match and not PINNED_ACTION_RE.match(match.group(1)):
                problems.append(f"{rel}:{lineno}: action not pinned to 40-char SHA: {match.group(1)}")


def validate_manifests(skill_names: List[str], problems: List[str]) -> None:
    expected_refs = [f"./skills/{name}" for name in skill_names]
    for rel in PLUGIN_MANIFESTS:
        path = ROOT / rel
        if not path.is_file():
            problems.append(f"missing manifest: {rel}")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if path.name == "plugin.json":
            if data.get("license") != "Apache-2.0":
                problems.append(f"{rel}: license must be Apache-2.0")
            if sorted(data.get("skills", [])) != sorted(expected_refs):
                problems.append(f"{rel}: skills list does not match {expected_refs}")
        else:
            plugins = data.get("plugins")
            if not isinstance(plugins, list) or not plugins:
                problems.append(f"{rel}: plugins must be a non-empty list")


def validate_skills(problems: List[str]) -> List[str]:
    if not SKILLS_DIR.is_dir():
        problems.append("missing skills directory")
        return []
    names: List[str] = []
    for entry in sorted(SKILLS_DIR.iterdir()):
        if not entry.is_dir():
            continue
        skill_name = entry.name
        if not NAME_RE.fullmatch(skill_name):
            problems.append(f"skills/{skill_name}: invalid skill directory name")
        names.append(skill_name)
        for required in EXPECTED_FILES:
            if not (entry / required).is_file():
                problems.append(f"skills/{skill_name}: missing {required}")
        skill_md = entry / "SKILL.md"
        if skill_md.is_file():
            text = skill_md.read_text(encoding="utf-8")
            try:
                fm, body = parse_frontmatter(text)
            except ValueError as exc:
                problems.append(f"skills/{skill_name}/SKILL.md: {exc}")
                continue
            if fm.get("name") != skill_name:
                problems.append(f"skills/{skill_name}/SKILL.md: frontmatter name must match directory")
            if not fm.get("description"):
                problems.append(f"skills/{skill_name}/SKILL.md: missing frontmatter description")
            if len(body.strip()) < 100:
                problems.append(f"skills/{skill_name}/SKILL.md: body too short")
        meta_path = entry / "metadata.json"
        if meta_path.is_file():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if meta.get("name") != skill_name:
                problems.append(f"skills/{skill_name}/metadata.json: name mismatch")
            if meta.get("license") != "Apache-2.0":
                problems.append(f"skills/{skill_name}/metadata.json: license must be Apache-2.0")
            if not meta.get("version") or not meta.get("description"):
                problems.append(f"skills/{skill_name}/metadata.json: version and description required")
    if not names:
        problems.append("skills directory is empty")
    return names


def main() -> int:
    problems: List[str] = []
    for required in ("LICENSE", "README.md", "README.ru.md"):
        if not (ROOT / required).is_file():
            problems.append(f"missing {required}")

    skill_names = validate_skills(problems)
    validate_manifests(skill_names, problems)
    validate_workflows(problems)

    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.relative_to(ROOT).parts:
            continue
        if path.suffix in (".md", ".json", ".yml", ".yaml", ".py"):
            text = path.read_text(encoding="utf-8")
            check_text_hygiene(path, text, problems)
            if path.suffix == ".md":
                check_links(path, text, problems)

    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    print(f"skills_valid ({len(skill_names)} skills)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
