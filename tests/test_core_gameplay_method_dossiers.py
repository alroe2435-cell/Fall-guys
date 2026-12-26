#!/usr/bin/env python3
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('dossiers',Path(__file__).parents[1]/'tools/extract_core_gameplay_method_dossiers.py')
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
sample='''Type: Sample
Method: System.Void Begin(System.Int32 prevState)
Disassembly:
  mov eax, 1
  ret
ISIL:
  0 Move x, 1
  1 Return
Method: System.Boolean CanJump()
Disassembly:
  xor eax, eax
  ret
ISIL:
  0 Return 0
'''
parsed=list(mod.parse_methods(sample))
assert len(parsed)==2,parsed
assert parsed[0][0]=='System.Void Begin(System.Int32 prevState)'
assert 'mov eax, 1' in parsed[0][1]
assert '0 Return 0' in parsed[1][1]
print('Core gameplay method dossier parser tests passed.')
