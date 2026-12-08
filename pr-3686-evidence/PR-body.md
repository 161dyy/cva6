## Why

For an mcontrol6 trigger, `match=2` means the unsigned comparison value is greater than or equal to `tdata2`; `match=3` means it is less than `tdata2`. The operands were reversed in `std_match`, so both comparisons could match on the wrong side of the threshold.

## RTL change

This PR changes only `core/trigger_module.sv`:

```systemverilog
match = (comp_val >= tdata2_ref); // match=2
match = (comp_val <  tdata2_ref); // match=3
```

`std_match` is shared by the execute, load, and store address/data trigger paths. No testbench or workflow files are included in this PR, as requested in review.

## Verification

A local directed testbench (kept outside this PR) was run against the RTL-only change based on `main` at `58429edca5a3` with Verilator 5.052 and GCC 12.4.0. The RV64 and RV32 runs each passed 19 checks covering the original six cases, equality, zero and maximum thresholds, and the highest-bit boundary. Both runs exited with status 0; `git diff --check` also passed.

- [Test record and command](https://github.com/161dyy/cva6/blob/evidence/issue-3673-rtl/pr-3686-evidence/verification.md)
- [Full RV32/RV64 test log](https://github.com/161dyy/cva6/blob/evidence/issue-3673-rtl/pr-3686-evidence/unit-tests-main-rtl-only.log)
- [Earlier five-target unit-test log](https://github.com/161dyy/cva6/blob/evidence/issue-3673-rtl/pr-3686-evidence/unit-tests-original-branch.log)

Test output image (rendered from the successful log; paths shortened for display):

![RV64 and RV32 trigger test output](https://raw.githubusercontent.com/161dyy/cva6/evidence/issue-3673-rtl/pr-3686-evidence/terminal-output.png)

The directed testbench exercises the load-address path. The other five paths have not been simulated separately on this RTL-only branch.

Fixes #3673
