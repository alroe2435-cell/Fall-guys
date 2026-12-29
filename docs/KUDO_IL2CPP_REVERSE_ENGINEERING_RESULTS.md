# Kudo IL2CPP reverse-engineering results

Date: 2026-12-29  
Scope: evidence extracted from the uploaded Kudo Unity Android archive. This is a Kudo build reference, not proof of exact parity with the original Fall Guys Windows client.

## Toolchain and verified outputs

1. **Il2CppDumper 6.7.46**
   - Parsed metadata version 31 and ARM64 IL2CPP binary.
   - Reported a protected-file warning, then selected an alternate IL2CPP version and completed dumping.
   - Generated `dump.cs`, `il2cpp.h`, `script.json`, string-literal metadata and the `DummyDll` directory.
   - Its process later exited with a .NET console `ReadKey` exception because standard input was redirected. The generated dump files were present and usable; the nonzero exit was after the successful dump stage, not evidence that dumping failed.
   - Workflow now validates `dump.cs` and `DummyDll` instead of treating that console shutdown code as a failed extraction.

2. **Cpp2IL**
   - Pinned revision completed successfully against the ARM64 Android payload.
   - Produced 108 output files, approximately 27.7 MB.
   - Raw generated assemblies are not published in the public artifact.

3. **ILSpy / ilspycmd**
   - Used only on the recovered Cpp2IL managed assemblies.
   - Produced sanitized method summaries for 39/39 selected types and 928 methods.
   - No raw decompiled source or method-body text was published. String literals and credential-like values were redacted before analysis.

## Confirmed Kudo class and field evidence

These are names and declared field types extracted from Kudo's IL2CPP metadata. They identify which systems Kudo implements; they are not automatically original Fall Guys constants.

### See Saw

- Methods include `Gather`, `PlankUnder`, `Flatten`, `SurfaceY`, `OnPlank`, `PlankAhead`, `DownPlus`, `DownPlusRate`, `FixedUpdate`, `LogParams`, and `Reset`.
- Fields include `BeanMass`, `Stiffer`, `FirstSetStiffer`, `_springWas`, `Planks`, `_feet`, and `_botFeet`.
- Method summaries show use of `Physics.gravity`, `AddForceAtPosition`, `Raycast`, player feet, bot feet, plank transforms, and plank rigidbodies.
- Candidate decoded IEEE-754 constants in the Kudo method summaries include 7.0 and 64.0, plus diagnostic-window values 500.0 and 1000.0. These values must be traced to their original field/operand before being considered physics parameters.

### Hex-A-Gone

- Methods include `Gather`, `Reset`, `LayerAt`, `LayerBelow`, `TileAt`, `Touched`, `TouchedTile`, `UpdateStates`, `Alive`, and `Revive`.
- Fields include `Tiles`, `LayerY`, `LayerSp`, `Inradius`, `Spacing`, `Touches`, `SinkDelay`, `SinkRaw`, and ticking/sink state collections.
- Candidate decoded float value 0.6 appears in the Kudo Gather/Reset method summaries. It is not yet confirmed as the original tile sink duration.

### Hoopsie Daisy

- Methods include `Prepare`, `PickSlot`, `Place`, `OnThrough`, `Score`, `Watch`, `Geometry`, `Respawn`, `Snapshot`, and `SolidColliders`.
- Fields include `ThroughSlack`, `WatchMax`, `HoopGap`, `InnerR`, and `ThroughAt`.
- The method summaries expose geometry and trigger checks, team scoring, hoop state, and respawn paths. A candidate decoded value of 100.0 occurs in `Prepare`; it is not assumed to be a score or timing rule without operand tracing.

### Tip Toe

- Methods include `Build`, `Groups`, `PathFrom`, `Neighbours`, `Nearest`, and `Under`.
- Fields include `Rows`, `Cols`, `Half`, `Pitch`, `TopY`, `Axis`, `Right`, `Start`, `Finish`, `FirstAlong`, and `LastAlong`.
- This supports a graph/path-based hidden-tile system, but the exact safe-path rules and generation weights still need deeper verification.

### Rock 'N' Roll

- Methods include `OnBall`, `IsBot`, `ExtraShare`, `Count`, `PushPrefix`, `BeginPostfix`, and `Apply`.
- Fields include counters for starts and pushes, bot character and ball sets, and per-ball probe state.
- Method references show checks for the Rock 'N' Roll round, bot identity, fixed/time values, attached rigidbodies, and push instrumentation. The actual push-force formula remains to be recovered and compared.

### Shared systems

- `KudoServer.Round` declares finish zones, elimination volumes, respawn volumes, and round-go timing fields; methods include qualification, elimination, team qualification, deadly checks, and shape loading.
- `KudoServer.Balls` stores original per-ball masses and a `Heavier` parameter; `SetMass` updates rigidbody mass.
- `KudoServer.Teams` contains round/team classification and team-count/assignment methods.
- `KudoServer.Tails` contains tail-round classification, team planning, and a `ProtectSeconds` field.
- `KudoServer.Show` contains round selection, progression, final-round selection, qualification percentages, duration, and timer policy fields.

## Next reverse-engineering steps

1. Trace the Il2CppDumper RVA/offset for the selected methods into the ARM64 library and verify the actual call sites and float operands. The method summaries alone do not establish a constant's semantic meaning.
2. Compare Kudo scene and prefab references with the corresponding original Windows scene graphs and Unity components.
3. Use the original Windows Fall Guys evidence as the authority for Season 1 behavior; use Kudo only to fill gaps and to propose hypotheses.
4. Implement a mechanic only after its state transitions, physics parameters, triggers, and round outcomes have tests in Godot.
