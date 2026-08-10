#!/usr/bin/env bash
#
# Start the MCP Inspector against the already-running HTTP MCP server that
# ./start-mcp-server.sh serves on http://127.0.0.1:8000/mcp.
#
# Unlike `fastmcp dev`, this does NOT spawn a second copy of the server over
# stdio — it attaches to the live HTTP server, so both talk to the same process
# and the same state.
#
# Requires Node.js (for npx).
#
# Env overrides:
#   MCP_URL                  server endpoint      (default: http://127.0.0.1:8000/mcp)
#   MCP_TRANSPORT            inspector transport  (default: http)
#   INSPECTOR_VERSION        npm version/tag      (default: latest)
#   WAIT_SECONDS             wait for the server  (default: 30, 0 to skip)
#   UI_PORT                  Inspector web UI     (default: 6274)
#   MCP_INSPECTOR_API_TOKEN  UI token             (default: a fixed dev token)
#
# The first positional argument, if given, overrides MCP_URL. Remaining
# arguments are forwarded to the Inspector.

set -euo pipefail

MCP_URL=${MCP_URL:-http://127.0.0.1:8000/mcp}
MCP_TRANSPORT=${MCP_TRANSPORT:-http}
INSPECTOR_VERSION=${INSPECTOR_VERSION:-latest}
WAIT_SECONDS=${WAIT_SECONDS:-30}

# The UI sends this token on every API call. Left unset the Inspector invents a
# random one per run, so an already-open tab replays a stale token, gets 401s,
# and hangs on "connecting". Pinning it keeps one URL working across restarts.
MCP_INSPECTOR_API_TOKEN=${MCP_INSPECTOR_API_TOKEN:-oski-dev-inspector-token}
export MCP_INSPECTOR_API_TOKEN

# CLIENT_PORT is the Inspector's own name for the UI port.
UI_PORT=${UI_PORT:-${CLIENT_PORT:-6274}}
export CLIENT_PORT=$UI_PORT

# Auto-open no-ops under WSL, and explorer.exe drops the query string (and with
# it the token), so it opens a File Explorer window instead of a browser.
export MCP_AUTO_OPEN_ENABLED=false

# Allow `./start-mcp-inspector.sh http://host:port/mcp [extra args...]`
case "${1:-}" in
    http://* | https://*)
        MCP_URL=$1
        shift
        ;;
esac

if ! command -v npx >/dev/null 2>&1; then
    echo "error: npx not found — the MCP Inspector is a Node package." >&2
    echo "       Install Node.js 18+ and re-run this script." >&2
    exit 1
fi

# Probe with a real MCP `initialize` so a 200 means the endpoint actually speaks
# MCP. A bare GET would do as a liveness check but logs a confusing
# `406 Not Acceptable`, since streamable HTTP requires an Accept of both JSON
# and text/event-stream.
if [ "$WAIT_SECONDS" -gt 0 ] && command -v curl >/dev/null 2>&1; then
    echo "==> waiting for $MCP_URL (up to ${WAIT_SECONDS}s)"
    init_body='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"start-mcp-inspector","version":"0"}}}'
    waited=0
    ready=""
    while [ "$waited" -lt "$WAIT_SECONDS" ]; do
        status=$(curl -sS -o /dev/null -w '%{http_code}' -m 2 -X POST "$MCP_URL" \
            -H 'Content-Type: application/json' \
            -H 'Accept: application/json, text/event-stream' \
            -d "$init_body" 2>/dev/null || true)
        if [ "$status" = "200" ]; then
            ready=1
            break
        fi
        sleep 1
        waited=$((waited + 1))
    done
    if [ -z "$ready" ]; then
        echo "warning: no MCP response from $MCP_URL yet — starting the Inspector anyway." >&2
        echo "         Start the server with ./start-mcp-server.sh" >&2
    fi
fi

# The Inspector prints the UI URL itself, with the token already in it. Don't
# print a second copy here — one URL on screen is the one to click.
echo "==> MCP Inspector -> $MCP_URL (transport: $MCP_TRANSPORT)"
echo "==> Open the URL below. Keep the ?MCP_INSPECTOR_API_TOKEN= on it —"
echo "    a bare http://localhost:${UI_PORT} hangs on \"connecting\"."

# `--web` must precede the app options: the Inspector's top-level parser takes
# only the mode flag and forwards everything after it verbatim.
exec npx -y "@modelcontextprotocol/inspector@${INSPECTOR_VERSION}" \
    --web \
    --transport "$MCP_TRANSPORT" \
    --server-url "$MCP_URL" \
    "$@"
