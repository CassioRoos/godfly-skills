#!/usr/bin/env python3
"""Check every skill's metadata, links and pre-approved tools. Needs only Python 3."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"name", "description", "allowed-tools", "metadata", "license"}
WRITES = re.compile(r"(?<![\w(])(?:Bash|Write|Edit|NotebookEdit)(?!\()|Bash\((?:\*|(?:git|gh|kubectl|terraform|docker|rm)(?::\*| \*))\)")


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    fields, key = {}, None
    for line in match.group(1).split("\n"):
        top = re.match(r"([A-Za-z][\w-]*):\s*(.*)$", line)
        if top:
            key, value = top.groups()
            if value and value[0] not in "\"'>|" and re.search(r":\s", value):
                fields.setdefault("!", []).append(f"quote the {key} value: it contains ': '")
            fields[key] = "" if value in {">", "|", ">-", "|-"} else value.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def problems(skill):
    path = skill / "SKILL.md"
    if not path.is_file():
        return ["SKILL.md is missing"]
    text = path.read_text(encoding="utf-8")
    fields = frontmatter(text)
    if fields is None:
        return ["frontmatter is missing or does not start on line 1"]
    found = list(fields.pop("!", []))
    if fields.get("name") != skill.name or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", skill.name):
        found.append(f"name {fields.get('name')!r} must match the folder {skill.name!r}")
    if not 1 <= len(fields.get("description", "")) <= 1024:
        found.append("description must have 1 to 1024 characters")
    if re.search(r"[<>]", fields.get("description", "")):
        found.append("description must not contain angle brackets")
    found += [f"unknown field: {name}" for name in sorted(set(fields) - FIELDS)]
    if len(text.splitlines()) > 500:
        found.append("SKILL.md is over 500 lines")
    if WRITES.search(fields.get("allowed-tools", "")):
        found.append("allowed-tools pre-approves commands that can write; name read-only commands instead")
    linked = set()
    for doc in skill.rglob("*.md"):
        prose = re.sub(r"^(`{3,})[^\n]*\n.*?^\1`*\s*$", "", doc.read_text(encoding="utf-8"), flags=re.S | re.M)
        for target in re.findall(r"\]\(([^)#\s]+)", prose):
            if re.match(r"[a-z]+:", target):
                continue
            resolved = (doc.parent / target).resolve()
            if not resolved.exists():
                found.append(f"{doc.relative_to(skill)}: broken link {target}")
            elif skill.resolve() not in resolved.parents:
                found.append(f"{doc.relative_to(skill)}: link leaves the skill: {target}")
            linked.add(resolved)
    for doc in skill.rglob("*.md"):
        if doc != path and doc.resolve() not in linked:
            found.append(f"{doc.relative_to(skill)}: nothing links to this file")
    return found


def main():
    skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    failed = not skills
    for skill in skills:
        found = problems(skill)
        failed |= bool(found)
        print(f"{skill.name}: {'ok' if not found else ''}")
        for item in found:
            print(f"  - {item}")
    listed = set(re.findall(r"\]\(skills/([a-z0-9-]+)/SKILL\.md\)", (ROOT / "README.md").read_text(encoding="utf-8")))
    if listed != {s.name for s in skills}:
        failed = True
        print(f"README table and skills/ differ: {sorted(listed ^ {s.name for s in skills})}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
