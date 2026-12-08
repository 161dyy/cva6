#!/usr/bin/env python3
"""Before/after simulation; each run preserves compiler and simulator output."""
import os
from pathlib import Path
import subprocess
import sys

TASK = Path(__file__).resolve().parent
ROOT = Path(os.environ['CVA6_ROOT'])
VERILATOR = os.environ['VERILATOR']
BASE = '58429edca5a3aefe9496ee814cdf8d6234dff618'
FIX = '82e50a9f5f7af3846eba93878f6411239a4318fa'
mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
if mode not in ('before', 'after', 'all'):
    sys.exit('Usage: run-trigger-checks.sh [before|after|all]')
out = TASK / 'before-after'
out.mkdir(exist_ok=True)
tb = (TASK / 'trigger_match_ge_lt_test.sv').read_text()
tb = tb.replace('    if (actual !== expected) begin',
    '    $display("CHECK XLEN=%0d kind=%0d threshold=%h value=%h expected=%b actual=%b", '
    'XLEN, tdata1_i[8:7], tdata2_i, address, expected, actual);\n'
    '    if (actual !== expected) begin')
(out / 'trigger_match_ge_lt_test.sv').write_text(tb)
summary = ['Base: ' + BASE, 'PR: ' + FIX]
ok = True
for label, ref in [('before', BASE), ('after', FIX)]:
    if mode != 'all' and mode != label:
        continue
    rtl = out / (label + '_trigger_module.sv')
    rtl.write_bytes(subprocess.check_output(['git', '-C', str(ROOT), 'show', ref + ':core/trigger_module.sv']))
    for width in (64, 32):
        name = '{}-rv{}'.format(label, width)
        build = out / ('build-' + name)
        sources = [ROOT / p for p in [
            'vendor/pulp-platform/common_cells/src/cf_math_pkg.sv',
            'vendor/pulp-platform/obi/src/obi_pkg.sv', 'core/include/config_pkg.sv',
            'config/target/profile_perf{}_axi/rtl_cfg_pkg.sv'.format(width),
            'core/include/build_config_pkg.sv', 'core/include/riscv_pkg.sv',
            'core/include/ariane_pkg.sv', 'core/include/triggers_pkg.sv']]
        cmd = [VERILATOR, '--binary', '--assert', '--timing', '-j', '2', '-Wno-fatal',
               '-Wno-WIDTHTRUNC', '-Wno-WIDTHEXPAND', '-Wno-MULTIDRIVEN', '-Wno-PINMISSING',
               '-I' + str(ROOT / 'core/include'), '-CFLAGS', '-std=c++20',
               '--top-module', 'trigger_match_ge_lt_test', '--Mdir', str(build)]
        cmd += [str(s) for s in sources] + [str(rtl), str(out / 'trigger_match_ge_lt_test.sv')]
        print('Building ' + name, flush=True)
        with (out / (name + '-compile.log')).open('w') as log:
            subprocess.check_call(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=str(ROOT))
        run = subprocess.run([str(build / 'Vtrigger_match_ge_lt_test')], stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, universal_newlines=True)
        (out / (name + '.log')).write_text(run.stdout)
        failures = sum(line.startswith('FAIL:') for line in run.stdout.splitlines())
        checks = sum(line.startswith('CHECK ') for line in run.stdout.splitlines())
        expected = checks == 19 and ((label == 'before' and run.returncode != 0 and failures > 0)
                   or (label == 'after' and run.returncode == 0 and failures == 0))
        ok = ok and expected
        line = '{}: checks={} failures={} exit={} {}'.format(name, checks, failures,
            run.returncode, 'EXPECTED' if expected else 'UNEXPECTED')
        print(line, flush=True)
        summary.append(line)
summary.append('OVERALL: ' + ('PASS (expected failures before; passes after)' if ok else 'FAIL'))
(out / ('summary-' + mode + '.txt')).write_text('\n'.join(summary) + '\n')
print(summary[-1])
sys.exit(0 if ok else 1)
