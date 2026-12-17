#!/usr/bin/env bash
# Local check before opening a pull request. Needs Python 3 and Pillow.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export PYTHONDONTWRITEBYTECODE=1

for f in SKILL.md README.md LICENSE SECURITY.md CONTRIBUTING.md CHANGELOG.md; do
  test -s "$f" || { echo "FAIL: missing $f" >&2; exit 1; }
done
head -1 SKILL.md | grep -qx -- '---' || { echo "FAIL: SKILL.md needs frontmatter" >&2; exit 1; }
python3 -c 'import PIL' 2>/dev/null || { echo "FAIL: pip install pillow" >&2; exit 1; }
python3 -m unittest discover tests

if command -v agent-qc >/dev/null 2>&1; then agent-qc ready; else echo "NOTE: agent-qc not installed, skipped"; fi
echo "PASS"
