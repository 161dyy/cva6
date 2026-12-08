# PR #3686 verification record

PR RTL commit: `82e50a9f5f7af3846eba93878f6411239a4318fa` (same RTL tree as local tested commit `951c41ae7345ab238ba8e54a67b18313dda59829`)
Base: `upstream/main` at `58429edca5a3aefe9496ee814cdf8d6234dff618`
Toolchain: Verilator 5.052; GCC 12.4.0.

Temporary local testbench copied from the previous PR version. These files are not part of the RTL-only PR.

Command (from the CVA6 worktree):

```sh
PATH=/home/eda/riscv-cpu/cva6-issue-3673-evidence/bin:$PATH make -C verif/tb/unit trigger_match_ge_lt_test trigger_match_ge_lt_test_rv32 VERILATOR=/home/eda/riscv-cpu/contrib-worktrees/issue-2749-rtl/verilator-5.052/bin/verilator BUILD_ROOT=/home/eda/riscv-cpu/cva6-issue-3673-evidence/build-main
```

Result: exit code 0; RV64 PASS; RV32 PASS. Full stdout/stderr is in `unit-tests-main-rtl-only.log`.

The same testbench previously passed with the original PR branch using `make all` (five targets); full output is in `unit-tests-original-branch.log`. On current main, two older testbenches no longer compile because the `sdtrig_load_stall_o` port was removed; they are not claimed as current-main passes.
