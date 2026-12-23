#!/usr/bin/env python3
"""character.py - prepare, validate, preview and compile custom artwork characters.

  character.py validate <character.json> [--json] [--fix]
  character.py repair <character.json> [--out fixed.json]
  character.py compile <character.json> --out rig.json [--namespace hero]
  character.py preview <character.json> --out preview/ [--frames 48] [--no-video]
"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from production import characters  # noqa: E402


def print_report(report):
    status = "PASS" if report["ok"] else "FAIL"
    print(f"[{status}] {report.get('character')} - {report.get('parts', 0)} parts, {len(report['errors'])} errors, {len(report['warnings'])} warnings")
    for item in report["errors"]:
        print(f"  ERROR {item['path']}: {item['message']}")
        if item.get("suggestion"):
            print(f"        fix: {item['suggestion']}")
    for item in report["warnings"]:
        print(f"  WARN  {item['path']}: {item['message']}")
        if item.get("suggestion"):
            print(f"        fix: {item['suggestion']}")


def cmd_validate(args):
    report = characters.validate_character(args.character)
    if args.fix:
        data, changes = characters.repair_character(args.character)
        out = Path(args.out).resolve() if args.out else Path(args.character).resolve()
        out.write_text(json.dumps(data, indent=1) + "\n")
        print(f"Auto-fixes applied to {out}:")
        for change in changes:
            print("  -", change)
        if not changes:
            print("  (no safe automatic fixes needed)")
        report = characters.validate_character(out)
    print_report(report)
    if args.json:
        print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


def cmd_repair(args):
    data, changes = characters.repair_character(args.character)
    out = Path(args.out).resolve() if args.out else Path(args.character).resolve()
    out.write_text(json.dumps(data, indent=1) + "\n")
    print(f"Wrote {out}")
    for change in changes:
        print("  -", change)
    report = characters.validate_character(out)
    print_report(report)
    return 0 if report["ok"] else 1


def cmd_compile(args):
    try:
        rig = characters.compile_character(args.character, namespace=args.namespace, validate=True)
    except characters.CharacterError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rig if isinstance(rig, str) else json.dumps(rig, indent=1) + "\n")
    print(f"Compiled {rig['character']['id']} -> {out}")
    print(f"  root node: {rig['character']['root']} ({len(rig['nodes'])} nodes, {len(rig['chains'])} IK chains)")
    print(f"  attachments: {', '.join(sorted(rig['character']['attachments'])) or '(none)'}")
    print(f"  expressions: {', '.join(sorted(rig['character']['expressions'])) or '(none)'}")
    print(f"  source hash: {rig['character']['source_hash']}")
    return 0


def cmd_preview(args):
    try:
        result = characters.preview_character(
            args.character,
            args.out,
            frames=args.frames,
            render_video=not args.no_video,
        )
    except characters.CharacterError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


def cmd_info(args):
    rig = characters.compile_character(args.character, namespace=args.namespace, validate=True)
    meta = rig["character"]
    info = {
        "id": meta["id"],
        "name": meta["name"],
        "source_hash": meta["source_hash"],
        "root": meta["root"],
        "parts": meta["parts"],
        "attachments": {**meta["attachments"], **meta["part_attachments"]},
        "expressions": meta["expressions"],
        "constraints": meta["constraints"],
        "layer_order": meta["layer_order"],
    }
    print(json.dumps(info, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("validate", help="check artwork, pivots, layers, rig mapping and expressions")
    p.add_argument("character")
    p.add_argument("--json", action="store_true")
    p.add_argument("--fix", action="store_true", help="apply safe automatic fixes in place (or --out)")
    p.add_argument("--out")
    p.set_defaults(func=cmd_validate)
    p = sub.add_parser("repair", help="write safe automatic fixes to a new file")
    p.add_argument("character")
    p.add_argument("--out")
    p.set_defaults(func=cmd_repair)
    p = sub.add_parser("compile", help="write a standard rig JSON for motion.animate")
    p.add_argument("character")
    p.add_argument("--out", required=True)
    p.add_argument("--namespace")
    p.set_defaults(func=cmd_compile)
    p = sub.add_parser("preview", help="render a neutral pose and a motion test with the existing engine")
    p.add_argument("character")
    p.add_argument("--out", required=True)
    p.add_argument("--frames", type=int, default=48)
    p.add_argument("--no-video", action="store_true")
    p.set_defaults(func=cmd_preview)
    p = sub.add_parser("info", help="print resolved parts, attachments, expressions and constraints")
    p.add_argument("character")
    p.add_argument("--namespace")
    p.set_defaults(func=cmd_info)
    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
