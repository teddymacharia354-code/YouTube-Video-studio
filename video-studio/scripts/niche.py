#!/usr/bin/env python3
"""niche.py - channel profiles ("niches"): list, show, new, check, use.

    niche.py list [--project DIR]
    niche.py show <slug>
    niche.py new <slug> [--title "..."] [--here | --skill]     scaffold from niches/_template (default: ~/.video-studio/niches)
    niche.py check <slug>                                      required sections + production defaults present?
    niche.py use <slug> --project DIR                          copy niche.md + bible.md into a project (studio.py init --niche does this)
    niche.py defaults <slug> --json                            machine-read "## Production defaults"

Search order: ./niches -> $VIDEO_STUDIO_NICHES -> ~/.video-studio/niches -> <skill>/niches
"""
import argparse, json, os, re, shutil, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
REQUIRED = ["One-line promise", "Audience", "Viewer experience", "Concepts", "Episode formula", "Recurring cast", "Packaging patterns",
            "Hook patterns", "Tone", "Production defaults", "Analytics hypotheses"]
DEFAULT_KEYS = ["mode", "primary_engine", "platform", "format", "length_s"]


def roots(project=None):
    r = []
    if project: r.append(Path(project) / "niches")
    r.append(Path.cwd() / "niches")
    if os.environ.get("VIDEO_STUDIO_NICHES"): r.append(Path(os.environ["VIDEO_STUDIO_NICHES"]))
    r.append(Path.home() / ".video-studio" / "niches")
    r.append(SKILL / "niches")
    seen, out = set(), []
    for x in r:
        if str(x) not in seen: seen.add(str(x)); out.append(x)
    return out


def find(slug, project=None):
    for r in roots(project):
        d = r / slug
        if (d / "niche.md").exists(): return d
    return None


def front(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    d = {}
    if m:
        for l in m.group(1).splitlines():
            if ":" in l: k, v = l.split(":", 1); d[k.strip()] = v.strip()
    return d


def parse_defaults(text):
    m = re.search(r"^## Production defaults\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    d = {}
    if m:
        for l in m.group(1).splitlines():
            l = l.split("#")[0] if not l.strip().startswith("style_args") else l.split("  #")[0]
            if ":" in l and not l.strip().startswith("("):
                k, v = l.split(":", 1)
                if k.strip() and re.match(r"^[a-z_]+$", k.strip()): d[k.strip()] = v.strip()
    return d


def cmd_list(a):
    seen = set()
    print(f"{'slug':22s} {'status':8s} {'mode':10s} {'engine':14s} where")
    for r in roots(a.project):
        if not r.exists(): continue
        for d in sorted(r.iterdir()):
            if d.is_dir() and not d.name.startswith("_") and (d / "niche.md").exists() and d.name not in seen:
                seen.add(d.name); t = (d / "niche.md").read_text(); f = front(t); df = parse_defaults(t)
                print(f"{d.name:22s} {f.get('status','?'):8s} {df.get('mode','?'):10s} {df.get('primary_engine','?'):14s} {r}")
    if not seen: print("(none found)")


def cmd_show(a):
    d = find(a.slug, a.project) or sys.exit(f"niche '{a.slug}' not found (niche.py list)")
    print((d / "niche.md").read_text())


def cmd_new(a):
    base = (Path.cwd() / "niches") if a.here else (SKILL / "niches" if a.skill else Path.home() / ".video-studio" / "niches")
    dst = base / a.slug
    if dst.exists(): sys.exit(f"{dst} already exists")
    shutil.copytree(SKILL / "niches" / "_template", dst)
    t = (dst / "niche.md").read_text().replace("name: my-niche", f"name: {a.slug}").replace("title: My Niche (working title)", f"title: {a.title or a.slug}")
    (dst / "niche.md").write_text(t)
    print(f"created {dst}\nfill niche.md (start with Viewer experience, references/16-viewer-psychology.md), bible.md, then: niche.py check {a.slug}")


def check(slug, project=None):
    d = find(slug, project)
    if not d: return ["not found"], None
    t = (d / "niche.md").read_text(); errs = []
    for h in REQUIRED:
        if not re.search(rf"^##\s+.*{re.escape(h)}", t, re.M | re.I): errs.append(f"missing section: {h}")
    df = parse_defaults(t)
    for k in DEFAULT_KEYS:
        if not df.get(k) or df[k].startswith("("): errs.append(f"production default '{k}' empty")
    if not re.search(r"^## One-line promise\s*\n+(?!\(What)\S", t, re.M): errs.append("one-line promise is still the template prompt")
    return errs, d


def cmd_check(a):
    errs, d = check(a.slug, a.project)
    print(f"[{'FAIL' if errs else 'OK'}] {a.slug} {d or ''}")
    for e in errs: print("   -", e)
    sys.exit(1 if errs else 0)


def use(slug, project):
    d = find(slug, project) or sys.exit(f"niche '{slug}' not found")
    p = Path(project); p.mkdir(parents=True, exist_ok=True)
    shutil.copy2(d / "niche.md", p / "niche.md")
    if (d / "bible.md").exists(): shutil.copy2(d / "bible.md", p / "bible.md")
    (p / "niche.txt").write_text(f"{slug}\n{d}\n")
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("list"); s.add_argument("--project")
    for n in ("show", "check"):
        s = sp.add_parser(n); s.add_argument("slug"); s.add_argument("--project")
    s = sp.add_parser("new"); s.add_argument("slug"); s.add_argument("--title"); s.add_argument("--here", action="store_true"); s.add_argument("--skill", action="store_true")
    s = sp.add_parser("use"); s.add_argument("slug"); s.add_argument("--project", required=True)
    s = sp.add_parser("defaults"); s.add_argument("slug"); s.add_argument("--project"); s.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.cmd == "list": cmd_list(a)
    elif a.cmd == "show": cmd_show(a)
    elif a.cmd == "new": cmd_new(a)
    elif a.cmd == "check": cmd_check(a)
    elif a.cmd == "use": print("niche copied from", use(a.slug, a.project))
    elif a.cmd == "defaults":
        d = find(a.slug, a.project) or sys.exit("not found")
        df = parse_defaults((d / "niche.md").read_text())
        print(json.dumps(df, indent=2) if a.json else "\n".join(f"{k}: {v}" for k, v in df.items()))


if __name__ == "__main__":
    main()
