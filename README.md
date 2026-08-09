<h1 align="center">VersionSync</h1>

<p align="center">Shows and bumps versionCode / versionName across an Android project's Gradle modules</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/platform-macOS-000000?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/version-1.0-6f42c1" alt="Version 1.0">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
</p>

Shows and bumps versionCode / versionName across an Android project's Gradle modules. Dry-run by default — nothing is written unless you pass --apply. Stdlib only.

## Screenshot

<!-- Add a screenshot at docs/screenshot.png, then uncomment:
<p align="center"><img src="docs/screenshot.png" alt="VersionSync screenshot" width="640"></p>
-->
_Screenshot coming soon._

## Installation

Clone the private repository, then run the documented commands from its root. Install any dependencies listed under Requirements.

```bash
git clone https://github.com/SUDARSHANCHAUDHARI/VersionSync.git
cd VersionSync
```

## Usage

```bash
python3 version_sync.py [PROJECT_DIR]          # show current versions (default cwd)
python3 version_sync.py --bump-code            # +1 to versionCode (dry-run)
python3 version_sync.py --set-name 1.4.0       # set versionName (dry-run)
python3 version_sync.py --bump-code --set-name 1.4.0 --apply
```

## Requirements

- Python 3 (standard library only — no dependencies)

## Tools catalog

Part of the private [SudarshanTechLabs Tools Catalog](https://github.com/SUDARSHANCHAUDHARI/ToolsCatalog), which tracks related utilities and portfolio readiness.

## About

**VersionSync** v1.0 — part of the SudarshanTechLabs Tools collection.

Author: Sudarshan Chaudhari · Company: SudarshanTechLabs  
© 2026 SudarshanTechLabs. All rights reserved.  
[sunny.sudarshan@gmail.com](mailto:sunny.sudarshan@gmail.com)

Licensed under the [MIT License](LICENSE).
