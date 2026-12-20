#!/usr/bin/env python3
"""add_engine.py - add another upstream skill/repo (zip or folder) into engines/ safely.

    add_engine.py <repo.zip|folder> [--name slug] [--keywords "regex,regex"] [--modes ANIMATION,HYBRID] [--note "one line"]
    add_engine.py --list

What it does: extracts the repo, renames every nested SKILL.md -> UPSTREAM_SKILL.md (so agents don't register them as separate skills),
copies the LICENSE into upstream-licenses/, writes engines/<name>/, registers it in engines/registry.json (route.py uses `keywords` to
suggest it), appends a row to references/15-sources-and-attribution.md and writes a stub playbook references/20-engine-<name>.md.
You then read that engine's UPSTREAM_SKILL.md once and fill the stub (what it is good for, the 3 commands that matter).
"""
import argparse, json, re, shutil, sys, tempfile, zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
EXCL = {".git", "node_modules", "__pycache__", ".github", ".DS_Store"}
BIG = 8 * 1024 * 1024


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?"); ap.add_argument("--name"); ap.add_argument("--keywords", default=""); ap.add_argument("--modes", default="ANIMATION")
    ap.add_argument("--note", default=""); ap.add_argument("--list", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    reg_f = SKILL / "engines" / "registry.json"
    reg = json.loads(reg_f.read_text()) if reg_f.exists() else {"engines": []}
    if a.list or not a.src:
        for e in reg["engines"]: print(f"{e['name']:24s} {','.join(e.get('modes', [])):20s} {e.get('note','')}")
        return
    src = Path(a.src)
    tmp = Path(tempfile.mkdtemp(prefix="addeng_"))
    if src.is_file() and src.suffix == ".zip":
        zipfile.ZipFile(src).extractall(tmp); root = tmp
    elif src.is_dir(): root = src
    else: sys.exit("src must be a .zip or a folder")
    kids = [k for k in root.iterdir() if k.name not in EXCL]
    if len(kids) == 1 and kids[0].is_dir(): root = kids[0]
    if len(list(root.iterdir())) == 1 and next(root.iterdir()).is_dir() and not (root / "SKILL.md").exists() and next(root.iterdir()).name.endswith("-main"):
        root = next(root.iterdir())
    name = re.sub(r"[^a-z0-9-]+", "-", (a.name or re.sub(r"-(main|master)$", "", root.name)).lower()).strip("-")
    dst = SKILL / "engines" / name
    if dst.exists():
        if not a.force: sys.exit(f"{dst} exists (use --force to replace)")
        shutil.rmtree(dst)
    shutil.copytree(root, dst, ignore=shutil.ignore_patterns(*EXCL))
    big = [p for p in dst.rglob("*") if p.is_file() and p.stat().st_size > BIG]
    for p in big: print(f"WARNING large file ({p.stat().st_size//1048576} MB): {p.relative_to(SKILL)} - consider deleting (fonts/demos/media)")
    renamed = []
    for p in list(dst.rglob("SKILL.md")):
        p.rename(p.with_name("UPSTREAM_SKILL.md")); renamed.append(p.parent)
    lic = next((p for p in dst.glob("LICENSE*")), None)
    if lic: shutil.copy2(lic, SKILL / "upstream-licenses" / f"{name}.LICENSE")
    else: print("WARNING no LICENSE found: check the upstream licence before redistributing")
    first = next(iter(sorted(dst.rglob("UPSTREAM_SKILL.md"), key=lambda p: len(p.parts))), None)
    desc, author = "", ""
    if first:
        t = first.read_text(errors="ignore"); m = re.search(r"description:\s*(?:>\s*\n)?\s*(.+?)(?:\n[a-z-]+:|\n---)", t, re.S)
        desc = re.sub(r"\s+", " ", m.group(1)).strip()[:300] if m else ""
    if lic:
        m = re.search(r"Copyright \(c\) \d+ (.+)", lic.read_text(errors="ignore")); author = m.group(1).strip() if m else ""
    entry = {"name": name, "path": f"engines/{name}", "skill_docs": [str(p.relative_to(SKILL)) for p in sorted(dst.rglob("UPSTREAM_SKILL.md"))][:6],
             "modes": [m.strip() for m in a.modes.split(",") if m.strip()], "keywords": [k.strip() for k in a.keywords.split(",") if k.strip()],
             "note": a.note or desc[:120]}
    reg["engines"] = [e for e in reg["engines"] if e["name"] != name] + [entry]
    reg_f.write_text(json.dumps(reg, indent=2))
    ref15 = SKILL / "references" / "15-sources-and-attribution.md"
    if ref15.exists():
        txt = ref15.read_text().rstrip()
        def _strip(m):
            items = [x.strip() for x in m.group(1).split(",") if x.strip() and name.lower() not in x.lower()]
            return "Not supplied (not merged): " + (", ".join(items) if items else "none") + "."
        txt = re.sub(r"Not supplied \(not merged\): (.*?)\.(?=\n|$)", _strip, txt)
        ref15.write_text(txt + f"\n| {name} (added) | {author or '?'} | {desc[:80] or 'see UPSTREAM_SKILL.md'} | `engines/{name}` |\n")
    stub = SKILL / "references" / f"20-engine-{name}.md"
    top = sorted(p.name + ("/" if p.is_dir() else "") for p in dst.iterdir())[:25]
    stub.write_text(f"# Engine: {name} (added with add_engine.py)\n\nOriginal skill text(s): {', '.join(entry['skill_docs']) or '(none found)'}\n"
                    f"Author/licence: {author or '?'} (see upstream-licenses/{name}.LICENSE)\n\nDescription: {desc}\n\nTop level: {', '.join(top)}\n\n"
                    "## TODO for the agent that added it\n- Read the UPSTREAM_SKILL.md once; write here: best for (modes), the 3 commands that matter, inputs/outputs, deps, known limits.\n"
                    "- Make it produce `out/seg/<id>.mp4` (silent, project size/fps) so compose.py can stitch it; add keywords to engines/registry.json.\n"
                    "- Add one line for it to SKILL.md section 3 only if it opens a new mode.\n")
    print(f"added engine '{name}' -> {dst}\n  nested skills renamed: {len(renamed)}\n  registry: {reg_f}\n  stub: {stub}\nnext: read {first.relative_to(SKILL) if first else dst}")


if __name__ == "__main__":
    main()
