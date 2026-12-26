# Original Season 1 store, rotation and cosmetics reconstruction

**Status:** native-code evidence mapped; implementation and live-service compatibility are not complete.

## Verified original client architecture

The recovered Windows x64 IL2CPP client contains a concrete store stack, not merely cosmetic asset names:

- `StoreRemoteService`: loads primary and secondary stores, issues `GetStoreQuery`, caches returned `StoreDto` data, purchases bundles, and starts a primary-store refresh coroutine.
- `CalculateTimeToRefreshPrimaryStore`: native disassembly/ISIL shows it inspects store sections and bundle date fields, consults `ITimeRemoteService`, uses a configured fallback refresh delay, and enforces `MinTimeBetweenRefreshRequests` when responses arrive too close together.
- `StoreItemSlot.Create`: ISIL shows the slot receives a `StoreBundleDto`, reads its `AvailableTo` expiry field, stores an `ExpirationTime`, resolves the first item definition, and populates payment cost.
- `StoreRemainingTimeViewModel.UpdateText`: ISIL shows it selects localized day/hour/minute format identifiers based on the remaining time and raises a property-changed notification for the countdown text.
- `StoreManagerViewModel`, `StoreService`, `StorePurchaseUIViewModel`: client-side view and transaction flow.
- `GamefuelContentService`: CMS content download, content-version tracking and cached content.
- `PlayerCosmeticsService`, `OutfitMenuViewModel` and costume item handlers: player cosmetics collection and loadout management.
- `CMSStoreBundlesData`, `CMSStoreBundlesSchema`, store protocol DTOs and currency definitions: store data contracts and reward/currency metadata.

## Important timing rule

The evidence supports **server/content-controlled expiry and refresh**, not an invented fixed 24-hour local timer. The client computes the next refresh from store bundle/section availability dates and remote time, with fallback/minimum-refresh safeguards. A faithful implementation must preserve the server-provided expiry and remote-time semantics. Do not hardcode a new daily inventory or reset countdown from the phone clock.

## What remains unresolved

1. Reconstruct the exact `CalculateTimeToRefreshPrimaryStore` behavior from the full native disassembly/ISIL and verify its date selection, fallback and throttling branches.
2. Repair decompiler-generated C# for the store classes; several contain `NoteDecompilerIssue`, unresolved pointers and invalid reconstructed expressions. Decompiled source is not build-ready.
3. Map store UI MonoBehaviours and serialized fields to exact managed types in the extracted Unity scenes/prefabs.
4. Establish an authorized compatible CMS/store/time/purchase backend. The supplied Windows client archive does not contain the authoritative live service or its server-side inventory. Without it, real changing stock, account inventory and purchases cannot be truthfully represented as live.
5. Validate the original countdown, store refresh, purchases, ownership state, cosmetics and loadout in a compiled Unity client.

## Latest evidence run

- GitHub Actions run [#51976410404](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51976410404) completed successfully.
- Artifact [fall-guys-store-cosmetics-evidence](https://github.com/alroe2435-cell/Fall-guys/actions/runs/51976410404/artifacts/17923092516): 29 decompiled C# files, 27 matching ISIL type files, 307 native method bodies; two target types had no matching ISIL file.
- The successful run validates the evidence extractor and report generation only. It does not validate reconstructed code, a Unity build, online store services or an APK.

## Evidence workflow

Workflow: `.github/workflows/store-cosmetics-evidence.yml`

Outputs: `STORE-COSMETICS-EVIDENCE.md`, `store-cosmetics-summary.json`, and preserved selected decompiled C# files. These are analysis artifacts, not a game build or APK.

## Fidelity guardrails

- Preserve original store section/bundle data, availability timestamps, currency/payment rules, reward resolution and ownership checks.
- Do not invent product prices, inventory, server responses, countdown duration or purchase success.
- Do not substitute a local random shop for the original server-driven rotation.
- Do not claim the store is online/live until the compatible service and authenticated transactions are verified.
