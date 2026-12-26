#!/usr/bin/env python3
import importlib.util
from pathlib import Path

path = Path(__file__).parents[1] / "tools/extract_unet_game_server_evidence.py"
spec = importlib.util.spec_from_file_location("unet_evidence", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

sample_methods = """Type: GameMessageServerStartGame
Method: System.Void .ctor()
Disassembly:
  ret
ISIL:
  0 CallVoid GameMessageBase..ctor, this @ rcx (FG.Common.GameMessageServerStartGame), 15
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
"""
parsed = list(module.parse_methods(sample_methods))
assert len(parsed) == 3, parsed
assert module.method_name(parsed[1][0]) == "Serialize"
assert module.extract_message_ids(parsed) == [15]
assert module.is_relevant_method(parsed[1][0], "GameMessageServerStartGame")
assert module.is_relevant_method(
    "System.Void ProcessDueInboundMessages()", "UnityNetworkMessageHandler"
)
assert module.is_relevant_method(
    "System.Void NetSerialise(UnityEngine.Networking.NetworkWriter writer)", "NetworkAwareSerialisation"
)
assert not module.is_relevant_method(
    "System.Void RenderCharacter()", "UnityNetworkMessageHandler"
)

enum_sample = """public enum EnumGameMessageType // TypeDefIndex: 1
{
    public int value__;
    public const EnumGameMessageType GMT_CLIENT_SET_READY = 2;
    public const EnumGameMessageType GMT_SERVER_START_GAME = 15;
    public const EnumGameMessageType GMT_NUM_TYPES = 33;
}
"""
enum_rows = module.parse_message_enum(enum_sample)
assert enum_rows == [
    {"id": 2, "enum_name": "GMT_CLIENT_SET_READY"},
    {"id": 15, "enum_name": "GMT_SERVER_START_GAME"},
    {"id": 33, "enum_name": "GMT_NUM_TYPES"},
], enum_rows

field_sample = """// Namespace: FG.Common
public class GameMessageClientSetReady : GameMessageBase
{
    // Fields
    public FG_NetworkID playerNetworkID; // 0x18
    public PlayerReadinessState readinessState; // 0x20

    // Methods
    public void .ctor() { }
}
"""
fields = module.parse_class_fields(field_sample, "GameMessageClientSetReady")
assert [x["name"] for x in fields] == ["playerNetworkID", "readinessState"], fields
assert fields[0]["offset"] == "0x18"
print("UNet game-server evidence parser tests passed.")
