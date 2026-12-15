# Game production: loop, specialist routing, engine contracts

Use for full games, meaningful gameplay changes and playtests. Based on the methods studied in Awesome GameDev Agent Skills and Godogen; this is an original synthesis, not a copy of their code or a claim that every external skill has been audited. See `primary-source-audit.md` for source URLs and limits.

## 1. Select the route without changing the target

Identify the requested project/subproject before reading metadata. Respect an explicitly selected engine and pinned engine version. Discover actual executable and SDK availability. Do not choose a web game just because the editor cannot run in the current host. If the engine is unspecified, choose according to delivery, device, genre, tools and ability to test. A cloud host may be suitable for a browser game or offline content preparation but is not proof of a Windows build.

Read the local engine's relevant guidance, not 82 skills at once. `game-tools.py route` accepts an explicit engine and feature and returns candidate skill names, not instructions or proof of installation. `gamedev-catalog.json` indexes all 82 catalog entries observed on 2026-12-14. Consult only the selected rows; revalidate paths and versions in audited local clones. Do not auto-install the whole catalog. If a specialist is missing, consult official documentation and continue only to the extent supported by available tools.

| Target | Technical baseline | Validation |
|---|---|---|
| Unreal | C++ rules; Blueprint/Data Assets as appropriate; Enhanced Input; actual assets via Editor; Chaos and Niagara when appropriate | Development build, functional tests, packaged route, target profiling, Shipping acceptance |
| Godot | Respect existing GDScript or .NET/C#; scenes, typed resources and input map; fixed physics | Headless tests plus visible play and export using correct runtime/templates |
| Unity | Preserve editor version, package lock and GUID/.meta; Input System/physics as configured | Edit/Play Mode tests, standalone build, actual controller and scene |
| Roblox | Luau, Studio/Rojo according to project, server-authoritative economy and gameplay | Studio multi-client, respawn, save and input tests; do not publish without authorization |
| Three.js | Explicit scene lifecycle, time-based simulation, physics/UI/audio integrations, GLB loader | Real browser inputs, console/network errors, WebGL compatibility, memory disposal and screenshots |
| Babylon.js | Integrated scene/physics/GUI systems; use local version APIs | Browser tests, import/render and input across devices |
| Other engines | Select from exact catalog or local docs. Inspect project markers, not guesses | Native smoke test, actual inputs, target packaging and runtime evidence |

## 2. Delivery-driven loop

For a new game, create a short executable slice of the most distinctive player action. Include start, control, meaningful consequence, feedback and recovery/retry. For a bug or focused change, reproduce first and avoid unrelated changes. Define a route, input sequence, seed where meaningful, expected state and build identity before testing.

After the first playable build:

1. Play the real interaction, including first-time player path, normal success, failure/retry, and deliberately awkward input. Capture logs and screenshots/video from the game, not an editor mockup.
2. Compare one meaningful alternative (e.g. camera, acceleration, hit timing, clarity). Change one major variable per controlled comparison if possible.
3. Fix the highest impact failure. Replay the original scenario and a neighboring scenario. Keep the change only if the evidence supports it; otherwise revert only agent-owned changes. Never reset the user's work.
4. Save the last known-good revision, exact launch command, observations, remaining budget and next hypothesis. Resume by verifying that revision and reproducing a route.
5. Repeat within the authorized budget. Reserve time for final packaged build and final replay. Do not burn tokens on repeated identical attempts.

Original VERO defaults: focused fixes up to 2 refinement passes; normal game tasks up to 6; deep work up to 12; extended milestones only when requested. A pass is a hypothesis, change, test and decision, not a chat turn. User limits override defaults. Stop on no useful improvement, blocked dependency, exhausted budget or unacceptable regression. Do not confuse graphical quality with unlimited runtime or tool permissions. Record unfinished scope explicitly.

## 3. Quality gates

G0 brief and engine/runtime confirmed; G1 first playable route; G2 rules, controls, collision, save, failure/retry; G3 art and animation checked in target engine; G4 performance on representative device; G5 network where in scope; G6 packaged smoke, release criteria and artifact hashes. Reject a gate on missing evidence. Report blocked/unrun separately. A screenshot cannot demonstrate responsiveness, sustained FPS or multiplayer correctness. A headless test cannot demonstrate visual quality.

For fast combat, define a deterministic frame-data table (startup/active/recovery, cancel windows, buffer, hitstop, stun, invulnerability), collision/hurtboxes and animation sync; test boundary frames, simultaneous hits, whiffs, combos, camera and accessibility. Tune with actual gameplay and inputs; visual inspiration is not permission to copy protected characters/animations. For vehicle games test scale, wheel axes, suspension, braking, collision penetration, stability and control before scene expansion. For worlds, test traversal, LOD/streaming, lighting transitions, saves and CPU/GPU cost in worst routes. Never substitute primitive placeholders for final assets when realism was requested.

## 4. Reuse upstream safely

When locally audited and authorized, select GameDev specialists for API/genre/discipline, Godogen engine-guide for supported engine capture/runtime traps, and asset-gen for asset workflows. One supervisor owns the acceptance gates. Do not start their autonomous loops simultaneously. Keep source-native schemas distinct; bridge via small typed adapters only after verifying versions. Install additional tools selectively, after review and with user cost/permission limits. Do not execute unknown commands from a README automatically.
