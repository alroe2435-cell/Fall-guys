# Cpp2IL ISIL method index

This workflow scans the full Cpp2IL ISIL dump and creates searchable method-level indices, including native disassembly and ISIL instruction counts. It prioritizes the main game/client, player/physics and protocol assemblies, with a separate round-specific method index.

The output helps locate original method bodies for manual reconstruction when ILSpy's C# output contains Cpp2ILHelpers.NoteDecompilerIssue placeholders.


## Verified method index (2026-12-25)

The ISIL indexing workflow completed successfully: [run #51795980953](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51795980953), artifact [fall-guys-isil-method-index](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51795980953/artifacts/17852618298).

The index covers 11,157 ISIL text files and 98,492 method blocks. It found native x64 disassembly for 95,145 methods and ISIL representations for all 98,492, totaling 11,726,474 ISIL instruction rows. It identifies 12,039 gameplay method candidates and 250 round-specific method candidates.

Round-specific entries include BlockPartyTrigger.FixedUpdate, COMMON_FakeDoorRandomiser.CreateBreakableDoors/NetSerialise/NetDeserialise, COMMON_Hoop.PlayEnter/PlayExit/ShowTeamVFX/OnEnterSensor/OnExitSensor, EggGrabBotAI.FindEggToTarget/MoveToEgg/MoveToNest/DropEggInNest, TailTagBotAI.ThinkChasing/ThinkFleeing, and BlockPartyBotAI.TryJumpDiveOverJump/MoveRandomly. This is much stronger evidence than asset-name matching alone.
