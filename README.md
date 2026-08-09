# VersionSync

Shows and bumps `versionCode` / `versionName` across an Android project's Gradle modules.
Dry-run by default; only writes with `--apply`. Safely ignores computed versions
(`versionProps[...]`, `"${…}"`) — it only touches literal values. Stdlib only.

```bash
python3 version_sync.py [PROJECT_DIR]        # show current versions
python3 version_sync.py --bump-code          # +1 versionCode (dry-run)
python3 version_sync.py --set-name 1.4.0     # set versionName (dry-run)
python3 version_sync.py --bump-code --set-name 1.4.0 --apply
```
