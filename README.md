# Fall Guys — Season 1 Legacy Port

## Project target
The intended game version for this project is **Fall Guys Season 1 Legacy**. Season 2 is not the target.

The release archive `FG_070820.zip` is the currently audited input. The Season 1 Legacy designation is the project's target/version identification supplied for this work; the automated path-based archive audit does **not** independently prove the archive's season.

## Current verified input
- Archive: `FG_070820.zip` from release tag `Fun`
- ZIP integrity: passed
- Files inventoried: 262
- Unity version string found: `2019.3.14f1`
- Build layout: Windows PC Unity IL2CPP
- Identified Windows components include `FallGuys_client.exe`, `GameAssembly.dll`, and `UnityPlayer.dll`

## Current blockers
The audited ZIP does not contain the original Unity project structure (`Assets/`, `ProjectSettings/`, `Packages/`) or original C# source. It also contains no Android, iOS, or Web build payload and no server/backend implementation.

A Windows IL2CPP executable and its metadata are not interchangeable with Android, iOS, or Web binaries. Renaming or repackaging them cannot produce native builds for those platforms.

## Platform order and Android requirements
Android is the first delivery target. The Android build must support both `arm64-v8a` (64-bit ARM) and `armeabi-v7a` (32-bit ARM). iOS, Web, and PC port builds begin only after Android passes the documented install, launch, gameplay, lifecycle, and network acceptance gate.

The later targets are iOS, Web, and PC, using a shared authorized source baseline where technically possible. Cross-play is a goal, not a verified feature.

See [the porting roadmap](docs/PORTING_ROADMAP.md) for the acceptance criteria and current blockers.

## Next required input
To proceed with a genuine multi-platform port, provide the authorized original Unity project (at minimum its project settings and assets, plus the source/code and platform plugins the project requires), or obtain the corresponding authorized platform builds and development materials from the rights holder.

The repository's GitHub Actions workflows currently perform archive inventory and platform-readiness checks. They do not build or execute the game.
