#!/usr/bin/env bash
#
# Start the MCP server exactly the way the "MCP server (http :8000)" config in
# .vscode/launch.json does (minus the debugpy attach):
#
#   python -m fastmcp.cli run src/main.py:server \
#       --transport http --port 8000 --log-level DEBUG
#
# Runs from the repo root, using the project's .venv when present and falling
# back to `uv run` otherwise. Works on Linux and macOS.
#
# Env overrides:
#   HOST       bind address        (default: fastmcp's own default, 127.0.0.1)
#   PORT       port to bind        (default: 8000)
#   LOG_LEVEL  fastmcp log level   (default: DEBUG)
#
# Any extra arguments are forwarded to `fastmcp run`.

set -euo pipefail

# Find the repo root by walking up from this script until pyproject.toml turns
# up, so the script keeps working wherever in the tree it is moved to.
REPO_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
while [ ! -f "$REPO_ROOT/pyproject.toml" ] && [ "$REPO_ROOT" != "/" ]; do
    REPO_ROOT=$(dirname -- "$REPO_ROOT")
done
if [ ! -f "$REPO_ROOT/pyproject.toml" ]; then
    echo "error: could not locate the project root (no pyproject.toml above $0)." >&2
    exit 1
fi
cd "$REPO_ROOT"

SERVER_SPEC=${SERVER_SPEC:-src/main.py:server}
PORT=${PORT:-8000}
LOG_LEVEL=${LOG_LEVEL:-DEBUG}

args=(run "$SERVER_SPEC" --transport http --port "$PORT" --log-level "$LOG_LEVEL")
if [ -n "${HOST:-}" ]; then
    args+=(--host "$HOST")
fi

# Pick a runner: the project venv first (that is what VS Code attaches to),
# then uv, which will create/sync the venv on demand.
if [ -x ".venv/bin/python" ]; then
    runner=(".venv/bin/python" -m fastmcp.cli)
elif command -v uv >/dev/null 2>&1; then
    runner=(uv run python -m fastmcp.cli)
else
    echo "error: no .venv/bin/python and no uv on PATH." >&2
    echo "       Install uv (https://docs.astral.sh/uv/) or create the venv first." >&2
    exit 1
fi

# Fail fast with a clear message instead of a stack trace when the port is taken.
if command -v lsof >/dev/null 2>&1 && lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "error: port $PORT is already in use — is the server already running?" >&2
    echo "       Set PORT=<other> to use a different port." >&2
    exit 1
fi

echo "==> ${runner[*]} ${args[*]}"
echo "==> MCP endpoint: http://${HOST:-127.0.0.1}:${PORT}/mcp"
exec "${runner[@]}" "${args[@]}" "$@"
