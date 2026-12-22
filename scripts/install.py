#!/usr/bin/env python3
"""Install these skills into Claude Code and Codex, keeping a backup of what they replace.

Without --apply this only prints what would change. Existing skills are moved to
<config>/skill-backups/<time>/, never deleted. Symlinked skills are left alone.

  install.py                          preview for every host found
  install.py --apply                  install
  install.py --apply --retire NAME    also move an installed skill you no longer want
  install.py --from DIR --skill NAME  install from another folder of skills
"""
import argparse
import filecmp
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time

REPO = Path(__file__).resolve().parents[1]
SKIP = {".DS_Store", "__pycache__"}
NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def hosts():
    home = Path.home()
    return {"claude": Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude"),
            "codex": Path(os.environ.get("CODEX_HOME") or home / ".codex")}


def files(root):
    """Relative path -> file for everything that counts as skill content."""
    found = {}
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if SKIP & set(relative.parts) or path.suffix in {".pyc", ".pyo"}:
            continue
        if path.is_symlink() or not path.is_dir():
            found[relative] = path
    return found


def same(a, b):
    left, right = files(a), files(b)
    return left.keys() == right.keys() and all(
        not left[k].is_symlink() and not right[k].is_symlink()
        and filecmp.cmp(left[k], right[k], shallow=False)
        and (left[k].stat().st_mode & 0o111) == (right[k].stat().st_mode & 0o111) for k in left)


def plan(source, names, target, retire):
    """Return (action, name) pairs. Nothing on disk changes here."""
    steps = []
    for name in names:
        dest = target / name
        if dest.is_symlink():
            steps.append(("linked", name))
        elif not dest.exists():
            steps.append(("add", name))
        elif not dest.is_dir():
            raise ValueError(f"{dest} exists and is not a folder")
        else:
            steps.append(("same" if same(source / name, dest) else "update", name))
    for name in retire:
        dest = target / name
        if dest.is_symlink():
            steps.append(("linked", name))
        elif dest.is_dir():
            steps.append(("retire", name))
        else:
            steps.append(("absent", name))
    return steps


def apply(source, target, steps, config):
    todo = [(action, name) for action, name in steps if action in {"add", "update", "retire"}]
    if not todo:
        return None
    parent = config / "skill-backups"
    parent.mkdir(parents=True, exist_ok=True)
    target.mkdir(parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d-%H%M%S-"), dir=parent))
    staging = backup / ".staging"
    # Copy everything first, so a failed copy changes no installed skill.
    for action, name in todo:
        if action != "retire":
            shutil.copytree(source / name, staging / name,
                            ignore=shutil.ignore_patterns(*SKIP, "*.pyc", "*.pyo"))
            if not same(source / name, staging / name):
                raise ValueError(f"copy of {name} does not match its source; nothing was installed")
    for action, name in todo:
        dest = target / name
        if action != "add":
            os.rename(dest, backup / name)
        if action != "retire":
            try:
                os.rename(staging / name, dest)
            except OSError:
                if action == "update":
                    os.rename(backup / name, dest)
                raise
    if staging.is_dir():
        staging.rmdir()
    if not any(backup.iterdir()):
        backup.rmdir()
        return None
    return backup


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="make the changes")
    parser.add_argument("--host", action="append", choices=["claude", "codex"], help="default: every host found")
    parser.add_argument("--from", dest="source", type=Path, default=REPO / "skills", metavar="DIR")
    parser.add_argument("--skill", action="append", metavar="NAME", help="default: every skill in the source")
    parser.add_argument("--retire", action="append", default=[], metavar="NAME")
    args = parser.parse_args()

    source = args.source.expanduser().resolve()
    available = sorted(p.parent.name for p in source.glob("*/SKILL.md"))
    if not available:
        raise ValueError(f"no skills found in {source}")
    names = list(dict.fromkeys(args.skill or available))
    for name in names + args.retire:
        if not NAME.match(name):
            raise ValueError(f"not a skill name: {name}")
    unknown = sorted(set(names) - set(available))
    if unknown:
        raise ValueError(f"not in {source}: {', '.join(unknown)}")
    if set(names) & set(args.retire):
        raise ValueError("a skill cannot be both installed and retired")

    known = hosts()
    chosen = args.host or [h for h in known if known[h].is_dir()]
    if not chosen:
        raise ValueError("found neither Claude Code nor Codex; choose one with --host")
    plans = {}
    for host in dict.fromkeys(chosen):
        target = known[host] / "skills"
        if target.exists() and source == target.resolve():
            raise ValueError(f"the source is already the {host} skills folder")
        plans[host] = plan(source, names, target, list(dict.fromkeys(args.retire)))

    pending = False
    for host, steps in plans.items():
        target = known[host] / "skills"
        print(f"{host}: {target}")
        for action, name in steps:
            print(f"  {action:<7} {name}")
            pending |= action in {"add", "update", "retire"}
        others = sorted(p.name for p in target.glob("*") if (p / "SKILL.md").is_file()
                        and p.name not in names + args.retire) if target.is_dir() else []
        if others:
            print(f"  not managed here: {', '.join(others)}")
        if args.apply:
            backup = apply(source, target, steps, known[host])
            if backup:
                print(f"  backup: {backup}")
            if any(action == "add" or action == "update" for action, _ in steps) and not all(
                    (target / n).is_symlink() or same(source / n, target / n) for n in names):
                raise ValueError(f"{host}: installed files do not match the source")
    if args.apply:
        print("Done. Start a new session to load the changes." if pending else "Already up to date.")
    else:
        print("Preview only. Add --apply to make these changes." if pending else "Already up to date.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, shutil.Error) as exc:
        print(f"install: FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
