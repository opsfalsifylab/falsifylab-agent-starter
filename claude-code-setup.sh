#!/usr/bin/env bash
# claude-code-setup — one-line install of FalsifyLab Alpha MCP for Claude Code.
#
# Usage:
#   bash claude-code-setup.sh                  # free tier (no key)
#   FL_API_KEY=fl_xxx bash claude-code-setup.sh  # Pro tier
set -euo pipefail

echo "[*] installing falsifylab-alpha-mcp from PyPI..."
pip install --upgrade falsifylab-alpha-mcp

if [ -z "${FL_API_KEY:-}" ]; then
    echo "[*] adding to Claude Code (free tier — auto-issues key on first call)"
    claude mcp add falsifylab-alpha -- python -m falsifylab_alpha_mcp
else
    echo "[*] adding to Claude Code (Pro key detected)"
    claude mcp add falsifylab-alpha \
        --env "FL_API_KEY=${FL_API_KEY}" \
        -- python -m falsifylab_alpha_mcp
fi

echo
echo "[+] done. restart Claude Code if it's running."
echo "[+] verify with: 'use macro_tape and show me SPX, VIX, BTC, ETH'"
