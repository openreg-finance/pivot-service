"""Write the QueryService OpenAPI document to ``openapi.json``.

Usage (from the repo root)::

    python scripts/export_openapi.py            # writes ./openapi.json
    python scripts/export_openapi.py -o out.json

CI regenerates the file and fails if ``git diff --exit-code openapi.json``
reports a change, so commit the regenerated file with any API change.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=REPO_ROOT / "openapi.json",
        help="Output path (default: openapi.json at the repo root)",
    )
    args = parser.parse_args()

    # Generate from default settings so the output does not depend on the caller's env.
    for key in list(os.environ):
        if key.startswith("QUERYSERVICE_"):
            del os.environ[key]
    sys.path.insert(0, str(REPO_ROOT))

    from server.main import app

    spec = app.openapi()
    args.output.write_text(json.dumps(spec, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
