# Game-client IL2CPP metadata index

The verified IL2CPP dump contains assembly-level metadata for the original Windows build. This analyzer separates the game-client assemblies from Unity/.NET framework assemblies and builds focused type/method maps.

Priority assemblies include:
- MT.FGClient.dll
- Assembly-CSharp.dll
- Assembly-CSharp-firstpass.dll
- FallGuys.Player.Protocol.Client.dll
- FallGuys.Gateway.Protocol.Client.dll
- FallGuys.GeneratedProtocol.dll

Outputs:
- assembly-type-inventory.csv
- assembly-method-rva-index.csv
- game-client-type-index.csv
- game-client-method-rva-index.csv
- game-client-index-summary.json
- GAME-CLIENT-IL2CPP-INDEX.md

The type/method inventory is metadata evidence. Native RVAs point into GameAssembly.dll and can guide a later disassembly or Cpp2IL analysis; they are not original C# bodies.
