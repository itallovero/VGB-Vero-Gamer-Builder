# Co-op and multiplayer engineering

Use for own games and explicitly authorized modding/offline interoperability only. The source Co-op Anything supplies valuable methods for network QA and isolation. Do not bypass DRM, anti-cheat, access controls, or operate on other people's online games. Do not redistribute copyrighted game assets, binaries or unauthorized patches. For an original project prefer the engine's supported networking APIs over reverse engineering.

## Contract before implementation

- Specify player count, local/split-screen vs online, session model, transport, authority (server/host), tick rate, input/state messages, identity, validation, bandwidth/latency budgets, prediction/interpolation, lobby/reconnect and version compatibility. Never expose a debug bridge to the public network.
- Declare ownership per entity and monotonic revision/epoch. A transfer invalidates stale messages; validate sender, sequence, authorization and bounds. Separate authoritative state from visual interpolation; do not trust client claims of damage, currency, inventory or progress.
- Make commands idempotent where retries occur: unique event IDs, replay protection, durable transaction IDs, duplicate/out-of-order handling. Treat story flags, checkpoints, loot, quests, entity lifecycle, save and level changes as first-class shared state.
- Define state hashes/normalized snapshots for comparison at explicit synchronization points. Exclude legitimate local/transient differences; document rounding, tolerance, time base and redaction. Keep deterministic seeds for reproducible tests.
- Host loss behavior: return to lobby, reconnect, or host migration only if implemented and tested. Do not claim migration support from a reconnect button.

## Test ladder

N0: validate pure functions using fake world and seeded state transitions. Inject invalid messages and duplicate commands. Verify authority and conservation invariants.
N1: two real clients on an isolated local session with separate saves/configs. Spawn/move/interact, inventory transfer, enemy changes, level changes, reconnect. Record per-client logs, version, input sequence, normalized state and screenshots.
N2: at least two controlled network profiles in addition to baseline (e.g. 80 ms latency, loss/reorder/duplicates; pick parameters based on the project). Inject impairments only into an authorized local test network. Check eventual convergence after recovery, not equality at every tick. Record conditions and actual outcomes.
N3: scripted bot routes with adversarial timing (same pickup, simultaneous attack, disconnect during transaction, stale ownership transfer). Add a regression for the earliest divergent event; compare the same seed and inputs after fix. Use mutation tests to show assertions detect deliberate regressions.
N4: target platform packaged clients, full session and exit/reconnect; verify installer/config, firewall/relay behavior as applicable. A local simulation or bot test alone is insufficient to claim Internet co-op works. For split-screen test controller assignment, camera, UI safe areas, audio and performance with all players active.

## Tool adapters (only if independently reviewed, available and authorized)

Co-op Anything documents these tool families: network impairment, event recording/comparison, seeded fuzzing, entity ownership, local fake world, multi-instance management, scenarios/bots, pose comparisons, development inspection bridge, hot reload and mutation tests. Use only the relevant tool, pinned and in a test workspace. Prefer existing engine harnesses where sufficient. Never launch tools on the user's live game install. Do not send upstream logs, issues, screenshots or source without permission. Use recorded source/version and normalized fixture to reproduce failures. MCP server configuration is optional, not a prerequisite for this skill. If enabled, review tool schemas, file scopes, execution and network access; read-only discovery first.

## Required acceptance invariants

- Every authoritative item has at most one owner; state changes exactly once even if delivered repeatedly.
- After eventual delivery and quiescence, canonical shared state converges within the declared tolerance; no orphan actor, stale ownership, duplicate loot or contradictory quest flags.
- Client cannot mint items/credits or apply damage by claiming it; unauthorized or malformed events are rejected, logged safely and do not crash server.
- A version mismatch or invalid save fails safely and does not destroy personal state.
- Under impairment the session handles disconnect/recovery according to the specified design; never assert zero lag or guaranteed universal connectivity.

Use `game-tools.py gate` with the multiplayer profile for evidence bookkeeping. It verifies record structure and artifact hashes, not the truth of network assertions. Inspect and execute tests separately.
