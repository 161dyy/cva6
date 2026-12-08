## RTL change

In `core/trigger_module.sv`, reverse the operands for the two unsigned mcontrol6 comparisons in `std_match`:

```systemverilog
match = (comp_val >= tdata2_ref); // match=2
match = (comp_val <  tdata2_ref); // match=3
```

For example, with `tdata2=0x80001000`, `0x80000800` must fail ge and match lt; `0x80002000` must match ge and fail lt. The previous RTL produced the opposite results. The PR contains only these two RTL line changes.

## Local verification

The same directed load-address testbench was compiled against base `58429edca5a3` and PR commit `82e50a9f5f7a`, using Verilator 5.052 and GCC 12.4.0 (`-std=c++20`). The profile_perf32_axi/profile_perf64_axi test configurations explicitly enable the trigger features being tested.

| RTL | RV32 | RV64 |
| --- | --- | --- |
| Before fix | 9 failures / 19 checks (expected) | 9 failures / 19 checks (expected) |
| After fix | 19/19 pass | 19/19 pass |

The checks cover the issue's original six cases, equality, zero and maximum thresholds, the highest-bit boundary, and match=0 equality. Each log records the threshold, input, expected output, and actual output. The testbench and runner are kept on a separate evidence branch and are not included in this RTL-only PR.

- [Reproduction commands and environment](https://github.com/161dyy/cva6/blob/evidence/issue-3673-rtl/pr-3686-evidence/TESTING.md)
- [Before/after summary](https://github.com/161dyy/cva6/blob/evidence/issue-3673-rtl/pr-3686-evidence/before-after/summary-all.txt)
- [Before RV32](https://github.com/161dyy/cva6/blob/evidence/issue-3673-rtl/pr-3686-evidence/before-after/before-rv32.log), [before RV64](https://github.com/161dyy/cva6/blob/evidence/issue-3673-rtl/pr-3686-evidence/before-after/before-rv64.log)
- [After RV32](https://github.com/161dyy/cva6/blob/evidence/issue-3673-rtl/pr-3686-evidence/before-after/after-rv32.log), [after RV64](https://github.com/161dyy/cva6/blob/evidence/issue-3673-rtl/pr-3686-evidence/before-after/after-rv64.log)

The following image is rendered from the recorded simulation output (not a waveform or desktop screenshot):

![Before and after RTL simulation results](https://raw.githubusercontent.com/161dyy/cva6/evidence/issue-3673-rtl/pr-3686-evidence/before-after-output.png)

## CI status

The [Verible run](https://github.com/openhwfoundation/cva6/actions/runs/47979882621) fails before starting any jobs because the upstream workflow defines no event triggers. The [Bender run](https://github.com/openhwfoundation/cva6/actions/runs/47979884948) is awaiting maintainer approval. Neither is evidence of a failing RTL simulation. A separate `fix/ci-empty-verible-workflow` branch proposes archiving the empty workflow; it has not been merged upstream. These local results do not claim that official CI has passed.

The directed regression exercises the load-address path; the other call paths of the shared function have not been simulated separately.

Fixes #3673
