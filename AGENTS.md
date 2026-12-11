# AGENTS.md

Claude Code skills for the Orzu Medical group (a clinic in Tashkent taking the AIRL
"AI for Work" course). Participants install them with `install.sh` (macOS, Linux) or
`install.ps1` (Windows) into `~/.claude/skills/`. The skills are copies from
aza9908/airl-skills, plus a short Orzu note in each SKILL.md.

## Layout

- `skills/airl-context`, `skills/airl-code-review`, `skills/airl-dwh` - copies of the
  same folders in aza9908/airl-skills (generated, see below)
- `orzu/notes/<skill>.md` - the Orzu note inserted after the frontmatter of that SKILL.md
  (tells Claude which course skills are not installed here and what to do instead)
- `skills.lock.json` - airl-skills commit and sha256 of every copied file
- `scripts/sync_skills.py` - copies skills from airl-skills, inserts notes, writes the lock
- `scripts/validate_skills.py` - shared validator, same file as in aza9908/airl-skills;
  `scripts/validate_skills.allow` lists the course skills Orzu does not ship, with reasons

## Commands

```bash
bash scripts/check.sh                                   # run before every commit
AIRL_SKILLS=../airl-skills bash scripts/check.sh        # also report if airl-skills is newer
python3 scripts/sync_skills.py --src ../airl-skills     # update the copies from a clone of airl-skills
python3 scripts/sync_skills.py --check                  # copies == lock + notes (offline)
```

`check.sh` needs only python3; shellcheck runs when installed (`pip install -r requirements-dev.txt`).
CI: `.github/workflows/checks.yml` runs `check.sh` on pull requests and pushes to `main`; a
second, non-blocking job compares with the current aza9908/airl-skills.

## How to change a skill

1. Text that is right for every AIRL group: change it in aza9908/airl-skills, then run
   `sync_skills.py --src ../airl-skills` here and commit `skills/` with `skills.lock.json`.
2. Orzu-only wording: edit `orzu/notes/<skill>.md`, then run the same sync.
3. Adding a skill for Orzu: add its name to `skills` in `skills.lock.json`, sync, and
   allowlist or explain any `/airl-*` it mentions that Orzu does not ship.

## Do not

- Edit files under `skills/` by hand: `sync_skills.py --check` fails on any hand edit.
- Put real patient data anywhere; examples must use made-up data.
- Commit secrets or `.env` files.
- Rename skills without checking aza9908/airl-skills and airl-vibecoding for name clashes.
