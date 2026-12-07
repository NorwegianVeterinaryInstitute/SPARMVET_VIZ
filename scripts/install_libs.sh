#!/usr/bin/env bash
# Install every SPARMVET_VIZ local library (each libs/*/ with a pyproject.toml) into a venv
# as an editable install. Run once after cloning or after adding a new lib.
# Uses `uv`, because a venv made with `uv venv` has no pip.
#
# Usage:
#   ./scripts/install_libs.sh              # uses .venv
#   VENV=.my_venv ./scripts/install_libs.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="${VENV:-${REPO_ROOT}/.venv}"
PYTHON="${VENV}/bin/python"

if ! command -v uv >/dev/null 2>&1; then
    echo "ERROR: uv is not installed. Install uv first: https://docs.astral.sh/uv/"
    exit 1
fi

if [[ ! -x "${PYTHON}" ]]; then
    echo "ERROR: no Python found at ${PYTHON}"
    echo "Create the venv first: uv venv .venv --python 3.14"
    exit 1
fi

echo "Installing SPARMVET_VIZ libs into ${VENV}"
echo

# utils first: the other libs declare it as a dependency.
libs=(utils)
for d in "${REPO_ROOT}"/libs/*/; do
    name="$(basename "${d}")"
    [[ "${name}" == "utils" ]] && continue
    [[ -f "${d}pyproject.toml" ]] && libs+=("${name}")
done

for lib in "${libs[@]}"; do
    echo "  INSTALL  ${lib}"
    uv pip install --python "${PYTHON}" -e "${REPO_ROOT}/libs/${lib}" --quiet
done

echo
echo "All libs installed. Verify with:"
echo "  uv pip list --python ${PYTHON}"
