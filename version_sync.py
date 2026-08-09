#!/usr/bin/env python3
"""
version_sync.py — VersionSync (SudarshanTechLabs)

Shows and bumps versionCode / versionName across an Android project's Gradle modules.
Dry-run by default — nothing is written unless you pass --apply. Stdlib only.

Usage:
  python3 version_sync.py [PROJECT_DIR]          # show current versions (default cwd)
  python3 version_sync.py --bump-code            # +1 to versionCode (dry-run)
  python3 version_sync.py --set-name 1.4.0       # set versionName (dry-run)
  python3 version_sync.py --bump-code --set-name 1.4.0 --apply
"""
import os
import re
import sys
import argparse
from pathlib import Path

W, B, DIM, G, Y, R, CY = "\033[0m", "\033[1m", "\033[90m", "\033[32m", "\033[33m", "\033[31m", "\033[36m"
PRUNE = {"build", ".gradle", "node_modules", ".git", "DerivedData", ".idea"}
# literal only — a leading digit and no interpolation ($) so computed versions
# (versionName = versionProps["…"], "${…}") are left untouched.
RE_CODE = re.compile(r'(versionCode\s*=?\s*)(\d+)\b')
RE_NAME = re.compile(r'(versionName\s*=?\s*")(\d[^"$]*)(")')


def find_gradle(root: Path) -> list:
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in PRUNE]
        for fn in filenames:
            if fn in ("build.gradle", "build.gradle.kts"):
                out.append(Path(dirpath) / fn)
    return sorted(out)


def main():
    if "--about" in sys.argv:
        print("\n  VersionSync v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
              "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")
        return
    ap = argparse.ArgumentParser(description="VersionSync — show/bump Android versions")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--bump-code", action="store_true", help="increment versionCode by 1")
    ap.add_argument("--set-name", metavar="X.Y.Z", help="set versionName")
    ap.add_argument("--apply", action="store_true", help="write changes (default: dry-run)")
    a = ap.parse_args()
    root = Path(a.root).resolve()

    files = [f for f in find_gradle(root) if RE_CODE.search(f.read_text(errors="ignore"))
             or RE_NAME.search(f.read_text(errors="ignore"))]
    if not files:
        print(f"\n  {Y}No Gradle files with versionCode/versionName under {root.name}.{W}\n")
        sys.exit(1)

    mutate = a.bump_code or a.set_name
    mode = f"{G}APPLY{W}" if (mutate and a.apply) else (f"{Y}DRY-RUN{W}" if mutate else "show")
    print(f"\n{B}  VersionSync — {root.name}  [{mode}]{W}\n")

    changed = 0
    for fp in files:
        text = fp.read_text(errors="ignore")
        cm = RE_CODE.search(text)
        nm = RE_NAME.search(text)
        cur_code = cm.group(2) if cm else "—"
        cur_name = nm.group(2) if nm else "—"
        rel = fp.relative_to(root)
        new_text = text
        new_code, new_name = cur_code, cur_name
        if a.bump_code and cm:
            new_code = str(int(cm.group(2)) + 1)
            new_text = RE_CODE.sub(lambda m: m.group(1) + new_code, new_text, count=1)
        if a.set_name and nm:
            new_name = a.set_name
            new_text = RE_NAME.sub(lambda m: m.group(1) + new_name + m.group(3), new_text, count=1)

        if mutate and new_text != text:
            changed += 1
            print(f"  {CY}{rel}{W}")
            if new_code != cur_code:
                print(f"    versionCode {cur_code} → {G}{new_code}{W}")
            if new_name != cur_name:
                print(f"    versionName {cur_name} → {G}{new_name}{W}")
            if a.apply:
                fp.write_text(new_text, encoding="utf-8")
        elif not mutate:
            print(f"  {rel}   {DIM}code={cur_code} name={cur_name}{W}")

    if mutate:
        print(f"\n  {changed} file(s) {'updated' if a.apply else 'would change'}"
              + ("" if a.apply else f"  {DIM}(pass --apply to write){W}"))
    print()


if __name__ == "__main__":
    main()
