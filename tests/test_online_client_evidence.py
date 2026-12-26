#!/usr/bin/env python3
import importlib.util
from pathlib import Path

path = Path(__file__).parents[1] / "tools/extract_online_client_evidence.py"
spec = importlib.util.spec_from_file_location("online_evidence", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

sample = """Type: MatchmakingService
Method: System.Void ConnectToGateway(System.String uri)
Disassembly:
  call 0x1234
ISIL:
  0 Call Connect
Method: System.Boolean CancelMatchmaking()
Disassembly:
  ret
ISIL:
  0 Return true
Method: System.Void RenderCharacter()
Disassembly:
  ret
ISIL:
  0 Return
"""
parsed = list(module.parse_methods(sample))
assert len(parsed) == 3, parsed
assert module.method_name(parsed[0][0]) == "ConnectToGateway"
assert module.relevant_type("MatchmakingService")
assert module.relevant_type("FG_NetworkManager")
assert module.relevant_type("StoreRemoteService")
assert not module.relevant_type("MotorFunctionMovement")
assert module.relevant_method(parsed[0][0])
assert module.relevant_method(parsed[1][0])
assert not module.relevant_method(parsed[2][0])
print("Online client evidence parser tests passed.")
