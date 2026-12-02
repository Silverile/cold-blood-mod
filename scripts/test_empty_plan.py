#!/usr/bin/env python3
"""Compile actual planner ctor/setup/update/finalize against a strict mock solver."""
from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[1]
source=(R/'tools/xray-16/src/xrGame/action_planner_inline.h').read_text()
a=source.index('#define TEMPLATE_SPECIALIZATION')
b=source.index('TEMPLATE_SPECIALIZATION\nIC typename CPlanner::COperator& CPlanner::action(')
body=source[a:b]+'\n#undef CPlanner\n#undef TEMPLATE_SPECIALIZATION\n'
prefix=(R/'tools/engine_tests/empty_plan_harness.cpp').read_text()
with tempfile.TemporaryDirectory(prefix='cb-empty-plan-') as tmp:
    cpp=Path(tmp)/'test.cpp';exe=Path(tmp)/'test'
    cpp.write_text(prefix.replace('// PRODUCTION_PLANNER_BODY',body))
    subprocess.run(['c++','-std=c++17','-O2','-I'+str(R/'tools/xray-16/src'),str(cpp),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
