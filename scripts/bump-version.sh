#!/usr/bin/env bash
set -euo pipefail
version="${1:?usage: bump-version.sh <version> e.g. 0.1.0-beta.2 or 0.1.0}"
if ! [[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+(-(beta|rc)\.[0-9]+)?$ ]]; then
  echo "invalid version: $version" >&2
  exit 1
fi
pep440="$version"
pep440="${pep440/-beta./b}"
pep440="${pep440/-rc./rc}"
python3 - "$version" "$pep440" <<'PYEOF'
import re
import sys
from pathlib import Path

version, pep440 = sys.argv[1], sys.argv[2]
pyproject = Path("pyproject.toml")
pyproject.write_text(re.sub(r'^version = ".*"$', f'version = "{pep440}"', pyproject.read_text(), count=1, flags=re.M))
init = Path("src/inno/__init__.py")
init.write_text(re.sub(r'^__version__ = ".*"$', f'__version__ = "{version}"', init.read_text(), count=1, flags=re.M))
print(f"version set to {version} (PEP 440 {pep440})")
PYEOF
