#!/usr/bin/env bash
# Run the same directed checks against the base and PR RTL, without editing either.
set -euo pipefail
TASK_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
export CVA6_ROOT=${CVA6_ROOT:-/home/eda/riscv-cpu/cva6-issue-3673-candidate}
export VERILATOR=${VERILATOR:-/home/eda/riscv-cpu/contrib-worktrees/issue-2749-rtl/verilator-5.052/bin/verilator}
export PATH="$TASK_DIR/bin:$PATH"
python3 "$TASK_DIR/run_trigger_checks.py" "${1:-all}"
