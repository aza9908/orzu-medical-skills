#!/usr/bin/env python3
"""Keep the Orzu copies of AIRL skills in sync with aza9908/airl-skills. Stdlib only.

The skills in skills/ are copies of the same folders in airl-skills, plus one Orzu note
per SKILL.md, inserted right after the frontmatter between <!-- orzu:begin --> and
<!-- orzu:end -->. The notes live in orzu/notes/<skill>.md; edit them there, never
inside skills/. skills.lock.json records the airl-skills commit and the sha256 of every
upstream file.

  python3 scripts/sync_skills.py --src ../airl-skills          # copy + add notes + write lock
  python3 scripts/sync_skills.py --check                       # offline: skills/ == lock + notes
  python3 scripts/sync_skills.py --check --src ../airl-skills  # also: is airl-skills newer?

Exit code of --check: 0 in sync, 1 differences found.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "skills.lock.json"
NOTES = ROOT / "orzu" / "notes"
UPSTREAM = "https://github.com/aza9908/airl-skills"
SKIP = {"__pycache__", ".DS_Store"}
BEGIN = "<!-- orzu:begin. Orzu Medical note: edit orzu/notes/<skill>.md, then run sync_skills.py -->"
END = "<!-- orzu:end -->"
NOTE_RE = re.compile(r"\n" + re.escape(BEGIN) + r"\n.*?\n" + re.escape(END) + r"\n", re.S)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def files_of(skill_dir):
    return sorted(p.relative_to(skill_dir.parent).as_posix() for p in skill_dir.rglob("*")
                  if p.is_file() and not (set(p.parts) & SKIP))


def frontmatter_end(text):
    """Index right after the closing --- line of the frontmatter."""
    m = re.match(r"---\n.*?\n---\n", text, re.S)
    if not m:
        raise SystemExit("SKILL.md without frontmatter")
    return m.end()


def note_block(skill):
    f = NOTES / ("%s.md" % skill)
    if not f.exists():
        return ""
    return "\n%s\n%s\n%s\n" % (BEGIN, f.read_text(encoding="utf-8").strip("\n"), END)


def with_note(rel, data):
    skill, name = rel.split("/", 1)
    block = note_block(skill)
    if name != "SKILL.md" or not block:
        return data
    text = data.decode("utf-8")
    i = frontmatter_end(text)
    return (text[:i] + block + text[i:]).encode("utf-8")


def without_note(rel, data):
    if not rel.endswith("/SKILL.md"):
        return data
    return NOTE_RE.sub("", data.decode("utf-8"), count=1).encode("utf-8")


def upstream_commit(src):
    try:
        r = subprocess.run(["git", "-C", str(src), "rev-parse", "HEAD"],
                           capture_output=True, text=True, check=True)
        return r.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def load_lock():
    if not LOCK.exists():
        raise SystemExit("no skills.lock.json: run with --src ../airl-skills first")
    return json.loads(LOCK.read_text(encoding="utf-8"))


def sync(src):
    lock = load_lock() if LOCK.exists() else {"skills": sorted(p.name for p in (ROOT / "skills").iterdir()
                                                               if p.is_dir())}
    files = {}
    for skill in lock["skills"]:
        up = src / "skills" / skill
        if not (up / "SKILL.md").exists():
            raise SystemExit("%s has no skills/%s/SKILL.md" % (src, skill))
        dst = ROOT / "skills" / skill
        if dst.exists():
            shutil.rmtree(dst)
        for rel in files_of(up):
            data = (src / "skills" / rel).read_bytes()
            files[rel] = sha(data)
            out = ROOT / "skills" / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(with_note(rel, data))
            shutil.copymode(src / "skills" / rel, out)
    lock = {"upstream": UPSTREAM, "commit": upstream_commit(src), "skills": lock["skills"],
            "files": files}
    LOCK.write_text(json.dumps(lock, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("synced %d files of %s from %s at %s" % (len(files), ", ".join(lock["skills"]), src, lock["commit"]))
    return 0


def check(src=None):
    lock = load_lock()
    problems = []
    local_skills = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
    if local_skills != sorted(lock["skills"]):
        problems.append("skills/ has %s, skills.lock.json lists %s" % (local_skills, lock["skills"]))
    local_files = set()
    for skill in lock["skills"]:
        if (ROOT / "skills" / skill).is_dir():
            local_files.update(files_of(ROOT / "skills" / skill))
    for rel in sorted(local_files - set(lock["files"])):
        problems.append("extra file, not in airl-skills: skills/%s" % rel)
    for rel, digest in sorted(lock["files"].items()):
        p = ROOT / "skills" / rel
        if not p.exists():
            problems.append("missing: skills/%s" % rel)
            continue
        data = p.read_bytes()
        if data != with_note(rel, without_note(rel, data)):
            problems.append("Orzu note in skills/%s differs from orzu/notes/ (run sync)" % rel)
        if sha(without_note(rel, data)) != digest:
            problems.append("edited by hand: skills/%s (change it in airl-skills or orzu/notes/, then sync)" % rel)
    for f in sorted(NOTES.glob("*.md")):
        if f.stem not in lock["skills"]:
            problems.append("orzu/notes/%s is for a skill this repo does not ship" % f.name)
    if src:
        for skill in lock["skills"]:
            up = src / "skills" / skill
            ups = {rel: sha((src / "skills" / rel).read_bytes()) for rel in files_of(up)} if up.is_dir() else {}
            mine = {rel: d for rel, d in lock["files"].items() if rel.startswith(skill + "/")}
            for rel in sorted(set(ups) | set(mine)):
                if ups.get(rel) != mine.get(rel):
                    problems.append("airl-skills changed since the last sync: skills/%s (run sync)" % rel)
    for line in problems:
        print(line)
    print("in sync with airl-skills %s" % lock["commit"][:12] if not problems
          else "%d problem(s)" % len(problems))
    return 1 if problems else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src", help="path to a clone of aza9908/airl-skills")
    ap.add_argument("--check", action="store_true", help="only compare, change nothing")
    a = ap.parse_args(argv)
    src = Path(a.src).resolve() if a.src else None
    if a.check:
        return check(src)
    if not src:
        ap.error("--src is required to sync")
    return sync(src)


if __name__ == "__main__":
    sys.exit(main())
