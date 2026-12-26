#!/usr/bin/env python3
import importlib.util
from pathlib import Path

path = Path(__file__).parents[1] / "tools/extract_unet_game_server_evidence.py"
spec = importlib.util.spec_from_file_location("unet_evidence", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

sample = """Type: GameMessageServerStartGame
Method: System.Void Serialize(UnityEngine.Networking.NetworkWriter writer)
Disassembly:
  call 0x1234
ISIL:
  0 Call Write
Method: System.Void Deserialize(UnityEngine.Networking.NetworkReader reader)
Disassembly:
  ret
ISIL:
  0 Call Read
Method: System.Void Refurbish()
Disassembly:
  ret
ISIL:
  0 Return
"""
parsed = list(module.parse_methods(sample))
assert len(parsed) == 3, parsed
assert module.method_name(parsed[0][0]) == "Serialize"
assert module.is_relevant_method(parsed[0][0], "GameMessageServerStartGame")
assert module.is_relevant_method(parsed[2][0], "GameMessageServerStartGame")
assert module.is_relevant_method(
    "System.Void ProcessDueInboundMessages()", "UnityNetworkMessageHandler"
)
assert not module.is_relevant_method(
    "System.Void RenderCharacter()", "UnityNetworkMessageHandler"
)
print("UNet game-server evidence parser tests passed.")
