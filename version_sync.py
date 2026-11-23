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
# what --set-name may write: starts with a digit (so RE_NAME finds it next run),
# no quote, $, backslash, whitespace or newline that would break the build file.
RE_VALID_NAME = re.compile(r'\d[0-9A-Za-z.+\-_]{0,63}')


def find_gradle(root: Path) -> list:
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in PRUNE]
        for fn in filenames:
            fp = Path(dirpath) / fn
            # a symlinked build file could point outside the project; never write through it
            if fn in ("build.gradle", "build.gradle.kts") and not fp.is_symlink() and fp.is_file():
                out.append(fp)
    return sorted(out)


def read_text(fp: Path):
    """Return the text, or None if the file is not valid UTF-8 / unreadable.
    Bytes are decoded strictly and CRLF is kept, so writing back changes nothing else."""
    try:
        text = fp.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    return text


def write_atomic(fp: Path, text: str):
    """Write next to the target, keep its mode, then rename over it in one step."""
    tmp = fp.with_name(f".{fp.name}.versionsync.tmp")
    try:
        with open(tmp, "wb") as f:
            f.write(text.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, fp.stat().st_mode & 0o7777)
        os.replace(tmp, fp)
    finally:
        if tmp.exists():
            tmp.unlink()


def main():
    if sys.argv[1:2] == ["--about"]:
        print("\n  VersionSync v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
              "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")
        return
    ap = argparse.ArgumentParser(description="VersionSync — show/bump Android versions")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--bump-code", action="store_true", help="increment versionCode by 1")
    ap.add_argument("--set-name", metavar="X.Y.Z", help="set versionName")
    ap.add_argument("--apply", action="store_true", help="write changes (default: dry-run)")
    a = ap.parse_args()
    if a.set_name is not None and not RE_VALID_NAME.fullmatch(a.set_name):
        ap.error(f"--set-name {a.set_name!r}: must start with a digit and use only "
                 "letters, digits and . + - _ (e.g. 1.4.0, 2.0.0-beta1)")
    root = Path(a.root).resolve()

    texts = {}
    for f in find_gradle(root):
        t = read_text(f)
        if t is None:
            print(f"  {R}skipped {f.relative_to(root)}: unreadable or not UTF-8{W}")
        elif RE_CODE.search(t) or RE_NAME.search(t):
            texts[f] = t
    files = list(texts)
    if not files:
        print(f"\n  {Y}No Gradle files with versionCode/versionName under {root.name}.{W}\n")
        sys.exit(1)

    mutate = a.bump_code or a.set_name
    mode = f"{G}APPLY{W}" if (mutate and a.apply) else (f"{Y}DRY-RUN{W}" if mutate else "show")
    print(f"\n{B}  VersionSync — {root.name}  [{mode}]{W}\n")

    changed = 0
    for fp in files:
        text = texts[fp]
        cm = RE_CODE.search(text)
        nm = RE_NAME.search(text)
        cur_code = cm.group(2) if cm else "—"
        cur_name = nm.group(2) if nm else "—"
        rel = fp.relative_to(root)
        extra = max(len(RE_CODE.findall(text)), len(RE_NAME.findall(text))) - 1
        if extra > 0:
            print(f"  {Y}{rel}: {extra} more versionCode/versionName (flavours?) not shown or changed{W}")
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
                write_atomic(fp, new_text)
        elif not mutate:
            print(f"  {rel}   {DIM}code={cur_code} name={cur_name}{W}")

    if mutate:
        print(f"\n  {changed} file(s) {'updated' if a.apply else 'would change'}"
              + ("" if a.apply else f"  {DIM}(pass --apply to write){W}"))
    print()


if __name__ == "__main__":
    main()
