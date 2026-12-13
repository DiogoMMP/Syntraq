#!/usr/bin/env python3
"""Run the behaviour evals of the Syntraq skills with `claude plugin eval`, by hand. Standard library only.

Usage: python scripts/run_evals.py [--all | --plugin PLUGIN ... | --skill SKILL ...] [--dry-run]

Without a selector it runs the cases of the skills changed since the merge base with --base (branch commits, uncommitted
changes and new files). Each case runs with and without the plugin. Nothing runs in CI or in the pre-commit hook.
"""
import argparse
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

DEFAULT_BASE = "origin/main"
DEFAULT_RUNS = 3
DEFAULT_MODEL = "sonnet"
DEFAULT_THRESHOLD = 0.66
DEFAULT_MAX_COST = 5.0
CASE_SEP = "--"


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def plugin_skills(root: Path) -> Dict[str, List[str]]:
    """For each plugin, the sorted names of its skills (folders under skills/ with a SKILL.md)."""
    result: Dict[str, List[str]] = {}
    plugins = root / "plugins"
    if not plugins.is_dir():
        return result
    for plugin in sorted(plugins.iterdir(), key=lambda p: p.name):
        if not (plugin / ".claude-plugin" / "plugin.json").is_file():
            continue
        skills_dir = plugin / "skills"
        names = []
        if skills_dir.is_dir():
            names = sorted(s.name for s in skills_dir.iterdir() if (s / "SKILL.md").is_file())
        result[plugin.name] = names
    return result


def skill_owner(skills: Dict[str, List[str]]) -> Dict[str, str]:
    """From each skill name to its plugin."""
    return {skill: plugin for plugin, names in skills.items() for skill in names}


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=root, capture_output=True, text=True, encoding="utf-8")


def changed_files(root: Path, base: str) -> List[str]:
    """Files changed on this branch since the merge base with `base`, plus uncommitted and untracked ones."""
    merge_base = git(root, "merge-base", base, "HEAD")
    if merge_base.returncode != 0:
        raise SystemExit(f"cannot find the merge base with {base}")
    names = set()
    for args in (
        ("diff", "--name-only", merge_base.stdout.strip(), "HEAD"),
        ("diff", "--name-only", "HEAD"),
        ("ls-files", "--others", "--exclude-standard"),
    ):
        names.update(line for line in git(root, *args).stdout.splitlines() if line)
    return sorted(names)


def changed_skills(files: List[str], skills: Dict[str, List[str]]) -> List[Tuple[str, str]]:
    """The (plugin, skill) pairs touched by `files`; shared references and scripts touch every skill of the plugin."""
    found = set()
    for name in files:
        parts = name.split("/")
        if len(parts) < 4 or parts[0] != "plugins" or parts[1] not in skills:
            continue
        plugin, area = parts[1], parts[2]
        if area == "skills" and parts[3] in skills[plugin]:
            found.add((plugin, parts[3]))
        elif area == "evals" and parts[3] != "results":
            skill = parts[3].split(CASE_SEP)[0]
            if skill in skills[plugin]:
                found.add((plugin, skill))
        elif area in ("references", "scripts"):
            found.update((plugin, skill) for skill in skills[plugin])
    return sorted(found)


def build_commands(targets: List[Tuple[str, Optional[str]]], opts: argparse.Namespace, claude: str) -> List[Tuple[str, List[str]]]:
    """One (label, command) per target; a target with no skill runs every case of the plugin."""
    commands = []
    for plugin, skill in targets:
        cmd = [
            claude, "plugin", "eval", f"plugins/{plugin}", "--trust-plugin", "--no-publish",
            "--runs", str(opts.runs), "--threshold", str(opts.threshold),
            "--max-cost-usd", str(opts.max_cost_usd), "--model", opts.model,
        ]
        if opts.judge_model is not None:
            cmd += ["--judge-model", opts.judge_model]
        if skill:
            cmd += ["--case", f"{skill}{CASE_SEP}*"]
        commands.append((f"{plugin}/{skill}" if skill else plugin, cmd))
    return commands


def main(argv: Optional[List[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    parser = argparse.ArgumentParser(description="Run the behaviour evals of the Syntraq skills with `claude plugin eval`, by hand.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true", help="run every case of every plugin")
    group.add_argument("--plugin", nargs="+", metavar="PLUGIN", help="run every case of these plugins")
    group.add_argument("--skill", nargs="+", metavar="SKILL", help="run the cases of these skills")
    parser.add_argument("--base", default=DEFAULT_BASE, help=f"ref to compare with when choosing the changed skills (default {DEFAULT_BASE})")
    parser.add_argument("--runs", type=int, default=DEFAULT_RUNS, help=f"runs per case (default {DEFAULT_RUNS})")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"model of the runs (default {DEFAULT_MODEL})")
    parser.add_argument("--judge-model", default=None, help="model of the llm graders (default: the one of claude plugin eval)")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD, help=f"lowest passing score of a case (default {DEFAULT_THRESHOLD})")
    parser.add_argument("--max-cost-usd", type=float, default=DEFAULT_MAX_COST, help=f"cost cap of each claude plugin eval call (default {DEFAULT_MAX_COST})")
    parser.add_argument("--dry-run", action="store_true", help="show the commands without running them")
    args = parser.parse_args(argv)

    root = repo_root()
    skills = plugin_skills(root)
    targets: List[Tuple[str, Optional[str]]]
    if args.all:
        targets = [(p, None) for p in skills]
    elif args.plugin:
        targets = []
        for name in args.plugin:
            if name not in skills:
                print(f"unknown plugin: {name}", file=sys.stderr)
                return 2
            targets.append((name, None))
    elif args.skill:
        owner = skill_owner(skills)
        targets = []
        for name in args.skill:
            if name not in owner:
                print(f"unknown skill: {name}", file=sys.stderr)
                return 2
            targets.append((owner[name], name))
    else:
        try:
            targets = list(changed_skills(changed_files(root, args.base), skills))
        except SystemExit as e:
            print(e, file=sys.stderr)
            return 2
        if not targets:
            print(f"No changed skills since {args.base}: nothing to run.")
            return 0

    runnable: List[Tuple[str, Optional[str]]] = []
    for plugin, skill in targets:
        if skill and not list((root / "plugins" / plugin / "evals").glob(f"{skill}{CASE_SEP}*")):
            print(f"{plugin}/{skill}: no eval cases, skipped")
            continue
        runnable.append((plugin, skill))

    claude = shutil.which("claude")
    if args.dry_run:
        for _, cmd in build_commands(runnable, args, claude or "claude"):
            print(" ".join(shlex.quote(a) for a in cmd))
        return 0
    if claude is None:
        print("claude not found on PATH", file=sys.stderr)
        return 2

    results = []
    for label, cmd in build_commands(runnable, args, claude):
        print(f"== {label}")
        sys.stdout.flush()
        results.append((label, subprocess.run(cmd, cwd=root).returncode))
    print("Summary:")
    for label, code in results:
        print(f"PASS {label}" if code == 0 else f"FAIL {label} (exit {code})")
    return 0 if all(code == 0 for _, code in results) else 1


if __name__ == "__main__":
    sys.exit(main())
