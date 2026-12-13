#!/usr/bin/env bash
set -euo pipefail

# Antigravity M3 Installer (Google Antigravity Native Plugin)
# Wraps everything in main() to prevent partial execution on network failure.

usage() {
    cat <<'EOF'
Antigravity M3 - Google Antigravity Plugin Installer

Usage:
  bash install.sh [options]

Options:
  --link        Symlink the local plugin checkout instead of copying files
  -h, --help    Show this help

Environment:
  AGY_M3_TAG    Git tag or branch for remote install (default: v2.0.0)
EOF
}

main() {
    LINK=0
    while (($#)); do
        case "$1" in
            --link) LINK=1; shift ;;
            -h|--help) usage; exit 0 ;;
            *) echo "error: unknown option: $1" >&2; usage >&2; exit 2 ;;
        esac
    done

    PLUGIN_DIR="${HOME}/.gemini/config/plugins/antigravity-m3"
    REPO_URL="https://github.com/webdotpulse/material-design-3-ui-skill"
    # Pinned to the release tag matching plugin.json (verified by tests/validate_plugin.py).
    # Override for branch installs: AGY_M3_TAG=main bash install.sh
    REPO_TAG="${AGY_M3_TAG:-v2.0.0}"

    echo "============================================"
    echo "|   Antigravity M3 - Installer             |"
    echo "|   Google Antigravity Native Plugin       |"
    echo "============================================"
    echo ""

    SCRIPT_SOURCE=""
    if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then
        CANDIDATE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
        if [ -f "${CANDIDATE_ROOT}/plugin.json" ] && [ -d "${CANDIDATE_ROOT}/skills/m3" ] && [ -z "${AGY_M3_TAG:-}" ]; then
            SCRIPT_SOURCE="${CANDIDATE_ROOT}"
        fi
    fi

    TEMP_DIR=""
    cleanup() {
        if [ -n "${TEMP_DIR}" ] && [ -d "${TEMP_DIR}" ]; then
            rm -rf -- "${TEMP_DIR}"
        fi
    }
    trap cleanup EXIT

    if [ -n "${SCRIPT_SOURCE}" ]; then
        SOURCE_ROOT="${SCRIPT_SOURCE}"
        echo "-> Installing from local checkout: ${SOURCE_ROOT}"
    else
        if [ "${LINK}" -eq 1 ]; then
            echo "error: --link requires running from a local plugin checkout." >&2
            exit 2
        fi
        command -v git >/dev/null 2>&1 || { echo "x Git is required for remote installation." >&2; exit 1; }
        TEMP_DIR="$(mktemp -d)"
        SOURCE_ROOT="${TEMP_DIR}/antigravity-m3"
        echo "-> Downloading Antigravity M3 (${REPO_TAG})..."
        git clone --depth 1 --branch "${REPO_TAG}" "${REPO_URL}" "${SOURCE_ROOT}" 2>/dev/null
    fi

    mkdir -p "$(dirname -- "${PLUGIN_DIR}")"

    if [ "${LINK}" -eq 1 ]; then
        rm -rf -- "${PLUGIN_DIR}"
        ln -s "${SOURCE_ROOT}" "${PLUGIN_DIR}"
        echo "-> Linked plugin checkout: ${PLUGIN_DIR} -> ${SOURCE_ROOT}"
    else
        if [ -L "${PLUGIN_DIR}" ]; then
            rm -f -- "${PLUGIN_DIR}"
        fi
        mkdir -p "${PLUGIN_DIR}"

        echo "-> Installing plugin manifest, assets, rules, skills, subagents, and scripts..."
        cp "${SOURCE_ROOT}/plugin.json" "${PLUGIN_DIR}/plugin.json"
        cp "${SOURCE_ROOT}/README.md" "${PLUGIN_DIR}/README.md" 2>/dev/null || true
        cp "${SOURCE_ROOT}/LICENSE" "${PLUGIN_DIR}/LICENSE" 2>/dev/null || true

        for subdir in assets rules skills agents scripts; do
            if [ -d "${SOURCE_ROOT}/${subdir}" ]; then
                rm -rf -- "${PLUGIN_DIR:?}/${subdir}"
                mkdir -p "${PLUGIN_DIR}/${subdir}"
                cp -r "${SOURCE_ROOT}/${subdir}/"* "${PLUGIN_DIR}/${subdir}/"
            fi
        done

        rm -rf -- "${PLUGIN_DIR}/scripts/__pycache__"
        chmod +x "${PLUGIN_DIR}/scripts/agy-m3" 2>/dev/null || true
        chmod +x "${PLUGIN_DIR}/scripts/"*.py 2>/dev/null || true
    fi

    if [ -x "${PLUGIN_DIR}/scripts/agy-m3" ] && (command -v python3 >/dev/null 2>&1 || command -v python >/dev/null 2>&1); then
        echo "-> Verifying zero-dependency Python runtime (agy-m3 doctor)..."
        "${PLUGIN_DIR}/scripts/agy-m3" doctor
    fi

    if command -v agy >/dev/null 2>&1; then
        echo "-> Validating installed plugin with agy CLI..."
        agy plugin validate "${PLUGIN_DIR}"
    fi

    echo ""
    echo "+ Antigravity M3 installed successfully!"
    echo "  Plugin path: ${PLUGIN_DIR}"
    echo "  Manage in Antigravity: customization://antigravity-m3"
    echo ""
    echo "Usage in Google Antigravity:"
    echo "  /m3"
    echo "  /m3 design"
    echo "  /m3 audit"
    echo "  /m3 tokens"
    echo "  /m3 adaptive"
    echo "  /m3 handoff"
    echo "  /m3 migrate"
    echo ""
    echo "To uninstall: bash uninstall.sh (or manage at customization://antigravity-m3)"
}

main "$@"
