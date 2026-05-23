from __future__ import annotations

import sys

from .config import load_config
from .errors import ConfigError
from .server import create_mcp


def main() -> None:
    try:
        config = load_config()
    except ConfigError as exc:
        print(f"TestRail MCP configuration error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    create_mcp(config).run()


if __name__ == "__main__":
    main()
