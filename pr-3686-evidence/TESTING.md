# Re-run PR #3686 in the current environment

Run from any terminal:

```sh
cd /home/eda/riscv-cpu/cva6-issue-3673-evidence
./run-trigger-checks.sh all
```

The script reads the base RTL (`58429edca5a3`) and fixed RTL (`82e50a9f5f7a`)
from Git, creates separate build directories, and never edits the CPU worktree.
The fixed commit is the actual PR commit; its tree equals local `951c41ae7345`.
The current worktree supplies packages and the profile_perf32_axi/profile_perf64_axi
configurations. The temporary testbench enables mcontrol6 ge/lt matching explicitly.
This does not test the CV32A60X configuration, where triggers are disabled.

Verilator: `/home/eda/riscv-cpu/contrib-worktrees/issue-2749-rtl/verilator-5.052/bin/verilator`

Compiler: GCC 12.4.0, selected by the `bin/g++` symlink in this directory.
The runner passes `-CFLAGS -std=c++20`; the system GCC 8 is unsuitable for this test.

Expected final output:

```text
before-rv64: checks=19 failures=9 exit=1 EXPECTED
before-rv32: checks=19 failures=9 exit=1 EXPECTED
after-rv64: checks=19 failures=0 exit=0 EXPECTED
after-rv32: checks=19 failures=0 exit=0 EXPECTED
OVERALL: PASS (expected failures before; passes after)
```

The before runs intentionally fail; the wrapper succeeds only when the old RTL
fails and the corrected RTL passes all 19 checks on both widths.
This demonstrates that the test detects the operand-order bug. It does not prove
all trigger features correct. The checks directly exercise the load-address path.

To run only the corrected RTL:

```sh
./run-trigger-checks.sh after
```

Logs are in `before-after/`: `before-rv32.log`, `before-rv64.log`,
`after-rv32.log`, `after-rv64.log`, and matching `*-compile.log` files.
Each simulator log records every comparison's threshold, value, expected output,
and actual output. Results are summarized in `summary-all.txt` or `summary-after.txt`.
`before-after-output.png` is a rendered text image of the recorded results, not
a desktop screenshot or waveform capture.

## CI repair

Verible run 47979882621 fails workflow validation: no event triggers are defined.
Bender run 47979884948 is awaiting maintainer approval and has no jobs yet.
Cook smoke is configured for `master_candidate`, so it is not triggered by a PR
targeting `main`. Neither Bender nor the empty Verible workflow runs these tests.

The independent branch `161dyy:fix/ci-empty-verible-workflow` renames the entirely
commented-out workflow to `verible.yml.disabled`. Its contents are unchanged.
The repair must reach upstream main before the upstream configuration is fixed.
The integration cannot create a PR upstream (GitHub returns 403).
Create it using:

https://github.com/openhwfoundation/cva6/compare/main...161dyy:cva6:fix/ci-empty-verible-workflow?expand=1

Then request maintainer review/merge and approval for the Bender run. A completed
upstream green run cannot be claimed before those steps have occurred.
