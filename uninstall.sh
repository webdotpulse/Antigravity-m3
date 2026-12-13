#!/usr/bin/env bash
# Antigravity M3 uninstaller (Unix / macOS / Linux)
# Removes the installed Google Antigravity plugin bundle (~/.gemini/config/plugins/antigravity-m3).
set -euo pipefail

PLUGIN_DIR="${HOME}/.gemini/config/plugins/antigravity-m3"

main() {
    echo "-> Uninstalling Antigravity M3..."

    if [ ! -e "${PLUGIN_DIR}" ] && [ ! -L "${PLUGIN_DIR}" ]; then
        echo "  Nothing to remove. Antigravity M3 is not installed at ${PLUGIN_DIR}."
        return 0
    fi

    rm -rf -- "${PLUGIN_DIR}"
    echo "  Removed: ${PLUGIN_DIR}"
    echo "+ Antigravity M3 uninstalled."
}

main "$@"
